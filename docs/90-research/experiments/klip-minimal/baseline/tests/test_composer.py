"""Contract tests for synthetic lessons-section assembly; no production SDK claims."""
import copy
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import sys
import unittest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"reference"))
from composer import compose, consume, consumption_event, mock_whitespace_counter, validate_packet
from klip import ProtocolError


def fixture(name):
    return json.loads((ROOT/"examples"/name).read_text())


class ComposerTests(unittest.TestCase):
    def setUp(self):
        self.lesson = fixture("lesson.json")
        self.binding = fixture("binding_a_active.json")
        self.payload = (ROOT/"examples/context.json").read_bytes()
        self.revisions = {self.lesson["revision_id"]:self.lesson}
        self.bindings = {self.binding["binding_id"]:self.binding}
        self.candidates = [{"revision_id":self.lesson["revision_id"],"binding_id":self.binding["binding_id"]}]
        self.now = datetime(2026,12,9,10,0,tzinfo=timezone.utc)
        self.epoch = "permissions-1"
        self.authorized = True
        self.packets = {}
        self.shared = {"run_id":"urn:example:run:202","consumer_mode":"executor_guidance","trigger":"before_tool",
            "recipe_version":"demo-recipe-1","now":self.now,"token_counter":mock_whitespace_counter,
            "tokenizer_version":"mock-whitespace-v1-NOT-MODEL-TOKENS","trusted_revision":lambda key:copy.deepcopy(self.revisions.get(key)),
            "trusted_binding":lambda key:copy.deepcopy(self.bindings.get(key)),"authorize":lambda *args:self.authorized,
            "dependency_version":lambda key:"1","current_permission_epoch":lambda target:self.epoch}

    def build(self, **options):
        args = {**self.shared,"packet_id":"urn:example:packet:"+str(len(self.packets)),"ttl_seconds":60,"token_budget":10000,**options}
        packet = compose(self.candidates,self.payload,**args)
        self.packets[packet["packet_id"]] = copy.deepcopy(packet)  # Trusted ephemeral issuer cache.
        return packet

    def read(self, packet, payload=None, **options):
        args = {**self.shared,"current_token_budget":10000,"event_id":"urn:example:event:exposed:202",
                "event_source":"urn:example:runtime:a","trusted_packet":lambda key:copy.deepcopy(self.packets.get(key)),**options}
        return consume(packet,self.payload if payload is None else payload,**args)

    def add_lesson(self, suffix, modes=None):
        lesson,binding = copy.deepcopy(self.lesson),copy.deepcopy(self.binding)
        lesson["lesson_id"] += ":"+suffix
        lesson["revision_id"] += ":"+suffix
        binding["binding_id"] += ":"+suffix
        binding["revision_id"] = lesson["revision_id"]
        if modes is not None:
            lesson["consumption"]["modes"] = modes
        self.revisions[lesson["revision_id"]] = lesson
        self.bindings[binding["binding_id"]] = binding
        self.candidates.append({"revision_id":lesson["revision_id"],"binding_id":binding["binding_id"]})
        return lesson,binding

    def test_atomic_budget_omits_whole_lesson_and_preserves_all_qualifiers(self):
        packet = self.build()
        body = json.loads(packet["items"][0]["rendered"])
        for field in ("recommendation","applicability","limitations","dependencies","origin","source_refs"):
            self.assertEqual(body[field],self.lesson[field])
        self.assertEqual(body["revision_id"],self.lesson["revision_id"])
        exact = self.build(token_budget=packet["tokens_used"])
        self.assertEqual(exact["items"],packet["items"])
        too_small = self.build(token_budget=packet["tokens_used"]-1)
        self.assertEqual(too_small["items"],[])
        self.assertEqual(too_small["omissions"][0]["reason"],"token_budget")

    def test_counts_complete_joined_section_including_separator(self):
        self.add_lesson("other")
        packet = self.build(token_counter=len,tokenizer_version="mock-characters-v1",token_budget=100000)
        self.assertEqual(packet["tokens_used"],sum(item["tokens"] for item in packet["items"])+2)
        read = self.read(packet,token_counter=len,tokenizer_version="mock-characters-v1",current_token_budget=100000)
        self.assertEqual(len(read["text"]),packet["tokens_used"])

    def test_missing_or_denied_authorization_leaks_no_candidate_in_omissions(self):
        for callback in (None,lambda *args:False):
            packet = self.build(authorize=callback)
            self.assertEqual(packet["items"],[])
            self.assertEqual(packet["omissions"],[])
            self.assertNotIn(self.lesson["revision_id"],json.dumps(packet))

    def test_two_consumer_roles_select_different_lessons(self):
        optimizer,_ = self.add_lesson("optimizer",["optimizer_input"])
        executor_packet = self.build()
        optimizer_packet = self.build(consumer_mode="optimizer_input",trigger="offline")
        self.assertEqual(len(executor_packet["items"]),1)
        self.assertEqual(len(optimizer_packet["items"]),2)
        self.assertNotEqual(executor_packet["context_fingerprint"],optimizer_packet["context_fingerprint"])
        self.assertEqual(executor_packet["omissions"],[{"revision_id":optimizer["revision_id"],"reason":"consumer_mode"}])

    def test_wrong_trigger_and_consumer_mismatch_block(self):
        packet = self.build(trigger="on_failure")
        self.assertEqual(packet["items"],[])
        self.assertEqual(packet["omissions"][0]["reason"],"trigger")
        with self.assertRaisesRegex(ProtocolError,"recipe mismatch"):
            self.read(self.build(),consumer_mode="optimizer_input",trigger="offline")

    def test_expired_packet_rejected_even_if_authorized(self):
        with self.assertRaisesRegex(ProtocolError,"expired"):
            self.read(self.build(),now=self.now+timedelta(seconds=60))

    def test_current_source_revoke_blocks_cached_packet_even_without_epoch_change(self):
        packet = self.build()
        source = self.lesson["source_refs"][0]
        with self.assertRaisesRegex(ProtocolError,"authorization"):
            self.read(packet,authorize=lambda target,policy,refs:source not in refs)

    def test_epoch_change_rejects_cache(self):
        packet = self.build()
        self.epoch = "permissions-2"
        with self.assertRaisesRegex(ProtocolError,"epoch changed"):
            self.read(packet)

    def test_context_fingerprint_covers_environment_capabilities_profile_and_attributes(self):
        packet = self.build()
        for field,value in [("environment",{"model":"new"}),("capabilities",[]),
                            ("capabilities_complete",False),("profile","urn:example:profile:new"),
                            ("attributes",{"task.family":"other"})]:
            context = fixture("context.json")
            context[field] = value
            with self.assertRaisesRegex(ProtocolError,"context changed"):
                self.read(packet,json.dumps(context).encode())

    def test_target_isolation_and_run_scope(self):
        packet = self.build()
        context = fixture("context.json")
        context["target"]["app_id"] = "urn:example:app:b"
        with self.assertRaisesRegex(ProtocolError,"target mismatch"):
            self.read(packet,json.dumps(context).encode())
        with self.assertRaisesRegex(ProtocolError,"recipe mismatch"):
            self.read(packet,run_id="urn:example:run:other")

    def test_binding_generation_invalidates_packet(self):
        packet = self.build()
        self.binding["generation"] += 1
        with self.assertRaisesRegex(ProtocolError,"generation changed"):
            self.read(packet)

    def test_rendered_payload_substitution_cannot_strip_conditions(self):
        packet = self.build()
        packet["items"][0]["rendered"] = self.lesson["recommendation"]
        with self.assertRaisesRegex(ProtocolError,"trusted issuer snapshot"):
            self.read(packet)
        self.packets[packet["packet_id"]] = copy.deepcopy(packet)  # Even a flawed issuer cannot change registry guidance.
        with self.assertRaisesRegex(ProtocolError,"content or token count altered"):
            self.read(packet)

    def test_explicit_conflict_group_withheld_before_budget_selection(self):
        other,_ = self.add_lesson("other")
        third,_ = self.add_lesson("third")
        self.lesson["relations"] = [{"type":"conflicts_with","revision_id":other["revision_id"]}]
        other["relations"] = [{"type":"conflicts_with","revision_id":third["revision_id"]}]
        packet = self.build(token_budget=1)
        self.assertEqual(packet["items"],[])
        self.assertEqual({x["revision_id"] for x in packet["omissions"]},set(self.revisions))
        self.assertTrue(all(x["reason"]=="explicit_conflict" for x in packet["omissions"]))

    def test_consumer_cannot_combine_conflicting_individual_packets(self):
        other,_ = self.add_lesson("other")
        self.lesson["relations"] = [{"type":"conflicts_with","revision_id":other["revision_id"]}]
        refs = self.candidates[:]
        self.candidates = refs[:1]
        packet = self.build()
        self.candidates = refs[1:]
        packet["items"] += self.build()["items"]
        packet["tokens_used"] = mock_whitespace_counter("\n\n".join(x["rendered"] for x in packet["items"]))
        self.packets[packet["packet_id"]] = copy.deepcopy(packet)  # Simulate flawed issuer; current conflict check still rejects.
        with self.assertRaisesRegex(ProtocolError,"explicit conflict"):
            self.read(packet)

    def test_client_cannot_extend_issued_ttl_or_replace_packet_identity(self):
        packet = self.build()
        for field,value in [("expires_at",(self.now+timedelta(days=365)).isoformat()),
                            ("created_at",(self.now-timedelta(hours=1)).isoformat()),
                            ("packet_id","urn:example:packet:forged")]:
            altered = {**packet,field:value}
            with self.assertRaisesRegex(ProtocolError,"trusted issuer snapshot"):
                self.read(altered,now=self.now+timedelta(hours=1))

    def test_missing_trusted_packet_issuer_rejected(self):
        with self.assertRaisesRegex(ProtocolError,"issuer lookup unavailable"):
            self.read(self.build(),trusted_packet=None)

    def test_empty_packet_valid_and_no_fake_exposure(self):
        self.candidates = []
        packet = validate_packet(self.build())
        self.assertEqual(self.read(packet),{"text":"","exposure_event":None})

    def test_exposure_is_distinct_from_separately_observed_application(self):
        packet = self.build()
        result = self.read(packet)
        self.assertEqual(result["exposure_event"]["stage"],"exposed")
        args = {"stage":"applied","event_id":"urn:example:event:applied","source":"urn:example:runtime:a",
                "occurred_at":self.now.isoformat(),"observation_basis":"Synthetic observer saw a contract query."}
        with self.assertRaisesRegex(ProtocolError,"separately observed"):
            consumption_event(packet,**args)
        applied = consumption_event(packet,observed_revision_ids=[self.lesson["revision_id"]],**args)
        self.assertEqual(applied["stage"],"applied")
        self.assertNotIn("outcome",applied)

    def test_current_dependency_and_budget_still_checked_at_consume(self):
        packet = self.build()
        with self.assertRaisesRegex(ProtocolError,"authorization or eligibility"):
            self.read(packet,dependency_version=lambda key:"2")
        with self.assertRaisesRegex(ProtocolError,"current token budget"):
            self.read(packet,current_token_budget=0)

    def test_evidence_only_revocation_blocks_already_issued_packet(self):
        packet = self.build()
        denied = self.lesson["evidence_refs"][0]
        observed = []
        def authorize(target, policy, refs):
            observed.extend(refs)
            return denied not in refs
        with self.assertRaisesRegex(ProtocolError,"authorization or eligibility"):
            self.read(packet,authorize=authorize)
        self.assertIn(denied, observed)
        fresh = self.build(authorize=authorize)
        self.assertEqual(fresh["items"], [])
        self.assertEqual(fresh["omissions"], [])

    def test_context_number_overflow_is_not_a_finite_attestation(self):
        self.payload = self.payload.rstrip()[:-1]+b',"runtime_metric":1e1000}'
        with self.assertRaisesRegex(ProtocolError,"finite JSON"):
            self.build()


if __name__ == "__main__":
    unittest.main()
