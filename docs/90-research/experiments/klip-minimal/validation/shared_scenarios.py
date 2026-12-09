"""Compare observable service behavior without modifying either implementation.

These scenarios use the same high-level interface on both variants. The baseline
already has that interface; this suite does not claim a caller-complexity win.
It runs deterministic local tools, never an LLM or a native agent framework.
"""
from __future__ import annotations

import argparse
import copy
from datetime import datetime, timezone
import hashlib
import importlib
import json
from pathlib import Path
import sys
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "baseline" / "reference"))
sys.path.insert(0, str(ROOT))
from vertical_slice import DemoService, NOW, SOURCE, TARGET, TOOL
from klip import ProtocolError
from fastapi import HTTPException


def scenario(*gates):
    def mark(fn):
        fn.gates = gates
        return fn
    return mark


class Driver:
    """Observation adapter only; no implementation policy is reproduced here."""
    def __init__(self, variant, directory):
        self.variant = variant
        if variant == "A_full_reference":
            self.svc = DemoService()
            self.policy = None
            self.errors = (ProtocolError, HTTPException)
        else:
            module = importlib.import_module("minimal.service")
            self.policy = module.DemoPolicy()
            self.svc = module.LessonsService(str(Path(directory) / "lessons.sqlite3"), policy=self.policy)
            self.errors = (module.LessonError,)

    def close(self):
        if hasattr(self.svc, "close"):
            self.svc.close()

    def produce(self):
        return self.svc.produce("producer")

    def ingest(self, submission, actor="producer"):
        return self.svc.ingest(actor, json.dumps(submission, separators=(",", ":")).encode())

    @staticmethod
    def stable_receipt(receipt):
        # A truthfully annotates replayed=True. Identity and outputs must stay
        # stable, while this transport annotation may describe the new request.
        return {k: v for k, v in receipt.items() if k != "replayed"}

    def tool(self, run_id, action, field):
        result = self.svc.tool_action("runtime", run_id, action, field)
        if isinstance(result["result"], dict):
            return {**result, "raw_tool_result": result["result"], "result": result["result"]["status"]}
        return result

    def usage(self, actor, body):
        before = self.counts()["events"]
        receipt = self.svc.usage(actor, body)
        # B returns acceptance, A exposes insertion. The observable insertion
        # property is checked against the persisted event count on both sides.
        return {**receipt, "inserted": self.counts()["events"] > before}

    def prepare(self, adopt=True):
        produced = self.produce()
        receipt = self.ingest(produced["submission"])
        rid = receipt["outputs"][0]["revision_id"]
        accepted = self.svc.adopt("reviewer", rid, 0) if adopt else None
        return produced, rid, accepted

    def slot(self, run_id):
        if self.variant == "A_full_reference":
            return self.svc.state.probes[run_id].advisory_slot
        value = self.svc.runtime_slot(run_id)
        return value if isinstance(value, str) else value.get("text", value.get("advisory_slot", ""))

    def revision(self, rid):
        if self.variant == "A_full_reference":
            return copy.deepcopy(self.svc.state.revisions.records[rid])
        return self.svc.get_revision(rid)

    def injection(self, iid):
        if self.variant == "A_full_reference":
            return copy.deepcopy(self.svc.state.injections[iid])
        return self.svc.get_injection(iid)

    def counts(self):
        if self.variant == "A_full_reference":
            s = self.svc.state
            return {"revisions": len(s.revisions.records), "assessments": len(s.assessments),
                    "adoptions": len(s.bindings._records), "events": len(s.events.events),
                    "observations": len(s.task_outcomes)}
        return self.svc.counts()

    def set_policy(self, field, value):
        setattr(self.svc.state if self.variant == "A_full_reference" else self.policy, field, value)

    def event_body(self, observation):
        iid = observation["injection_id"]
        receipt = self.injection(iid)
        return {"injection_id": iid, "event": {
            "protocol_version": "0.1", "type": "UsageEvent", "event_id": iid + ":outcome",
            "source": "urn:demo:runtime:runtime", "occurred_at": NOW.isoformat(),
            "run_id": receipt["run_id"], "target": copy.deepcopy(receipt["target"]),
            "stage": "outcome", "selection_set_id": receipt["packet_id"],
            "observation_basis": "Observed local dictionary-tool result; no model or causal benefit claim.",
            "lesson_refs": copy.deepcopy(receipt["lesson_refs"]),
            "outcome": {"scope": "bundle", "result": observation["result"],
                        "evidence_refs": [observation["evidence_ref"]]}}}


class SharedScenarios(unittest.TestCase):
    variant = "unset"

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory(prefix="klip-shared-")
        self.d = Driver(self.variant, self.directory.name)
        self.svc = self.d.svc

    def tearDown(self):
        if hasattr(self, "d"):
            self.d.close()
        self.directory.cleanup()

    def denied(self, fn, *args, **kwargs):
        with self.assertRaises(self.d.errors):
            fn(*args, **kwargs)

    def blocked_context(self, run_id, delivery_id):
        try:
            result = self.svc.consume_cached("runtime", run_id, delivery_id)
        except self.d.errors:
            pass
        else:
            # No portable-packet behavior is assumed on B. A 4xx and an
            # explicit empty result both block consumption at this boundary.
            self.assertEqual(result["status"], "empty")
            self.assertEqual(result["revision_ids"], [])
            self.assertIsNone(result["injection_id"])
            self.assertTrue(result.get("reason"))
        self.assertEqual(self.d.slot(run_id), "")

    def refresh(self, run_id):
        return self.svc.refresh("runtime", run_id)

    def tool(self, run_id, action="query", field="net_total"):
        return self.d.tool(run_id, action, field)

    @scenario("G03", "G10", "G11")
    def test_candidate_hidden_then_exact_revision_committed(self):
        p, rid, _ = self.d.prepare(adopt=False)
        run = p["run_id"]
        self.assertNotEqual(p["source_run_id"], run)
        self.assertEqual([x["status"] for x in p["trace"]], ["failure", "success", "success"])
        self.assertEqual(p["trace"][-1]["value"], 100)
        self.assertEqual(self.refresh(run)["status"], "empty")
        self.assertEqual(self.d.slot(run), "")
        self.assertEqual(self.d.counts()["events"], 0)
        self.svc.adopt("reviewer", rid, 0)
        got = self.refresh(run)
        self.assertEqual(got["status"], "injected")
        self.assertEqual(got["revision_ids"], [rid])
        admitted = p["submission"]["outputs"][0]["record"]
        self.assertEqual(self.d.revision(rid), admitted)
        self.assertIn(admitted["recommendation"], self.d.slot(run))
        receipt = self.d.injection(got["injection_id"])
        self.assertEqual(receipt["slot_sha256"], hashlib.sha256(self.d.slot(run).encode()).hexdigest())
        self.assertEqual(receipt["run_id"], run)
        self.assertEqual(self.d.counts()["events"], 1)

    @scenario("G01", "G13")
    def test_submission_replay_is_stable_and_changed_content_conflicts(self):
        p = self.d.produce()
        first = self.d.ingest(p["submission"])
        before = self.d.counts()
        self.assertEqual(self.d.stable_receipt(self.d.ingest(p["submission"])), self.d.stable_receipt(first))
        self.assertEqual(self.d.counts(), before)
        changed = copy.deepcopy(p["submission"])
        changed["outputs"][0]["record"]["recommendation"] = "Different immutable content."
        self.denied(self.d.ingest, changed)
        self.assertEqual(self.d.counts(), before)
        self.assertEqual(self.d.revision(first["outputs"][0]["revision_id"]), p["submission"]["outputs"][0]["record"])

    @scenario("G04")
    def test_producer_and_runtime_cannot_adopt_or_retract(self):
        p, rid, _ = self.d.prepare(adopt=False)
        before = self.d.counts()
        for actor in ("producer", "runtime", "other"):
            self.denied(self.svc.adopt, actor, rid, 0)
            self.denied(self.svc.retract, actor, "source", SOURCE)
        self.denied(self.d.ingest, p["submission"], actor="runtime")
        self.assertEqual(self.d.counts(), before)
        self.assertEqual(self.refresh(p["run_id"])["status"], "empty")

    @scenario("G06", "G10")
    def test_cas_rejection_has_no_partial_review_and_old_delivery_expires(self):
        p1, _, _ = self.d.prepare()
        old = self.refresh(p1["run_id"])
        p2, rid2, _ = self.d.prepare(adopt=False)
        before = self.d.counts()
        for invalid in (True, 1.0, -1, 0):
            self.denied(self.svc.adopt, "reviewer", rid2, invalid)
            self.assertEqual(self.d.counts(), before)
        adopted = self.svc.adopt("reviewer", rid2, 1)
        generation = adopted["slot"]["generation"] if "slot" in adopted else adopted["slot_generation"]
        self.assertEqual(generation, 2)
        self.blocked_context(p1["run_id"], old["packet_id"])
        self.assertEqual(self.d.slot(p1["run_id"]), "")
        self.assertEqual(self.refresh(p1["run_id"])["revision_ids"], [rid2])

    @scenario("G07", "G10")
    def test_evidence_invalidation_blocks_existing_delivery(self):
        p, _, _ = self.d.prepare()
        got = self.refresh(p["run_id"])
        self.svc.retract("reviewer", "evidence", p["evidence_id"])
        self.blocked_context(p["run_id"], got["packet_id"])
        self.assertEqual(self.d.slot(p["run_id"]), "")
        self.assertEqual(self.refresh(p["run_id"])["status"], "empty")
        self.assertEqual(self.d.counts()["events"], 1)

    @scenario("G05", "G10", "G14")
    def test_assessment_invalidation_checked_at_tool_boundary(self):
        p, _, adoption = self.d.prepare()
        self.refresh(p["run_id"])
        self.svc.retract("reviewer", "assessment", adoption["assessment"]["assessment_id"])
        outcome = self.tool(p["run_id"], "inspect", None)
        self.assertEqual(outcome["result"], "success")
        self.assertIsNone(outcome["injection_id"])
        self.assertEqual(self.d.slot(p["run_id"]), "")
        self.assertEqual(self.d.counts()["events"], 1)

    @scenario("G07", "G10")
    def test_source_retraction_blocks_cached_and_new_context(self):
        p, _, _ = self.d.prepare()
        got = self.refresh(p["run_id"])
        self.svc.retract("reviewer", "source", SOURCE)
        self.blocked_context(p["run_id"], got["packet_id"])
        self.assertEqual(self.d.slot(p["run_id"]), "")
        self.assertEqual(self.refresh(p["run_id"])["status"], "empty")

    @scenario("G07", "G08", "G10")
    def test_dependency_drift_blocks_cached_and_new_context(self):
        p, _, _ = self.d.prepare()
        got = self.refresh(p["run_id"])
        self.d.set_policy("dependencies", {TOOL: "2"})
        self.blocked_context(p["run_id"], got["packet_id"])
        self.assertEqual(self.d.slot(p["run_id"]), "")
        self.assertEqual(self.refresh(p["run_id"])["status"], "empty")

    @scenario("G10")
    def test_lookup_failure_does_not_restore_old_slot(self):
        p, _, _ = self.d.prepare()
        self.refresh(p["run_id"])
        self.d.set_policy("retrieval_unavailable", True)
        self.denied(self.svc.refresh, "runtime", p["run_id"])
        self.assertEqual(self.d.slot(p["run_id"]), "")
        self.assertEqual(self.d.counts()["events"], 1)
        self.d.set_policy("retrieval_unavailable", False)
        self.assertEqual(self.refresh(p["run_id"])["status"], "injected")

    @scenario("G10", "G11")
    def test_step_change_requires_fresh_context(self):
        p, _, _ = self.d.prepare()
        first = self.refresh(p["run_id"])
        self.svc.advance("runtime", p["run_id"])
        self.blocked_context(p["run_id"], first["packet_id"])
        self.assertEqual(self.d.slot(p["run_id"]), "")
        second = self.refresh(p["run_id"])
        a, b = self.d.injection(first["injection_id"]), self.d.injection(second["injection_id"])
        self.assertNotEqual(a["step"], b["step"])
        self.assertNotEqual(first["packet_id"], second["packet_id"])

    @scenario("G04", "G11")
    def test_other_runtime_cannot_consume_or_clear_owned_slot(self):
        p, _, _ = self.d.prepare()
        got = self.refresh(p["run_id"])
        before = self.d.slot(p["run_id"])
        self.denied(self.svc.consume_cached, "other", p["run_id"], got["packet_id"])
        self.denied(self.svc.refresh, "other", p["run_id"])
        self.assertEqual(self.d.slot(p["run_id"]), before)

    @scenario("G11")
    def test_same_owner_different_run_cannot_consume_delivery(self):
        p1, _, _ = self.d.prepare()
        got = self.refresh(p1["run_id"])
        p2, _, _ = self.d.prepare(adopt=False)
        self.blocked_context(p2["run_id"], got["packet_id"])
        self.assertEqual(self.d.slot(p2["run_id"]), "")
        self.assertNotEqual(self.d.slot(p1["run_id"]), "")

    @scenario("G12")
    def test_failed_observation_cannot_be_reported_as_success(self):
        p, _, _ = self.d.prepare()
        self.refresh(p["run_id"])
        outcome = self.tool(p["run_id"], field="missing")
        self.assertEqual(outcome["result"], "failure")
        body = self.d.event_body(outcome)
        body["event"]["outcome"]["result"] = "success"
        self.denied(self.svc.usage, "runtime", body)

    @scenario("G12", "G14")
    def test_baseline_observation_cannot_be_attributed_to_later_guidance(self):
        p, _, _ = self.d.prepare()
        baseline = self.tool(p["run_id"], field="missing")
        self.assertIsNone(baseline["injection_id"])
        self.refresh(p["run_id"])
        observed = self.tool(p["run_id"], field="missing")
        body = self.d.event_body(observed)
        body["event"]["outcome"]["evidence_refs"] = [baseline["evidence_ref"]]
        self.denied(self.svc.usage, "runtime", body)

    @scenario("G11", "G12")
    def test_previous_injection_observation_cannot_be_reassigned(self):
        p, _, _ = self.d.prepare()
        self.refresh(p["run_id"])
        old = self.tool(p["run_id"])
        self.svc.advance("runtime", p["run_id"])
        self.refresh(p["run_id"])
        current = self.tool(p["run_id"])
        body = self.d.event_body(current)
        body["event"]["outcome"]["evidence_refs"] = [old["evidence_ref"]]
        self.denied(self.svc.usage, "runtime", body)

    @scenario("G04", "G11", "G12")
    def test_forged_usage_subjects_are_rejected(self):
        p, _, _ = self.d.prepare()
        self.refresh(p["run_id"])
        observation = self.tool(p["run_id"])
        good = self.d.event_body(observation)
        for field, value in (("run_id", "urn:demo:run:forged"), ("selection_set_id", "urn:demo:packet:forged"),
                             ("event_id", "urn:demo:event:forged")):
            bad = copy.deepcopy(good)
            bad["event"][field] = value
            self.denied(self.svc.usage, "runtime", bad)
        bad = copy.deepcopy(good)
        bad["event"]["target"]["project_id"] = "urn:demo:project:forged"
        self.denied(self.svc.usage, "runtime", bad)
        bad = copy.deepcopy(good)
        bad["event"]["lesson_refs"][0]["revision_id"] = "urn:demo:revision:forged"
        self.denied(self.svc.usage, "runtime", bad)
        self.denied(self.svc.usage, "other", good)

    @scenario("G13")
    def test_historical_outcome_after_revoke_is_stable_without_reactivation(self):
        p, _, _ = self.d.prepare()
        self.refresh(p["run_id"])
        observation = self.tool(p["run_id"])
        body = self.d.event_body(observation)
        self.svc.retract("reviewer", "source", SOURCE)
        self.assertTrue(self.d.usage("runtime", body)["inserted"])
        before = self.d.counts()
        self.assertFalse(self.d.usage("runtime", body)["inserted"])
        self.assertEqual(self.d.counts(), before)
        changed = copy.deepcopy(body)
        changed["event"]["observation_basis"] = "Changed same-key payload."
        self.denied(self.svc.usage, "runtime", changed)
        self.assertEqual(self.refresh(p["run_id"])["status"], "empty")

    @scenario("G14")
    def test_zero_lesson_observation_is_retained_without_usage_event(self):
        p, _, _ = self.d.prepare(adopt=False)
        self.assertEqual(self.refresh(p["run_id"])["status"], "empty")
        observation = self.tool(p["run_id"])
        self.assertEqual(observation["result"], "success")
        self.assertIsNone(observation["injection_id"])
        self.assertIsNone(observation["packet_id"])
        self.assertEqual(self.d.counts()["observations"], 1)
        self.assertEqual(self.d.counts()["events"], 0)

    @scenario("G10", "G14")
    def test_guidance_does_not_grant_tool_permission(self):
        p, _, _ = self.d.prepare()
        self.refresh(p["run_id"])
        self.d.set_policy("tools_allowed", {"runtime": False, "other": False})
        self.denied(self.svc.tool_action, "runtime", p["run_id"], "query", "net_total")
        self.assertEqual(self.d.slot(p["run_id"]), "")
        self.assertEqual(self.d.counts()["observations"], 0)


class JsonResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.records = []

    def startTest(self, test):
        self.started = time.perf_counter()
        super().startTest(test)

    def record(self, test, status, error=None):
        self.records.append({"variant": test.variant, "test": test._testMethodName,
                             "gates": list(getattr(getattr(test, test._testMethodName), "gates", ())),
                             "layer": "service", "status": status,
                             "seconds": round(time.perf_counter()-self.started, 6), "error": error})

    def addSuccess(self, test):
        super().addSuccess(test)
        self.record(test, "PASS")

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.record(test, "FAIL", self._exc_info_to_string(err, test))

    def addError(self, test, err):
        super().addError(test, err)
        self.record(test, "ERROR", self._exc_info_to_string(err, test))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--variant", choices=("A", "B", "both"), default="both")
    parser.add_argument("--output", default=str(ROOT / "shared_results.json"))
    args = parser.parse_args()
    suite = unittest.TestSuite()
    variants = ["A_full_reference", "B_bounded_sqlite"] if args.variant == "both" else ["A_full_reference" if args.variant == "A" else "B_bounded_sqlite"]
    for variant in variants:
        case = type(variant, (SharedScenarios,), {"variant": variant})
        suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(case))
    result = unittest.TextTestRunner(verbosity=2, resultclass=JsonResult).run(suite)
    all_files = list((ROOT / "baseline" / "reference").glob("*.py")) + list((ROOT / "minimal").glob("*.py")) + [Path(__file__)]
    report = {"evaluated_at_utc": datetime.now(timezone.utc).isoformat(),
              "purpose": "Same service-level scenarios, not a maintenance-cost or model-quality benchmark.",
              "model_calls": 0, "native_frameworks": 0, "total": result.testsRun,
              "failures": len(result.failures), "errors": len(result.errors), "results": result.records,
              "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in all_files}}
    Path(args.output).write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n")
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
