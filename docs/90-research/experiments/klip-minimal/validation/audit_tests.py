"""Independent local persistence/adversarial audit. No external service or model.

Owned by the validation reviewer. This file never changes implementation files.
Some cases intentionally use declared fault hooks or SQLite triggers/private
introspection to inspect transaction invariants; these are not product APIs.
"""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
from threading import Barrier, Event, Thread, current_thread
import time
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import minimal.service as minimal_core
from minimal.service import LessonsService, DemoPolicy, ProtocolError, TARGET, TARGET_B, SOURCE, PROFILE, ATTRS, CAP


class PersistenceAudit(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='klip-independent-audit-')
        self.path = Path(self.tmp.name) / 'lessons.sqlite'
        self.policy = DemoPolicy()
        self.s = LessonsService(self.path, policy=self.policy)

    def tearDown(self):
        self.s.close()
        self.tmp.cleanup()

    def prepare(self, adopt=True, **produce_options):
        produced = self.s.produce('producer', **produce_options)
        raw = json.dumps(produced['submission']).encode()
        receipt = self.s.ingest('producer', raw)
        rid = receipt['outputs'][0]['revision_id']
        accepted = self.s.adopt('reviewer', rid, 0, target=produce_options.get('target'), operation_id='audit-initial-' + rid) if adopt else None
        return produced, raw, rid, accepted

    def child(self, code, payload):
        preamble = '''import json,os,sys
from minimal.service import LessonsService
s=LessonsService(sys.argv[1])
p=json.loads(sys.argv[2])
'''
        result = subprocess.run([sys.executable, '-c', preamble + code, str(self.path), json.dumps(payload)],
                                cwd=ROOT, text=True, capture_output=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        value = json.loads(result.stdout)
        self.assertNotEqual(value['pid'], os.getpid(), 'Must use a genuinely new Python process')
        return value

    def test_new_process_preserves_identity_adoption_receipt_and_source_withdrawal(self):
        produced, raw, rid, adopted = self.prepare()
        used = self.s.refresh('runtime', produced['run_id'])
        before = self.s.counts()
        seen = self.child('''print(json.dumps({'pid':os.getpid(),'revision':s.get_revision(p['rid']),
 'injection':s.get_injection(p['iid']),'slot':s.runtime_slot(p['run_id']),
 'replayed':s.ingest('producer',p['raw'].encode()),'counts':s.counts()}))
s.close()
''', {'rid': rid, 'iid': used['injection_id'], 'run_id': produced['run_id'], 'raw': raw.decode()})
        self.assertEqual(seen['revision'], produced['submission']['outputs'][0]['record'])
        self.assertEqual(seen['injection']['run_id'], produced['run_id'])
        self.assertEqual(seen['slot']['injection_id'], used['injection_id'])
        self.assertEqual(seen['counts'], before)
        self.s.retract('reviewer', 'source', SOURCE)
        withdrawn = self.child('''r=s.refresh('runtime',p['run_id'])
print(json.dumps({'pid':os.getpid(),'result':r,'slot':s.runtime_slot(p['run_id'])}))
s.close()
''', {'run_id': produced['run_id']})
        self.assertEqual(withdrawn['result']['status'], 'empty')
        self.assertEqual(withdrawn['slot']['text'], '')

    def test_f1_ingest_before_commit_rolls_back_revision_and_receipt(self):
        produced = self.s.produce('producer')
        raw = json.dumps(produced['submission']).encode()
        before = self.s.counts()
        self.s.set_fault('ingest', 'before_commit')
        with self.assertRaisesRegex(ProtocolError, 'injected_before_commit'):
            self.s.ingest('producer', raw)
        self.assertEqual(self.s.counts(), before)
        self.assertFalse(self.s.db.in_transaction)
        after = self.s.ingest('producer', raw)
        self.assertEqual(self.s.counts()['revisions'], before['revisions'] + 1)
        self.assertEqual(after['submission_id'], produced['submission']['submission_id'])

    def test_f2_ingest_commit_reply_loss_replays_in_new_process_without_duplicates(self):
        produced = self.s.produce('producer')
        raw = json.dumps(produced['submission']).encode()
        self.s.set_fault('ingest', 'after_commit')
        with self.assertRaisesRegex(ProtocolError, 'reply_lost'):
            self.s.ingest('producer', raw)
        committed = self.s.counts()
        self.assertEqual(committed['revisions'], 1)
        result = self.child('''r=s.ingest('producer',p['raw'].encode())
print(json.dumps({'pid':os.getpid(),'receipt':r,'counts':s.counts()}))
s.close()
''', {'raw': raw.decode()})
        self.assertEqual(result['counts'], committed)
        self.assertEqual(result['receipt']['outputs'][0]['revision_id'], produced['submission']['outputs'][0]['record']['revision_id'])

    def test_f1_adopt_rolls_back_assessment_evidence_pointer_and_replay_receipt(self):
        produced, raw, rid, _ = self.prepare(adopt=False)
        before = self.s.counts()
        self.s.set_fault('adopt', 'before_commit')
        with self.assertRaisesRegex(ProtocolError, 'injected_before_commit'):
            self.s.adopt('reviewer', rid, 0, operation_id='audit-rollback')
        self.assertEqual(self.s.counts(), before)
        self.assertEqual(self.s.refresh('runtime', produced['run_id'])['status'], 'empty')
        adopted = self.s.adopt('reviewer', rid, 0, operation_id='audit-rollback')
        self.assertEqual(adopted['slot_generation'], 1)
        self.assertEqual(self.s.counts()['assessment_evidence'], 1)

    def test_f2_adopt_reply_loss_replays_same_decision_in_new_process(self):
        produced, raw, rid, _ = self.prepare(adopt=False)
        self.s.set_fault('adopt', 'after_commit')
        with self.assertRaisesRegex(ProtocolError, 'reply_lost'):
            self.s.adopt('reviewer', rid, 0, operation_id='audit-reply-loss')
        before = self.s.counts()
        current = self.s.state_snapshot()['adoptions'][0]
        result = self.child('''r=s.adopt('reviewer',p['rid'],0,operation_id='audit-reply-loss')
print(json.dumps({'pid':os.getpid(),'result':r,'counts':s.counts()}))
s.close()
''', {'rid': rid})
        self.assertEqual(result['counts'], before)
        self.assertEqual(result['result']['assessment']['assessment_id'], current['assessment_id'])
        self.assertEqual(result['result']['binding']['binding_id'], current['binding_id'])
        self.assertEqual(result['result']['slot_generation'], 1)

    def test_two_independent_sqlite_connections_have_one_cas_winner(self):
        produced, raw, rid, _ = self.prepare(adopt=False)
        other = LessonsService(self.path)
        barrier = Barrier(2)
        def attempt(service, operation):
            barrier.wait(timeout=10)
            try:
                return ('ok', service.adopt('reviewer', rid, 0, operation_id=operation)['slot_generation'])
            except ProtocolError as exc:
                return ('error', exc.reason)
        try:
            with ThreadPoolExecutor(max_workers=2) as pool:
                a = pool.submit(attempt, self.s, 'audit-cas-a')
                b = pool.submit(attempt, other, 'audit-cas-b')
                results = [a.result(timeout=20), b.result(timeout=20)]
            self.assertEqual(sum(x[0] == 'ok' for x in results), 1, results)
            self.assertIn(('error', 'adoption_cas_conflict'), results)
            self.assertEqual(self.s.counts()['adoptions'], 1)
            self.assertEqual(self.s.counts()['assessments'], 1)
            self.assertEqual(self.s.counts()['assessment_evidence'], 1)
            self.assertEqual(self.s.counts()['receipt_adopt'], 1)
        finally:
            other.close()

    def test_f3_cleared_slot_stays_empty_after_lookup_failure_and_restart(self):
        produced, raw, rid, adopted = self.prepare()
        self.s.refresh('runtime', produced['run_id'])
        before = self.s.counts()
        self.policy.retrieval_unavailable = True
        with self.assertRaisesRegex(ProtocolError, 'retrieval_unavailable'):
            self.s.refresh('runtime', produced['run_id'])
        self.assertEqual(self.s.runtime_slot(produced['run_id'])['text'], '')
        self.assertEqual(self.s.counts(), before)
        reopened = self.child('''print(json.dumps({'pid':os.getpid(),'slot':s.runtime_slot(p['run_id'])}))
s.close()
''', {'run_id': produced['run_id']})
        self.assertEqual(reopened['slot']['text'], '')

    def test_injection_receipt_database_error_does_not_restore_old_slot_or_emit_exposure(self):
        produced, raw, rid, _ = self.prepare()
        self.s.refresh('runtime', produced['run_id'])
        before = self.s.counts()
        self.s.db.execute("CREATE TRIGGER audit_fail_injection BEFORE INSERT ON receipts WHEN NEW.kind='injection' BEGIN SELECT RAISE(ABORT,'audit_injection_receipt_failure'); END")
        try:
            with self.assertRaisesRegex(sqlite3.IntegrityError, 'audit_injection_receipt_failure'):
                self.s.refresh('runtime', produced['run_id'])
            self.assertEqual(self.s.runtime_slot(produced['run_id'])['text'], '')
            self.assertEqual(self.s.counts(), before)
        finally:
            self.s.db.execute('DROP TRIGGER audit_fail_injection')

    def test_scoped_reviewer_cannot_retract_other_target_or_global_source(self):
        produced, raw, rid, a = self.prepare()
        b_run = self.s.produce('producer', target=TARGET_B, owner='runtime_b')['run_id']
        self.assertEqual(self.s.refresh('runtime_b', b_run)['status'], 'empty', 'A adoption must not implicitly activate B')
        b = self.s.adopt('reviewer_b', rid, 0, target=TARGET_B, operation_id='audit-target-b')
        with self.assertRaisesRegex(ProtocolError, 'retraction_target_denied'):
            self.s.retract('reviewer_b', 'assessment', a['assessment']['assessment_id'])
        with self.assertRaisesRegex(ProtocolError, 'global_source_authority_denied'):
            self.s.retract('reviewer_b', 'source', SOURCE)
        self.assertEqual(self.s.refresh('runtime', produced['run_id'])['status'], 'injected')
        self.assertEqual(self.s.refresh('runtime_b', b_run)['status'], 'injected')
        self.s.retract('reviewer_b', 'assessment', b['assessment']['assessment_id'])
        self.assertEqual(self.s.refresh('runtime_b', b_run)['status'], 'empty')
        self.assertEqual(self.s.refresh('runtime', produced['run_id'])['status'], 'injected')

    def test_unauthorized_runtime_cannot_clear_another_owners_context(self):
        produced, raw, rid, _ = self.prepare()
        self.s.refresh('runtime', produced['run_id'])
        before = self.s.runtime_slot(produced['run_id'])
        with self.assertRaisesRegex(ProtocolError, 'run_owner_denied'):
            self.s.refresh('other', produced['run_id'])
        self.assertEqual(self.s.runtime_slot(produced['run_id']), before)

    def test_evidence_identity_rejects_changed_content_and_sql_update(self):
        produced, raw, rid, _ = self.prepare()
        row = self.s.db.execute('SELECT body FROM records WHERE id=?', (produced['evidence_id'],)).fetchone()
        changed = json.loads(row[0])
        changed['version'] = '2'
        with self.assertRaisesRegex(ProtocolError, 'immutable_identity_conflict'):
            with self.s._tx('audit-evidence-conflict'):
                self.s._put(produced['evidence_id'], 'trace', changed)
        with self.assertRaisesRegex(sqlite3.IntegrityError, 'immutable record'):
            self.s.db.execute('UPDATE records SET body=? WHERE id=?', (json.dumps(changed), produced['evidence_id']))
        self.assertEqual(self.s.db.execute('SELECT body FROM records WHERE id=?', (produced['evidence_id'],)).fetchone()[0], row[0])

    def test_evaluator_really_executes_negative_checks_and_evidence_is_current(self):
        produced, raw, rid, _ = self.prepare(adopt=False)
        original = self.s._context_reason
        self.s._context_reason = lambda run: None
        try:
            with self.assertRaisesRegex(ProtocolError, 'template_contract_checks_failed'):
                self.s.adopt('reviewer', rid, 0, operation_id='audit-broken-evaluator')
        finally:
            self.s._context_reason = original
        self.assertEqual(self.s.counts()['assessments'], 0)
        a = self.s.adopt('reviewer', rid, 0, operation_id='audit-working-evaluator')
        evaluation_ref = next(ref for ref in a['assessment']['evidence_refs'] if ref != produced['evidence_id'])
        checks = json.loads(self.s.db.execute('SELECT body FROM records WHERE id=?', (evaluation_ref,)).fetchone()[0])['checks']
        self.assertEqual(len(checks), 3)
        self.assertTrue(all(check['passed'] for check in checks))
        self.assertEqual(self.s.refresh('runtime', produced['run_id'])['status'], 'injected')
        self.s.retract('reviewer', 'evidence', evaluation_ref)
        self.assertEqual(self.s.refresh('runtime', produced['run_id'])['status'], 'empty')

    def test_same_profile_lineages_coexist_and_revising_one_preserves_the_other(self):
        first, raw, rid_a1, _ = self.prepare()
        second, raw, rid_b, _ = self.prepare(lesson_id='urn:demo:lesson:independent-lineage')
        both = self.s.refresh('runtime', first['run_id'])
        self.assertEqual(set(both['revision_ids']), {rid_a1, rid_b})
        third = self.s.produce('producer')
        submitted = self.s.ingest('producer', json.dumps(third['submission']).encode())
        rid_a2 = submitted['outputs'][0]['revision_id']
        self.assertEqual(third['submission']['outputs'][0]['record']['previous_revision'], rid_a1)
        self.s.adopt('reviewer', rid_a2, 1, operation_id='audit-revise-a')
        current = self.s.refresh('runtime', first['run_id'])
        self.assertEqual(set(current['revision_ids']), {rid_a2, rid_b})
        self.assertEqual(self.s.counts()['adoptions'], 2)

    def test_boolean_number_identity_is_distinct_at_storage_boundary(self):
        # Private persistence-layer probe: no claim this is a valid lesson template.
        rid = 'urn:audit:identity:boolean-number'
        with self.s._tx('audit-typed-identity'):
            self.s._put(rid, 'audit_fixture', {'value': True})
        with self.assertRaisesRegex(ProtocolError, 'immutable_identity_conflict'):
            with self.s._tx('audit-typed-substitution'):
                self.s._put(rid, 'audit_fixture', {'value': 1})
        self.assertIs(self.s._record(rid)['value'], True)

    def test_declared_applicability_negatives_clear_prior_context(self):
        produced, raw, rid, _ = self.prepare()
        cases = [
            ({'capabilities': []}, 'unknown_required_capability'),
            ({'attributes': {**ATTRS, 'schema.contract_mode': 'pinned'}}, 'inapplicable_context'),
            ({'attributes': {}}, 'unknown_context_attributes'),
            ({'profile': 'urn:audit:context-profile:unsupported'}, 'unknown_context_profile'),
        ]
        for change, reason in cases:
            with self.subTest(change=change):
                self.s.set_context('runtime', produced['run_id'], attributes=deepcopy(ATTRS), profile=PROFILE, capabilities=[CAP])
                self.assertEqual(self.s.refresh('runtime', produced['run_id'])['status'], 'injected')
                self.s.set_context('runtime', produced['run_id'], **change)
                result = self.s.refresh('runtime', produced['run_id'])
                self.assertEqual(result['status'], 'empty')
                self.assertEqual(result['reason'], reason)
                self.assertEqual(self.s.runtime_slot(produced['run_id'])['text'], '')

    def test_unsupported_artifacts_required_extensions_and_modes_are_not_stripped(self):
        produced = self.s.produce('producer')
        plain = produced['submission']
        artifact = deepcopy(plain)
        artifact['outputs'][0]['artifact_refs'] = [{'id': 'urn:audit:artifact:1', 'version': '1'}]
        extension = deepcopy(plain)
        namespace = 'urn:audit:extension:required:1'
        extension['outputs'][0]['record']['required_extensions'] = [namespace]
        extension['outputs'][0]['record']['extensions'] = {namespace: {'condition': 'must-understand'}}
        optimizer = deepcopy(plain)
        optimizer['outputs'][0]['record']['consumption'] = {'modes': ['optimizer_input'], 'triggers': ['offline']}
        cases = [('artifact', artifact), ('required-extension', extension), ('optimizer', optimizer)]
        for name in ('harness_comparison', 'wiki_skill_evolution'):
            cases.append((name, json.loads((ROOT / 'baseline/examples/producers' / (name + '.json')).read_text())))
        before = self.s.counts()
        for name, candidate in cases:
            with self.subTest(name=name):
                with self.assertRaises(ProtocolError) as caught:
                    self.s.ingest('producer', json.dumps(candidate).encode())
                self.assertEqual(caught.exception.status_code, 501)
                self.assertIn('unsupported', caught.exception.reason)
                self.assertEqual(self.s.counts(), before)

    def test_whole_lesson_fixed_count_and_utf8_byte_caps(self):
        runs = []
        for n in range(6):
            produced, raw, rid, _ = self.prepare(lesson_id=f'urn:demo:lesson:bounded-{n}')
            runs.append(produced['run_id'])
        result = self.s.refresh('runtime', runs[0])
        self.assertEqual(len(result['revision_ids']), minimal_core.MAX_LESSONS)
        ids = [self.s.get_revision(rid)['lesson_id'] for rid in result['revision_ids']]
        self.assertEqual(ids, [f'urn:demo:lesson:bounded-{n}' for n in range(4)])
        self.assertLessEqual(len(result['text'].encode()), minimal_core.MAX_CONTEXT_BYTES)
        self.assertEqual(result['text'].count('If the dynamic contract is stale'), 4)
        self.assertEqual(result['text'].count('Never override a pinned contract.'), 4)
        first_whole = result['text'].split('\n')[0]
        with patch.object(minimal_core, 'MAX_CONTEXT_BYTES', len(first_whole.encode()) - 1):
            omitted = self.s.refresh('runtime', runs[0])
        self.assertEqual(omitted['status'], 'empty')
        self.assertEqual(self.s.runtime_slot(runs[0])['text'], '')

    def test_cached_delivery_rechecks_current_count_and_byte_caps(self):
        produced, raw, rid, _ = self.prepare()
        for name, value in [('MAX_LESSONS', 0), ('MAX_CONTEXT_BYTES', 1)]:
            with self.subTest(bound=name):
                current = self.s.refresh('runtime', produced['run_id'])
                self.assertEqual(current['status'], 'injected')
                with patch.object(minimal_core, name, value):
                    rejected = self.s.consume_cached('runtime', produced['run_id'], current['packet_id'])
                self.assertEqual(rejected['status'], 'empty')
                self.assertEqual(self.s.runtime_slot(produced['run_id'])['text'], '')

    def test_same_instance_runtime_boundary_prevents_refresh_between_clear_and_tool(self):
        produced, raw, rid, _ = self.prepare()
        run_id = produced['run_id']
        cleared, release, refresh_attempted, refresh_done = Event(), Event(), Event(), Event()
        original_clear, original_put = self.s._clear, self.s._put
        observed = {}
        def controlled_clear(actor, current_run):
            old = original_clear(actor, current_run)
            if current_thread().name == 'audit-paused-tool':
                cleared.set()
                if not release.wait(timeout=5):
                    raise RuntimeError('Audit did not release paused tool')
            return old
        def observe_put(record_id, kind, body):
            if kind == 'tool_outcome':
                # Observe the slot at the actual tool-result boundary, before a
                # subsequently legal refresh can change it.
                observed['slot_at_tool_result'] = self.s.runtime_slot(run_id)
            return original_put(record_id, kind, body)
        def tool():
            try:
                observed['tool'] = self.s.tool_action('runtime', run_id, 'inspect')
            except Exception as exc:
                observed['tool_error'] = repr(exc)
        def refresh():
            refresh_attempted.set()
            try:
                observed['refresh'] = self.s.refresh('runtime', run_id)
            except Exception as exc:
                observed['refresh_error'] = repr(exc)
            finally:
                refresh_done.set()
        self.s._clear, self.s._put = controlled_clear, observe_put
        first = Thread(target=tool, name='audit-paused-tool')
        second = Thread(target=refresh, name='audit-concurrent-refresh')
        first.start()
        second_started = False
        try:
            self.assertTrue(cleared.wait(timeout=5))
            second.start()
            second_started = True
            self.assertTrue(refresh_attempted.wait(timeout=5))
            self.assertFalse(refresh_done.wait(timeout=0.1), 'Concurrent refresh entered while the tool boundary was incomplete')
        finally:
            release.set()
            first.join(timeout=5)
            if second_started:
                second.join(timeout=5)
            self.s._clear, self.s._put = original_clear, original_put
        self.assertFalse(first.is_alive())
        self.assertFalse(second.is_alive())
        self.assertNotIn('tool_error', observed)
        self.assertNotIn('refresh_error', observed)
        self.assertIsNone(observed['tool']['injection_id'])
        self.assertEqual(observed['slot_at_tool_result']['text'], '')
        self.assertEqual(observed['refresh']['status'], 'injected')
        self.assertEqual(self.s.runtime_slot(run_id)['injection_id'], observed['refresh']['injection_id'])


class RecordedResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.records = []

    def addSuccess(self, test):
        super().addSuccess(test)
        self.records.append({'test': test.id(), 'status': 'PASS'})

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.records.append({'test': test.id(), 'status': 'FAIL', 'detail': self._exc_info_to_string(err, test)})

    def addError(self, test, err):
        super().addError(test, err)
        self.records.append({'test': test.id(), 'status': 'ERROR', 'detail': self._exc_info_to_string(err, test)})


def main():
    paths = [ROOT / 'minimal/service.py', Path(__file__), ROOT / 'VALIDATION_SPEC.md']
    hashes_before = {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest() for p in paths}
    start = time.perf_counter()
    output = io.StringIO()
    result = unittest.TextTestRunner(stream=output, verbosity=2, resultclass=RecordedResult).run(unittest.defaultTestLoader.loadTestsFromTestCase(PersistenceAudit))
    hashes_after = {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest() for p in paths}
    report = {
        'report_date': '2026-12-09', 'scope': 'Independent local SQLite persistence and adversarial audit; no model or external service.',
        'tests_run': result.testsRun, 'successful': result.wasSuccessful(),
        'tests': result.records, 'elapsed_seconds': round(time.perf_counter() - start, 3),
        'source_hashes_before': hashes_before, 'source_hashes_after': hashes_after,
        'stable_snapshot_during_run': hashes_before == hashes_after,
        'fault_injection': ['F1 ingest/adopt before commit via declared local hook',
                            'F2 ingest/adopt commit then lost reply, replayed from genuinely new Python processes',
                            'F3 committed slot clearing before failed lookup',
                            'SQLite trigger abort during injection receipt insertion'],
        'concurrency': 'Two distinct SQLite connections, two threads, barrier-coordinated CAS attempts.',
        'runtime_concurrency': 'Separate controlled two-thread regression on one service instance; one active runtime-owning service instance/process per DB is required.',
        'known_prior_counterexample': 'results/independent_runtime_race_before_fix.json records failure on the prior 600-line source.',
        'limits': ['SQLite local transactions do not establish PG/Mongo/distributed behavior.',
                   'Principals/PDP remain explicitly local fixtures.',
                   'Runtime slot is durable local state, not a remote model request.',
                   'Multiple active service instances/processes operating on the same runtime run remain unsupported; adoption CAS is a different operation.',
                   'No long-term maintenance cost or task efficacy measurement.',
                   'Private DB introspection and controlled fault hooks are test-only.'],
        'test_output': output.getvalue()}
    report_dir = ROOT / 'results'
    report_dir.mkdir(exist_ok=True)
    history = report_dir / 'audit_history.jsonl'
    with history.open('a') as stream:
        stream.write(json.dumps(report, ensure_ascii=False) + '\n')
    (report_dir / 'audit_results.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(output.getvalue())
    print(json.dumps({'tests_run': result.testsRun, 'successful': result.wasSuccessful(), 'stable_snapshot_during_run': report['stable_snapshot_during_run']}))
    return 0 if result.wasSuccessful() and report['stable_snapshot_during_run'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
