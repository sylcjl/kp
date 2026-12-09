"""Run reference conformance + local ASGI tests; never invokes a model or network."""
from collections import Counter
from hashlib import sha256
from importlib.metadata import version
import json
from pathlib import Path
import platform
import sys
import time
import unittest

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'reference'))
from jsonschema import Draft202012Validator
from klip import validate_record, unwrap_cloudevent
from composer import validate_packet
from producer import validate_submission, PROVENANCE_VALIDATOR


class RecordedResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.records = []

    def addSuccess(self, test):
        super().addSuccess(test)
        self.records.append({'test': test.id(), 'status': 'PASS'})

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.records.append({'test': test.id(), 'status': 'FAIL'})

    def addError(self, test, err):
        super().addError(test, err)
        self.records.append({'test': test.id(), 'status': 'ERROR'})

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        self.records.append({'test': test.id(), 'status': 'SKIP', 'reason': reason})


def main():
    start = time.perf_counter()
    schemas = []
    for path in sorted((ROOT / 'schema').glob('*.json')):
        Draft202012Validator.check_schema(json.loads(path.read_text()))
        schemas.append({'path': str(path.relative_to(ROOT)), 'status': 'PASS'})
    examples = []
    record_types = {'LessonRevision', 'Assessment', 'AdoptionBinding', 'UsageEvent'}
    for path in sorted((ROOT / 'examples').rglob('*.json')):
        value = json.loads(path.read_text())
        kind = value.get('type')
        check = 'parsed; associated semantics covered by conformance suite'
        if kind in record_types:
            validate_record(value)
            check = 'core record schema'
        elif kind == 'LessonContextPacket':
            validate_packet(value)
            check = 'context packet schema'
        elif kind == 'ProducerSubmission':
            validate_submission(value)
            check = 'submission + core record schemas'
        elif kind == 'org.example.klip.usage.v0_1':
            validate_record(unwrap_cloudevent(value))
            check = 'CloudEvent envelope + core data'
        elif path.name == 'producer_provenance.json':
            PROVENANCE_VALIDATOR.validate(value)
            check = 'provenance extension schema'
        examples.append({'path': str(path.relative_to(ROOT)), 'status': 'PASS', 'check': check})
    suite = unittest.defaultTestLoader.discover(str(ROOT / 'tests'))
    with (ROOT / 'test_run.log').open('w') as stream:
        result = unittest.TextTestRunner(stream=stream, verbosity=2, resultclass=RecordedResult).run(suite)
    source_paths = [*sorted((ROOT / 'reference').glob('*.py')), *sorted((ROOT / 'tests').glob('test_*.py'))]
    report = {
        'report_date': '2026-12-09',
        'scope': 'Deterministic reference + real in-process FastAPI ASGI handling; no LLM, external PDP, durable DB or real Agent framework.',
        'python': platform.python_version(),
        'dependencies': {name: version(name) for name in ('jsonschema', 'fastapi', 'starlette', 'httpx')},
        'tests_run': result.testsRun,
        'tests_passed': sum(x['status'] == 'PASS' for x in result.records),
        'successful': result.wasSuccessful(),
        'test_groups': dict(Counter(x['test'].split('.')[0] for x in result.records)),
        'elapsed_seconds': round(time.perf_counter() - start, 3),
        'tests': result.records,
        'schemas': schemas,
        'examples': examples,
        'source_sha256': {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest() for p in source_paths},
        'log': 'test_run.log'
    }
    (ROOT / 'conformance_results.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({k: report[k] for k in ('tests_run', 'tests_passed', 'successful', 'test_groups', 'elapsed_seconds')}, ensure_ascii=False))
    print(f'Schema checks: {len(schemas)}; JSON examples checked: {len(examples)}; details: conformance_results.json')
    return 0 if result.wasSuccessful() else 1


if __name__ == '__main__':
    raise SystemExit(main())
