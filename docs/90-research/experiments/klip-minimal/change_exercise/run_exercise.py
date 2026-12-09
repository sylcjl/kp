"""Bounded extension experiment: actual SQLite pipeline, synthetic native-shaped inputs.

Run --phase initial with only A adapters installed, then add only source_b.py and
runtime_b.py and run --phase expanded. Generated reports retain the code snapshots.
No real Agent SDK, producer platform, LLM, PDP or relevance benchmark is exercised.
"""
from copy import deepcopy
from hashlib import sha256
import argparse
import importlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from change_exercise.common import AdapterError

SOURCES, RUNTIMES, OBSERVATIONS = [], [], []
LessonsService = None


def hashes(paths):
    return {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest() for p in sorted(paths)}


def core_hashes():
    paths = list((ROOT / 'minimal').rglob('*.py'))
    for relative in ('baseline/reference/klip.py', 'baseline/schema/klip.schema.json'):
        p = ROOT / relative
        if p.exists():
            paths.append(p)
    if not (ROOT / 'minimal/service.py').is_file():
        raise RuntimeError('The real minimal service must be available before this experiment')
    return hashes(paths)


def exercise_hashes():
    return hashes(HERE.glob('*.py'))


class ExtensionExercise(unittest.TestCase):
    def pipeline(self, source, runtime, *, missing=False):
        with tempfile.TemporaryDirectory(prefix='klip-adapter-exercise-') as temporary:
            service = LessonsService(Path(temporary) / 'lessons.sqlite3')
            try:
                native = deepcopy(source.FIXTURE)
                normalized_trace = source.normalize(native)
                produced = service.produce('producer', trace=normalized_trace)
                receipt = service.ingest('producer', json.dumps(produced['submission']).encode())
                revision_id = receipt['outputs'][0]['revision_id']
                run_id = produced['run_id']
                observed_state = deepcopy(runtime.FIXTURE)
                if missing:
                    observed_state = runtime.missing_status(observed_state)
                observations = runtime.normalize(observed_state)
                service.set_context('runtime', run_id, **observations)
                candidate_result = service.refresh('runtime', run_id)
                self.assertEqual(candidate_result['status'], 'empty')
                service.adopt('reviewer', revision_id, 0)
                delivery = service.refresh('runtime', run_id)
                slot = service.runtime_slot(run_id)
                revision = service.get_revision(revision_id)
                self.assertEqual(revision['origin']['run_id'], produced['source_run_id'])
                self.assertNotEqual(produced['source_run_id'], run_id)
                if missing:
                    self.assertEqual(delivery['status'], 'empty')
                    self.assertEqual(slot['text'], '')
                    self.assertNotIn('schema.contract_status', observations['attributes'])
                else:
                    self.assertEqual(delivery['status'], 'injected')
                    self.assertEqual(delivery['revision_ids'], [revision_id])
                    self.assertTrue(slot['text'])
                    injection = service.get_injection(delivery['injection_id'])
                    self.assertEqual(injection['run_id'], run_id)
                    self.assertEqual(injection['lesson_refs'][0]['revision_id'], revision_id)
                    self.assertEqual(injection['slot_sha256'], sha256(slot['text'].encode()).hexdigest())
                    observed = service.tool_action('runtime', run_id, 'query', normalized_trace[-1]['field'])
                    self.assertEqual(observed['result']['status'], 'success')
                    self.assertEqual(observed['result']['value'], normalized_trace[-1]['value'])
                    self.assertIsNotNone(observed['injection_id'])
                OBSERVATIONS.append({
                    'source_adapter': source.NAME, 'runtime_adapter': runtime.NAME,
                    'missing_observation': missing,
                    'source_run_id': produced['source_run_id'], 'consumer_run_id': run_id,
                    'revision_id': revision_id, 'candidate_status': candidate_result['status'],
                    'adopted_status': delivery['status'], 'slot_empty': slot['text'] == '',
                    'normalized_trace': normalized_trace, 'normalized_runtime': observations,
                    'scope': 'Real local SQLite service; synthetic mappings and scripted tool; no model interpretation',
                })
            finally:
                if hasattr(service, 'close'):
                    service.close()

    def test_each_installed_source_runtime_pair_reaches_the_pipeline(self):
        for source in SOURCES:
            for runtime in RUNTIMES:
                with self.subTest(source=source.NAME, runtime=runtime.NAME):
                    self.pipeline(source, runtime)
        valid = [row for row in OBSERVATIONS if not row['missing_observation']]
        self.assertTrue(valid)
        self.assertTrue(all(row['normalized_trace'] == valid[0]['normalized_trace'] for row in valid))
        self.assertTrue(all(row['normalized_runtime'] == valid[0]['normalized_runtime'] for row in valid))

    def test_missing_context_observation_is_not_defaulted_or_served(self):
        for runtime in RUNTIMES:
            with self.subTest(runtime=runtime.NAME):
                self.pipeline(SOURCES[0], runtime, missing=True)

    def test_malformed_source_is_rejected_before_capture(self):
        for source in SOURCES:
            with self.subTest(source=source.NAME):
                value = deepcopy(source.FIXTURE)
                value.pop('format')
                with self.assertRaises(AdapterError):
                    source.normalize(value)
                with self.assertRaises(AdapterError):
                    source.normalize({'format': 'unknown', 'events': []})

    def test_required_artifact_profile_is_rejected_not_stripped(self):
        for source in SOURCES:
            with self.subTest(source=source.NAME):
                value = deepcopy(source.FIXTURE)
                value['required_extensions'] = ['urn:kp:extension:artifact-provenance:0.1']
                value['artifact_refs'] = [{'id': 'urn:synthetic:harness:1', 'version': '1'}]
                with self.assertRaises(AdapterError):
                    source.normalize(value)

    def test_runtime_mapping_cannot_import_identity_or_authority_fields(self):
        for runtime in RUNTIMES:
            with self.subTest(runtime=runtime.NAME):
                value = deepcopy(runtime.FIXTURE)
                value['target'] = {'app_id': 'urn:synthetic:other-app'}
                value['can_activate'] = True
                with self.assertRaises(AdapterError):
                    runtime.normalize(value)

    def assert_denied(self, action):
        with self.assertRaises(Exception) as rejected:
            action()
        exc = rejected.exception
        self.assertTrue(isinstance(exc, PermissionError) or getattr(exc, 'status_code', None) == 403,
                        f'Unexpected exception instead of authorization denial: {type(exc).__name__}: {exc}')

    def test_service_authority_rejects_unauthorized_capture_and_context_updates(self):
        source, runtime = SOURCES[0], RUNTIMES[0]
        with tempfile.TemporaryDirectory(prefix='klip-adapter-denied-') as temporary:
            service = LessonsService(Path(temporary) / 'lessons.sqlite3')
            try:
                trace = source.normalize(deepcopy(source.FIXTURE))
                self.assert_denied(lambda: service.produce('other', trace=trace))
                produced = service.produce('producer', trace=trace)
                run_id = produced['run_id']
                before = deepcopy(service.runtime_slot(run_id))
                context = runtime.normalize(deepcopy(runtime.FIXTURE))
                self.assert_denied(lambda: service.set_context('other', run_id, **context))
                self.assertEqual(service.runtime_slot(run_id), before)
            finally:
                if hasattr(service, 'close'):
                    service.close()


def main():
    global SOURCES, RUNTIMES, LessonsService
    parser = argparse.ArgumentParser()
    parser.add_argument('--phase', required=True, choices=('initial', 'expanded'))
    args = parser.parse_args()
    if args.phase == 'initial' and any((HERE / name).exists() for name in ('source_b.py', 'runtime_b.py')):
        raise RuntimeError('Initial phase requires only A adapters. Bundled extension replays use --phase expanded; do not overwrite history.')
    from minimal.service import LessonsService as Service
    LessonsService = Service
    names = ['a'] if args.phase == 'initial' else ['a', 'b']
    SOURCES = [importlib.import_module('change_exercise.source_' + name) for name in names]
    RUNTIMES = [importlib.import_module('change_exercise.runtime_' + name) for name in names]
    before, changes_before = core_hashes(), exercise_hashes()
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(ExtensionExercise))
    after = core_hashes()
    report = {
        'phase': args.phase,
        'scope': 'Synthetic native-shaped source/runtime adapter expansion through the real local SQLite pipeline; not native connectors.',
        'tests_run': result.testsRun, 'failures': len(result.failures), 'errors': len(result.errors),
        'successful': result.wasSuccessful(),
        'source_count': len(SOURCES), 'runtime_count': len(RUNTIMES),
        'positive_pipeline_pairs': len(SOURCES) * len(RUNTIMES),
        'missing_observation_pipeline_cases': len(RUNTIMES),
        'pipeline_observations': OBSERVATIONS,
        'core_sha256_before': before, 'core_sha256_after': after,
        'core_unchanged_during_execution': before == after,
        'exercise_source_sha256': changes_before,
        'test_output': stream.getvalue(),
        'limits': ['No LangGraph/ADK/LangSmith/Harness2/WikiSkill native integration.',
                   'The baseline already centralizes policy; this proves bounded adapter compatibility, not automatic maintenance-cost reduction.',
                   'Only the fixed structured-query profile and template producer are supported.',
                   'Unsupported required artifact provenance is rejected; it is not silently discarded.',
                   'No LLM call, no semantic extraction evaluation, no causal efficacy claim.'],
    }
    if args.phase == 'expanded':
        initial = json.loads((HERE / 'initial_results.json').read_text())
        old = initial['exercise_source_sha256']
        report['change_impact'] = {
            'added_source_files': sorted(set(changes_before) - set(old)),
            'removed_source_files': sorted(set(old) - set(changes_before)),
            'modified_existing_source_files': sorted(k for k in set(old) & set(changes_before) if old[k] != changes_before[k]),
            'core_unchanged_since_initial': initial['core_sha256_after'] == before,
            'initial_successful': initial['successful'],
        }
    attempt = len(list(HERE.glob(args.phase + '_attempt_*.json'))) + 1
    report['attempt_record'] = f'{args.phase}_attempt_{attempt:02d}.json'
    encoded = json.dumps(report, ensure_ascii=False, indent=2) + '\n'
    (HERE / report['attempt_record']).write_text(encoded)
    if result.wasSuccessful() and before == after:
        (HERE / (args.phase + '_results.json')).write_text(encoded)
    print(stream.getvalue())
    print(json.dumps({k: report[k] for k in ('phase', 'tests_run', 'successful', 'positive_pipeline_pairs',
                     'core_unchanged_during_execution')}, ensure_ascii=False))
    if 'change_impact' in report:
        print(json.dumps(report['change_impact'], ensure_ascii=False))
    return 0 if result.wasSuccessful() and before == after else 1


if __name__ == '__main__':
    raise SystemExit(main())
