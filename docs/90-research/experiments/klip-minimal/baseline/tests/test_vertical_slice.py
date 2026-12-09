"""Real local ASGI calls across reference modules; no model or external service."""
import copy
import json
from pathlib import Path
import sys
import unittest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"reference"))
from fastapi.testclient import TestClient
from vertical_slice import NOW, SOURCE, TARGET, create_app


class VerticalSliceTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.client = TestClient(self.app)
        self.svc = self.app.state.service

    def post(self, path, body=None, actor="runtime", status=200):
        response = self.client.post(path,json=body,headers={"X-Demo-Principal":actor})
        self.assertEqual(response.status_code,status,response.text)
        return response.json()

    def prepare(self, adopt=True):
        produced = self.post("/demo/runs",actor="producer")
        receipt = self.post("/producer/submissions",produced["submission"],actor="producer")
        rid = receipt["outputs"][0]["revision_id"]
        accepted = self.post("/review/adopt/"+rid,{"expected_slot_generation":0},actor="reviewer") if adopt else None
        return produced, rid, accepted

    def refresh(self, run_id):
        return self.post("/runtime/"+run_id+"/refresh")

    def outcome_body(self, tool_result, result=None):
        iid = tool_result["injection_id"]
        receipt = self.svc.state.injections[iid]
        return {"injection_id":iid, "event":{"protocol_version":"0.1", "type":"UsageEvent", "event_id":iid+":outcome",
            "source":"urn:demo:runtime:runtime", "occurred_at":NOW.isoformat(), "run_id":receipt["run_id"], "target":copy.deepcopy(TARGET),
            "stage":"outcome", "selection_set_id":receipt["packet_id"], "observation_basis":"Local scripted tool result; bundle observation, no causal benefit claim.",
            "lesson_refs":copy.deepcopy(receipt["lesson_refs"]), "outcome":{"scope":"bundle", "result":result or tool_result["result"],
            "evidence_refs":[tool_result["evidence_ref"]]}}}

    def test_real_trace_candidate_then_exact_revision_reaches_runtime_slot(self):
        produced, rid, _ = self.prepare(adopt=False)
        run_id = produced["run_id"]
        self.assertEqual([x["status"] for x in produced["trace"]],["failure","success","success"])
        self.assertEqual(produced["trace"][-1]["value"],100)
        empty = self.refresh(run_id)
        self.assertEqual(empty["status"],"empty")
        self.assertEqual(self.svc.state.events.events,{})
        admitted = produced["submission"]["outputs"][0]["record"]
        self.assertEqual(self.svc.state.revisions.records[rid],admitted)
        self.post("/review/adopt/"+rid,{"expected_slot_generation":0},actor="reviewer")
        injected = self.refresh(run_id)
        rendered = json.loads(self.svc.state.probes[run_id].advisory_slot)
        self.assertEqual(injected["revision_ids"],[rid])
        self.assertEqual(rendered["revision_id"],rid)
        self.assertEqual(rendered["recommendation"],admitted["recommendation"])
        self.assertEqual(rendered["origin"]["run_id"],produced["source_run_id"])
        self.assertNotEqual(produced["source_run_id"],run_id)
        self.assertEqual(self.svc.state.packets[injected["packet_id"]]["run_id"],run_id)
        event = next(iter(self.svc.state.events.events.values()))
        self.assertEqual(event["stage"],"exposed")
        self.assertIn("no model invocation",event["observation_basis"])
        receipt = self.svc.state.injections[injected["injection_id"]]
        self.assertEqual(receipt["slot_sha256"],injected["slot_sha256"])

    def test_canonical_write_conflict_rolls_back_ingress_and_receipt_together(self):
        produced = self.post("/demo/runs",actor="producer")
        conflicting = copy.deepcopy(produced["submission"]["outputs"][0]["record"])
        conflicting["recommendation"] = "Pre-existing different immutable content"
        self.svc.state.revisions.ingest(conflicting)
        self.post("/producer/submissions",produced["submission"],actor="producer",status=409)
        self.assertEqual(self.svc.state.inbox.revisions,{})
        self.assertEqual(self.svc.state.inbox.receipts,{})
        self.assertEqual(self.svc.state.inbox.evidence_pins,{})
        self.assertEqual(self.svc.state.revisions.records[conflicting["revision_id"]],conflicting)

    def test_selected_slot_switch_is_atomic_and_stale_cas_leaves_no_review_writes(self):
        first, first_rid, adoption = self.prepare()
        old_packet = self.refresh(first["run_id"])["packet_id"]
        second, second_rid, _ = self.prepare(adopt=False)
        for invalid_generation in (True,1.0,-1):
            self.post("/review/adopt/"+second_rid,{"expected_slot_generation":invalid_generation},actor="reviewer",status=409)
        self.post("/review/adopt/"+second_rid,{"expected_slot_generation":0},actor="reviewer",status=409)
        self.assertEqual(len(self.svc.state.assessments),1)
        self.assertEqual(len(self.svc.state.bindings._records),1)
        changed = self.post("/review/adopt/"+second_rid,{"expected_slot_generation":1},actor="reviewer")
        self.assertEqual(changed["slot"]["generation"],2)
        self.assertEqual(self.svc.state.bindings.get(adoption["binding"]["binding_id"])["serving_state"],"active")
        self.post("/runtime/"+first["run_id"]+"/consume/"+old_packet,status=409)
        self.assertEqual(self.svc.state.probes[first["run_id"]].advisory_slot,"")
        self.assertEqual(self.refresh(first["run_id"])["revision_ids"],[second_rid])

    def test_evidence_invalidation_blocks_cached_packet_without_index_refresh(self):
        produced, rid, adoption = self.prepare()
        packet = self.refresh(produced["run_id"])["packet_id"]
        self.post("/review/retract",{"kind":"evidence","ref":produced["evidence_id"]},actor="reviewer")
        self.post("/runtime/"+produced["run_id"]+"/consume/"+packet,status=409)
        self.assertEqual(self.svc.state.probes[produced["run_id"]].advisory_slot,"")
        self.assertEqual(self.svc.state.bindings.get(adoption["binding"]["binding_id"])["serving_state"],"active")
        self.assertEqual(len(self.svc.state.events.events),1)

    def test_retracted_assessment_blocks_cached_packet_and_tool_boundary_clears_slot(self):
        produced, rid, adoption = self.prepare()
        run_id = produced["run_id"]
        packet = self.refresh(run_id)["packet_id"]
        self.post("/review/retract",{"kind":"assessment","ref":adoption["assessment"]["assessment_id"]},actor="reviewer")
        # Bypass refresh intentionally: the tool boundary must still remove stale text.
        outcome = self.post("/runtime/"+run_id+"/tool",{"action":"inspect"})
        self.assertEqual(outcome["guidance_status"],"baseline_ineligible")
        self.assertIsNone(outcome["injection_id"])
        self.assertEqual(self.svc.state.probes[run_id].advisory_slot,"")
        self.post("/runtime/"+run_id+"/consume/"+packet,status=409)
        self.assertEqual(len(self.svc.state.events.events),1)

    def test_step_change_invalidates_cached_context_and_requires_recomposition(self):
        produced, rid, _ = self.prepare()
        run_id = produced["run_id"]
        first = self.refresh(run_id)
        self.post("/runtime/"+run_id+"/step")
        self.post("/runtime/"+run_id+"/consume/"+first["packet_id"],status=409)
        self.assertEqual(self.svc.state.probes[run_id].advisory_slot,"")
        second = self.refresh(run_id)
        self.assertNotEqual(self.svc.state.packets[first["packet_id"]]["context_fingerprint"],
                            self.svc.state.packets[second["packet_id"]]["context_fingerprint"])
        self.assertEqual(len(self.svc.state.events.events),2)

    def test_failed_or_empty_refresh_never_restores_previous_slot(self):
        produced, rid, _ = self.prepare()
        run_id = produced["run_id"]
        self.refresh(run_id)
        self.svc.state.retrieval_unavailable = True
        self.post("/runtime/"+run_id+"/refresh",status=503)
        self.assertEqual(self.svc.state.probes[run_id].advisory_slot,"")
        self.assertEqual(len(self.svc.state.events.events),1)
        self.svc.state.retrieval_unavailable = False
        self.refresh(run_id)
        self.post("/review/retract",{"kind":"source","ref":SOURCE},actor="reviewer")
        self.assertEqual(self.refresh(run_id)["status"],"empty")
        self.assertEqual(self.svc.state.probes[run_id].advisory_slot,"")
        self.assertEqual(len(self.svc.state.events.events),2)

    def test_usage_requires_actual_injection_subject_and_observed_result_then_dedupes(self):
        produced, rid, _ = self.prepare()
        run_id = produced["run_id"]
        baseline = self.post("/runtime/"+run_id+"/tool",{"action":"query","field":"missing"})
        self.refresh(run_id)
        tool = self.post("/runtime/"+run_id+"/tool",{"action":"query","field":"missing"})
        good = self.outcome_body(tool)
        bad = copy.deepcopy(good)
        bad["event"]["outcome"]["result"] = "success"
        self.post("/runtime/usage",bad,status=409)
        bad = copy.deepcopy(good)
        bad["event"]["outcome"]["evidence_refs"] = [baseline["evidence_ref"]]
        self.post("/runtime/usage",bad,status=409)
        bad = copy.deepcopy(good)
        bad["event"]["target"]["project_id"] = "urn:demo:project:other"
        self.post("/runtime/usage",bad,status=409)
        bad = copy.deepcopy(good)
        bad["event"]["lesson_refs"][0]["revision_id"] = "urn:demo:revision:forged"
        self.post("/runtime/usage",bad,status=409)
        # Historical observations remain valid after withdrawal; they cannot reactivate anything.
        self.post("/review/retract",{"kind":"source","ref":SOURCE},actor="reviewer")
        self.assertTrue(self.post("/runtime/usage",good)["inserted"])
        self.assertFalse(self.post("/runtime/usage",good)["inserted"])
        bad = copy.deepcopy(good)
        bad["event"]["event_id"] += ":new-id"
        self.post("/runtime/usage",bad,status=409)
        self.assertEqual(len(self.svc.state.events.events),3)  # Two actual slot writes + one outcome.

    def test_zero_lesson_outcomes_are_evidence_and_lessons_never_grant_tools(self):
        produced, rid, _ = self.prepare(adopt=False)
        run_id = produced["run_id"]
        self.assertEqual(self.refresh(run_id)["status"],"empty")
        outcome = self.post("/runtime/"+run_id+"/tool",{"action":"query","field":"net_total"})
        self.assertEqual(outcome["type"],"TaskOutcome")
        self.assertIsNone(outcome["injection_id"])
        self.assertEqual(self.svc.state.events.events,{})
        self.post("/review/adopt/"+rid,{"expected_slot_generation":0},actor="reviewer")
        self.refresh(run_id)
        self.svc.state.tools_allowed["runtime"] = False
        self.post("/runtime/"+run_id+"/tool",{"action":"query","field":"net_total"},status=403)
        self.assertEqual(self.svc.state.probes[run_id].advisory_slot,"")
        self.post("/review/retract",{"kind":"source","ref":SOURCE},actor="reviewer")
        self.post("/runtime/"+run_id+"/tool",{"action":"inspect"},status=403)
        self.assertEqual(len(self.svc.state.task_outcomes),1)

    def test_other_runtime_cannot_consume_or_report_an_owned_packet(self):
        produced, rid, _ = self.prepare()
        run_id = produced["run_id"]
        current = self.refresh(run_id)
        before = self.svc.state.probes[run_id].advisory_slot
        self.post("/runtime/"+run_id+"/consume/"+current["packet_id"],actor="other",status=403)
        self.assertEqual(self.svc.state.probes[run_id].advisory_slot,before)
        tool = self.post("/runtime/"+run_id+"/tool",{"action":"query","field":"net_total"})
        self.post("/runtime/usage",self.outcome_body(tool),actor="other",status=403)


if __name__ == "__main__":
    unittest.main()
