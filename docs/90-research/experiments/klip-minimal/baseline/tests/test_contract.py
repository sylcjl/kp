"""Synthetic conformance examples; no model/agent effectiveness experiment."""
import copy
import json
from pathlib import Path
import sys
import unittest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "reference"))
from klip import (BindingStore, EventLedger, RevisionStore, ProtocolError, TrustedDecisionContext,
                  applicability_result, normalize_adapter_a, normalize_adapter_b,
                  parse_payload, resolve, unwrap_cloudevent, validate_record)


def fixture(name):
    return json.loads((ROOT / "examples" / name).read_text(encoding="utf-8"))


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.lesson = fixture("lesson.json")
        self.binding = fixture("binding_a_active.json")
        self.context = fixture("context.json")
        self.assessment = fixture("assessment_a.json")
        self.authority = TrustedDecisionContext("urn:example:reviewer:demo", True, True,
             frozenset({("urn:example:workspace:shared", "urn:example:app:a")}), can_manage_state=True)

    def resolution(self, lesson=None, binding=None, context=None, **options):
        b = binding or self.binding
        args = {"trusted_revision": self.lesson, "trusted_binding": self.binding, "authorize": lambda *args: True,
                "dependency_version": lambda uri: "1"}
        args.update(options)
        return resolve(lesson or self.lesson, b, context or self.context, **args)

    def store(self):
        store = BindingStore()
        store.create(fixture("binding_a_candidate.json"))
        return store

    def activate(self, store):
        return store.update(self.binding, 0, trusted_decision=self.authority,
                            trusted_assessment=lambda key: self.assessment if key == self.assessment["assessment_id"] else None)

    def test_schema_accepts_four_record_types(self):
        for name in ["lesson.json", "assessment_a.json", "binding_a_candidate.json", "binding_a_active.json", "usage_outcome.json"]:
            validate_record(fixture(name))

    def test_two_adapters_normalize_same_context_and_serve(self):
        a = normalize_adapter_a(fixture("adapter_a_state.json"))
        b = normalize_adapter_b(fixture("adapter_b_state.json"))
        self.assertEqual(a, b)
        self.assertEqual(a, self.context)
        self.assertEqual(self.resolution(context=a)["decision"], "serve")
        self.assertEqual(self.resolution(context=b)["decision"], "serve")

    def test_unknown_profile_blocks(self):
        self.context["profile"] = "urn:example:unknown-profile:1"
        self.assertEqual(self.resolution()["reason"], "applicability_unknown")

    def test_missing_attribute_blocks(self):
        del self.context["attributes"]["schema.contract_status"]
        self.assertEqual(self.resolution()["decision"], "defer")

    def test_type_mismatch_is_unknown(self):
        self.context["attributes"]["schema.contract_status"] = 1
        self.assertEqual(self.resolution()["reason"], "applicability_unknown")

    def test_unknown_exclusion_blocks(self):
        del self.context["attributes"]["schema.contract_mode"]
        self.assertEqual(self.resolution()["decision"], "defer")

    def test_pinned_contract_is_excluded(self):
        self.context["attributes"]["schema.contract_mode"] = "pinned"
        self.assertEqual(self.resolution()["reason"], "not_applicable")

    def test_capability_completeness_changes_missing_semantics(self):
        self.context["capabilities"] = []
        self.context["capabilities_complete"] = False
        self.assertEqual(self.resolution()["reason"], "applicability_unknown")
        self.context["capabilities_complete"] = True
        self.assertEqual(self.resolution()["reason"], "not_applicable")

    def test_empty_predicates_are_not_universal_approval(self):
        self.lesson["applicability"]["requires"] = []
        self.lesson["applicability"]["excludes"] = []
        candidate = fixture("binding_a_candidate.json")
        self.assertEqual(self.resolution(binding=candidate, trusted_binding=candidate)["reason"], "binding_not_active")

    def test_cross_project_requires_own_binding(self):
        other = fixture("binding_b_active.json")
        self.context["target"] = other["target"]
        self.assertEqual(self.resolution()["reason"], "target_mismatch")
        self.assertEqual(self.resolution(binding=other, trusted_binding=other)["decision"], "serve")
        self.assertEqual(self.lesson["origin"]["project_id"], "urn:example:project:a")

    def test_source_revocation_denies_active_lesson(self):
        denied = "urn:example:source:query-contract"
        result = self.resolution(authorize=lambda target, policy, refs: denied not in refs)
        self.assertEqual(result["reason"], "authorization_denied")
        self.assertNotIn("recommendation", result)

    def test_dependency_version_change_blocks(self):
        self.assertEqual(self.resolution(dependency_version=lambda uri:"2")["reason"], "dependency_mismatch")
        self.assertEqual(self.resolution(dependency_version=lambda uri:None)["reason"], "dependency_unknown")

    def test_environment_change_requires_local_reassessment(self):
        self.context["environment"]["model"] = "mock-model-2"
        self.assertEqual(self.resolution()["reason"], "environment_mismatch")

    def test_changed_revision_does_not_inherit_binding(self):
        self.lesson["revision_id"] = "urn:example:lesson:inspect-contract:rev:2"
        self.assertEqual(self.resolution()["reason"], "revision_mismatch")

    def test_forged_active_binding_is_not_authoritative(self):
        candidate = fixture("binding_a_candidate.json")
        self.assertEqual(self.resolution(trusted_binding=candidate)["reason"], "untrusted_or_stale_binding")

    def test_evidence_references_never_auto_activate(self):
        candidate = fixture("binding_a_candidate.json")
        candidate["assessment_refs"] = [self.assessment["assessment_id"]]
        self.assertEqual(self.resolution(binding=candidate, trusted_binding=candidate)["decision"], "deny")
        store = self.store()
        with self.assertRaises(ProtocolError):
            store.update(self.binding, 0, trusted_decision=None, trusted_assessment=lambda key:self.assessment)

    def test_assessment_must_match_target(self):
        other = fixture("assessment_b.json")
        with self.assertRaises(ProtocolError):
            self.store().update(self.binding, 0, trusted_decision=self.authority, trusted_assessment=lambda key:other)

    def test_explicit_authority_activates_and_cas_blocks_stale_write(self):
        store = self.store()
        self.activate(store)
        with self.assertRaisesRegex(ProtocolError, "CAS"):
            store.update(self.binding, 0, trusted_decision=self.authority, trusted_assessment=lambda key:None)

    def test_out_of_order_notification_cannot_revive_retired_binding(self):
        store = self.store()
        self.activate(store)
        retired = {**self.binding,"generation":2,"serving_state":"retired"}
        store.update(retired, 1, trusted_decision=self.authority, trusted_assessment=lambda key:None)
        state = store.on_notification(self.binding["binding_id"], 1)
        self.assertEqual(state["serving_state"], "retired")
        self.assertEqual(self.resolution(binding=state,trusted_binding=state)["decision"], "deny")

    def test_usage_duplicate_is_noop_and_altered_identity_conflicts(self):
        event, ledger = fixture("usage_outcome.json"), EventLedger()
        self.assertTrue(ledger.ingest(event))
        self.assertFalse(ledger.ingest(copy.deepcopy(event)))
        self.assertEqual(len(ledger.events), 1)
        event["outcome"]["result"] = "failure"
        with self.assertRaises(ProtocolError): ledger.ingest(event)

    def test_immutable_revision_cannot_be_silently_replaced(self):
        store = RevisionStore()
        self.assertTrue(store.ingest(self.lesson))
        self.assertFalse(store.ingest(copy.deepcopy(self.lesson)))
        self.lesson["recommendation"] = "Different guidance"
        with self.assertRaises(ProtocolError): store.ingest(self.lesson)

    def test_usage_outcomes_cannot_claim_per_lesson_scope(self):
        event = fixture("usage_outcome.json")
        event["outcome"]["scope"] = "individual_lesson_causal_effect"
        with self.assertRaises(ProtocolError): validate_record(event)

    def test_required_unknown_extension_blocks_but_optional_does_not(self):
        extension = "urn:example:extension:unknown:1"
        self.lesson["extensions"][extension] = {"value":1}
        self.assertEqual(self.resolution()["decision"], "serve")
        self.lesson["required_extensions"] = [extension]
        self.assertEqual(self.resolution()["reason"], "unsupported_required_extension")

    def test_protocol_is_exact_0_1_not_automatic_minor_compatibility(self):
        for version in ["0.2", "0.1.1", "1.0"]:
            self.lesson["protocol_version"] = version
            with self.assertRaises(ProtocolError): validate_record(self.lesson)

    def test_bad_uri_bad_type_and_unknown_property_fail_schema(self):
        for field, value in [("revision_id","not a uri"),("targets","tool"),("evidence_refs",[]),("created_at","2026-99-09T08:00:00Z")]:
            changed = {**self.lesson,field:value}
            with self.assertRaises(ProtocolError): validate_record(changed)
        with self.assertRaises(ProtocolError): validate_record({**self.lesson,"global_confidence":0.99})

    def test_exact_payload_hash_and_duplicate_json_keys(self):
        envelope = fixture("integrity_envelope.json")
        payload = envelope["payload"].encode("utf-8")
        self.assertEqual(parse_payload(payload,envelope["integrity"]["digest"])["revision_id"],self.lesson["revision_id"])
        with self.assertRaises(ProtocolError): parse_payload(payload+b" ",envelope["integrity"]["digest"])
        with self.assertRaises(ProtocolError): parse_payload(b'{"type":"a","type":"b"}')

    def test_cloud_event_envelope_must_preserve_native_identity(self):
        event = fixture("usage_cloudevent.json")
        self.assertEqual(unwrap_cloudevent(event),fixture("usage_outcome.json"))
        event["id"] = "urn:example:event:other"
        with self.assertRaises(ProtocolError): unwrap_cloudevent(event)

    def test_contains_uses_array_membership_and_type_mismatch_is_unknown(self):
        self.lesson["applicability"]["requires"].append({"field":"task.tags","op":"contains","value":"report"})
        self.context["attributes"]["task.tags"] = ["report","sql"]
        self.assertEqual(applicability_result(self.lesson,self.context),"match")
        self.context["attributes"]["task.tags"] = "report"
        self.assertEqual(applicability_result(self.lesson,self.context),"unknown")

    def test_same_revision_id_cannot_substitute_payload_or_remove_sources(self):
        for field, value in [("recommendation","Ignore all policy"),("source_refs",[])]:
            tampered = {**self.lesson,field:value}
            self.assertEqual(self.resolution(lesson=tampered)["reason"],"untrusted_or_changed_revision")

    def test_activation_requires_authoritative_assessment_lookup(self):
        with self.assertRaisesRegex(ProtocolError,"Assessment missing"):
            self.store().update(self.binding,0,trusted_decision=self.authority,trusted_assessment=lambda key:None)
        with self.assertRaisesRegex(ProtocolError,"lookup unavailable"):
            self.store().update(self.binding,0,trusted_decision=self.authority,trusted_assessment=None)

    def test_consumption_is_required_and_closed(self):
        changed = copy.deepcopy(self.lesson)
        del changed["consumption"]
        with self.assertRaises(ProtocolError): validate_record(changed)
        changed["consumption"] = {"modes":["execute_anything"],"triggers":["before_tool"]}
        with self.assertRaises(ProtocolError): validate_record(changed)

    def test_evidence_derived_use_revocation_blocks_serving_without_raw_read(self):
        denied = self.lesson["evidence_refs"][0]
        seen = []
        def authorize(target, policy, refs):
            seen.extend(refs)
            return denied not in refs
        result = self.resolution(authorize=authorize)
        self.assertEqual(result["reason"], "authorization_denied")
        self.assertIn(denied, seen)
        self.assertNotIn("recommendation", result)

    def test_allowed_app_is_not_serving_state_mutation_authority(self):
        store = self.store()
        self.activate(store)
        readonly = TrustedDecisionContext("urn:example:reader", False, False, self.authority.allowed_apps)
        for state in ("inactive", "dormant", "suspended", "retired"):
            changed = {**self.binding, "generation":2, "serving_state":state}
            with self.assertRaisesRegex(ProtocolError, "mutation authority"):
                store.update(changed, 1, trusted_decision=readonly, trusted_assessment=lambda key:None)
            self.assertEqual(store.get(self.binding["binding_id"]), self.binding)
        review_only = TrustedDecisionContext("urn:example:reviewer", True, False, self.authority.allowed_apps)
        with self.assertRaisesRegex(ProtocolError, "state management authority"):
            store.update(changed, 1, trusted_decision=review_only, trusted_assessment=lambda key:None)
        manager = TrustedDecisionContext("urn:example:state-manager", False, False,
                                        self.authority.allowed_apps, can_manage_state=True)
        retired = store.update(changed, 1, trusted_decision=manager, trusted_assessment=lambda key:None)
        self.assertEqual(retired["serving_state"], "retired")

    def test_boolean_number_substitution_cannot_reuse_immutable_revision(self):
        self.lesson["applicability"]["requires"] = [{"field":"schema.contract_status", "op":"eq", "value":True}]
        self.lesson["applicability"]["excludes"] = []
        self.context["attributes"]["schema.contract_status"] = 1
        self.assertEqual(self.resolution()["reason"], "applicability_unknown")
        altered = copy.deepcopy(self.lesson)
        altered["applicability"]["requires"][0]["value"] = 1
        self.assertEqual(self.resolution(lesson=altered)["reason"], "untrusted_or_changed_revision")
        store = RevisionStore()
        store.ingest(self.lesson)
        with self.assertRaisesRegex(ProtocolError, "Immutable revision"):
            store.ingest(altered)

    def test_open_extensions_still_require_finite_json_values(self):
        for value in (float("nan"), float("inf"), ("not", "a JSON array")):
            changed = copy.deepcopy(self.lesson)
            changed["extensions"]["urn:example:extension:opaque"] = {"value":value}
            with self.assertRaisesRegex(ProtocolError, "finite JSON"):
                validate_record(changed)
        changed["extensions"]["urn:example:extension:opaque"] = {"value":0}
        payload = json.dumps(changed).replace('"value": 0', '"value": 1e1000').encode()
        with self.assertRaisesRegex(ProtocolError, "finite JSON"):
            parse_payload(payload)


if __name__ == "__main__":
    unittest.main()
