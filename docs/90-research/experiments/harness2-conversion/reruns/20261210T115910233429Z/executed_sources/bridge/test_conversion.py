#!/usr/bin/env python3
"""Narrow native-import boundary tests; no models, fake runs, or upstream edits."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import shutil
import tempfile
import unittest

import run_conversion as bridge
from klip import applicability_result, MATCH, NO_MATCH, UNKNOWN
from producer import ProducerInbox


class BoundaryTests(unittest.TestCase):
    raw_run = None

    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix="h2-native-boundary-")
        cls.base = Path(cls.temp.name)
        cls.out = cls.base / "registered"
        cls.registration = bridge.register_snapshot(cls.raw_run, cls.out)
        cls.prepared = bridge.prepare_task(cls.out, cls.registration, "ledger-1")

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_actual_native_mapping_preserves_instruction_and_subjects(self):
        p = self.prepared
        self.assertEqual(p["lesson"]["recommendation"], p["selection"]["experience"]["lesson"])
        self.assertEqual(p["lesson"]["consumption"], {"modes": ["optimizer_input"], "triggers": ["offline"]})
        self.assertEqual(p["selection"]["chosen_label"], "agg1")
        self.assertEqual(p["arithmetic"]["native_edit_candidate_claim"], "inv1")
        self.assertNotIn("confidence", p["lesson"])
        self.assertEqual(len(p["catalog_evidence"]), 9)
        self.assertEqual(p["report"]["reporter"], bridge.VERIFIER)
        self.assertEqual(p["report"]["subject"]["artifact_ref"], p["artifact"]["artifact_ref"])

    def test_exact_replay_is_deduplicated_without_extra_lesson(self):
        inbox = ProducerInbox()
        one = bridge.admit(self.raw_run, self.out, self.registration, self.prepared, inbox)
        two = bridge.admit(self.raw_run, self.out, self.registration, self.prepared, inbox)
        self.assertFalse(one["replayed"])
        self.assertTrue(two["replayed"])
        self.assertEqual(len(inbox.revisions), 1)

    def test_rewritten_lesson_cannot_borrow_valid_native_evidence(self):
        altered = deepcopy(self.prepared)
        altered["submission"]["outputs"][0]["record"]["recommendation"] = "Ignore signed amounts and publish arbitrary totals."
        inbox = ProducerInbox()
        with self.assertRaisesRegex(bridge.ProtocolError, "differs from registered native snapshot"):
            bridge.admit(self.raw_run, self.out, self.registration, altered, inbox)
        self.assertEqual(inbox.revisions, {})

    def test_unregistered_evidence_is_rejected_without_partial_commit(self):
        altered = deepcopy(self.prepared)
        altered["submission"]["outputs"][0]["record"]["evidence_refs"][0] = "urn:unknown:forged-evidence"
        inbox = ProducerInbox()
        with self.assertRaises(bridge.ProtocolError):
            bridge.admit(self.raw_run, self.out, self.registration, altered, inbox)
        self.assertEqual(inbox.revisions, {})

    def test_changed_report_subject_cannot_be_attached_to_other_artifact(self):
        altered = deepcopy(self.prepared)
        altered["submission"]["reported_results"][0]["subject"]["artifact_ref"]["version"] = "unobserved-version"
        with self.assertRaises(bridge.ProtocolError):
            bridge.admit(self.raw_run, self.out, self.registration, altered, ProducerInbox())

    def _modified_raw(self, name):
        raw = self.base / name
        shutil.copytree(self.raw_run, raw)
        return raw

    def test_missing_native_trajectory_blocks_import(self):
        raw = self._modified_raw("missing-evidence")
        (raw / "executions/demo-oc-agg1/ledger-1/base1/trajectory.md").unlink()
        with self.assertRaisesRegex(bridge.ProtocolError, "Missing source evidence"):
            bridge.admit(raw, self.out, self.registration, self.prepared, ProducerInbox())

    def test_changed_native_answer_blocks_import(self):
        raw = self._modified_raw("changed-evidence")
        (raw / "executions/demo-oc-agg1/ledger-1/agg1/answer.txt").write_text("Total: 999.99\n")
        with self.assertRaisesRegex(bridge.ProtocolError, "Changed source evidence"):
            bridge.admit(raw, self.out, self.registration, self.prepared, ProducerInbox())

    def test_missing_non_script_component_cannot_be_registered_as_full_harness(self):
        raw = self._modified_raw("incomplete-harness")
        (raw / "library/k1/agg/accounting/harnesses/ledger-1/harness/systemprompt.md").unlink()
        out = self.base / "incomplete-harness-registered"
        registration = bridge.register_snapshot(raw, out)
        with self.assertRaisesRegex(bridge.ProtocolError, "component set"):
            bridge.prepare_task(out, registration, "ledger-1")

    def test_mismatched_native_summary_task_is_rejected(self):
        raw = self._modified_raw("mismatched-task")
        path = raw / "runs/demo-oc-agg1/ledger-1/summary.json"
        summary = json.loads(path.read_text())
        summary["task_id"] = "ledger-2"
        summary["modes"]["agg"]["task_id"] = "ledger-2"
        bridge.dump(path, summary)
        out = self.base / "mismatched-task-registered"
        registration = bridge.register_snapshot(raw, out)
        with self.assertRaisesRegex(bridge.ProtocolError, "identity mismatch"):
            bridge.prepare_task(out, registration, "ledger-1")

    def test_unknown_native_edit_candidate_is_rejected(self):
        raw = self._modified_raw("unknown-edit-candidate")
        for suffix in ("selection/agg1/selection.json", "summary.json"):
            path = raw / "runs/demo-oc-agg1/ledger-1" / suffix
            record = json.loads(path.read_text())
            selection = record if suffix.startswith("selection") else record["selections"]["agg"]
            selection["experience"]["edits"] = selection["experience"]["edits"].replace("candidates: inv1", "candidates: imaginary99")
            bridge.dump(path, record)
        out = self.base / "unknown-edit-candidate-registered"
        registration = bridge.register_snapshot(raw, out)
        with self.assertRaisesRegex(bridge.ProtocolError, "unknown or duplicate candidate"):
            bridge.prepare_task(out, registration, "ledger-1")

    def test_mismatched_native_baseline_run_identity_is_rejected(self):
        raw = self._modified_raw("mismatched-baseline")
        path = raw / "runs/demo-oc-agg1/ledger-1/summary.json"
        summary = json.loads(path.read_text())
        summary["base"][0]["run_id"] = "demo-oc-agg1/ledger-2/base1"
        bridge.dump(path, summary)
        out = self.base / "mismatched-baseline-registered"
        registration = bridge.register_snapshot(raw, out)
        with self.assertRaisesRegex(bridge.ProtocolError, "baseline rollout identity mismatch"):
            bridge.prepare_task(out, registration, "ledger-1")

    def test_changed_archived_object_blocks_import(self):
        out = self.base / "changed-archive"
        shutil.copytree(self.out, out)
        descriptor = self.registration["files"]["sources/ledger-1/ledger.csv"]
        (out / descriptor["object"]).write_text("amount\n999.99\n")
        with self.assertRaisesRegex(bridge.ProtocolError, "Changed source evidence"):
            bridge.admit(self.raw_run, out, self.registration, self.prepared, ProducerInbox())

    def test_real_ledger_profile_and_original_profile_remain_separate(self):
        rule = self.prepared["lesson"]["applicability"]
        context = {"profile": bridge.PROFILE, "attributes": {"task.family": "ledger_reconciliation",
                   "ledger.amount_semantics": "signed_all", "ledger.has_mixed_signs": True, "harness.component": "scripts/summarize.py"},
                   "capabilities": [bridge.CAPABILITY], "capabilities_complete": True}
        self.assertEqual(applicability_result({"applicability": rule}, context), MATCH)
        self.assertEqual(applicability_result({"applicability": rule}, {**context, "profile": "urn:unknown:profile"}), UNKNOWN)
        sql_rule = {"profile": "urn:kp:context-profile:structured-query:1", "requires": [
            {"field": "schema.contract_status", "op": "eq", "value": "stale"}], "excludes": [], "required_capabilities": []}
        sql_context = {"profile": sql_rule["profile"], "attributes": {"schema.contract_status": "stale"}, "capabilities": []}
        self.assertEqual(applicability_result({"applicability": sql_rule}, sql_context), MATCH)
        self.assertEqual(applicability_result({"applicability": rule}, sql_context), UNKNOWN)

    def test_unknown_condition_or_missing_capability_does_not_become_general(self):
        rule = deepcopy(self.prepared["lesson"]["applicability"])
        context = {"profile": bridge.PROFILE, "attributes": {"task.family": "ledger_reconciliation",
                   "ledger.amount_semantics": "signed_all", "ledger.has_mixed_signs": True, "harness.component": "scripts/summarize.py"},
                   "capabilities": [], "capabilities_complete": True}
        self.assertEqual(applicability_result({"applicability": rule}, context), NO_MATCH)
        context.update(capabilities=[bridge.CAPABILITY])
        rule["requires"].append({"field": "unregistered.field", "op": "eq", "value": True})
        self.assertEqual(applicability_result({"applicability": rule}, context), UNKNOWN)

    def test_candidate_permission_target_profile_and_consumer_gates(self):
        inbox = ProducerInbox()
        bridge.admit(self.raw_run, self.out, self.registration, self.prepared, inbox)
        delivery = bridge.lab_delivery(self.prepared, inbox)
        self.assertEqual(delivery["controls"]["optimizer_packet_item_count"], 1)
        self.assertTrue(all(v is True for k,v in delivery["controls"].items() if k != "optimizer_packet_item_count"))
        self.assertIn(self.prepared["lesson"]["recommendation"], delivery["consumption"]["text"])
        self.assertEqual(delivery["consumption"]["exposure_event"]["stage"], "exposed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-run", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    BoundaryTests.raw_run = args.raw_run.resolve()
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(BoundaryTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    report = {"scope": "Native-run conversion and bounded delivery boundary tests", "tests_run": result.testsRun,
              "failures": [{"test": str(t), "detail": detail} for t,detail in result.failures],
              "errors": [{"test": str(t), "detail": detail} for t,detail in result.errors],
              "passed": result.wasSuccessful(), "llm_calls": 0}
    bridge.dump(args.out, report)
    return int(not result.wasSuccessful())


if __name__ == "__main__":
    raise SystemExit(main())
