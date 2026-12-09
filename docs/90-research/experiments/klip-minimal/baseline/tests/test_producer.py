"""Synthetic producer conformance; NOT Agent Lake/Harness2/WikiSkill SDK integration."""
import copy
from dataclasses import replace
import json
from pathlib import Path
import sys
import unittest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"reference"))
from producer import ProducerInbox, RunManifest, validate_submission, PROVENANCE, make_provenance_handler
from klip import ProtocolError, RevisionStore, BindingStore, TrustedDecisionContext


def fixture(profile="trace_reflection"):
    return json.loads((ROOT/"examples/producers"/(profile+".json")).read_text())


def trusted_fixture_manifest(profile):
    """Fixed test authority from pristine fixtures; NEVER derive this from live input."""
    value = fixture(profile)
    record = value["outputs"][0]["record"]
    prefix = "urn:example:"+profile+":"
    artifacts = {}
    for output in value["outputs"]:
        if output["kind"] == "artifact":
            ref = output["artifact_ref"]
            artifacts[(ref["id"],ref["version"])] = {"artifact_ref":ref,"artifact_kind":output["artifact_kind"],
                "source_refs":record["source_refs"],"evidence_refs":output["evidence_refs"]}
    return RunManifest(publisher_id=prefix+"publisher",producer_id=prefix+"producer",
        target={"workspace_id":"urn:example:workspace:shared","project_id":"urn:example:project:a","app_id":"urn:example:app:a"},
        run_id=value["producer_run"]["run_id"],attempt_id=value["producer_run"]["attempt_id"],
        method=value["producer_run"]["method"],input_manifest_ref=value["producer_run"]["input_manifest_ref"],
        origin=record["origin"],source_closure=frozenset(record["source_refs"]),
        evidence_closure=frozenset(record["evidence_refs"]),evidence_versions={key:"1" for key in record["evidence_refs"]},
        policy_ref=record["policy_ref"],namespaces={key:prefix+key+":" for key in ("submission","output","lesson","revision")},
        allowed_adapters=frozenset({(value["adapter"]["id"],value["adapter"]["version"])}),
        artifact_snapshots=artifacts,report_snapshots={(r["report_ref"]["id"],r["report_ref"]["version"]):r for r in value["reported_results"]},can_submit=True)


class ProducerTests(unittest.TestCase):
    def setUp(self):
        self.value = fixture()
        self.manifest = trusted_fixture_manifest("trace_reflection")
        self.inbox = ProducerInbox()

    def ingest(self,value=None,manifest=None,authorize=lambda *args:True,payload=None):
        raw = payload if payload is not None else json.dumps(self.value if value is None else value,ensure_ascii=False).encode()
        return self.inbox.ingest(raw,trusted_manifest=self.manifest if manifest is None else manifest,authorize=authorize)

    def snapshot(self):
        return copy.deepcopy(self.inbox.__dict__)

    def next_batch(self,sequence=1):
        value = copy.deepcopy(self.value)
        value["submission_id"] += ":"+str(sequence)
        value["batch_sequence"] = sequence
        output = value["outputs"][0]
        for key in ("lesson_id","revision_id"):
            output["record"][key] += ":"+str(sequence)
        output["output_id"] += ":"+str(sequence)
        return value

    def test_three_synthetic_profiles_preserve_method_and_candidate_semantics(self):
        for profile in ("trace_reflection","harness_comparison","wiki_skill_evolution"):
            value,manifest = fixture(profile),trusted_fixture_manifest(profile)
            validate_submission(value)
            result = self.ingest(value,manifest)
            self.assertEqual(result["lesson_count"],1)
            self.assertEqual(result["outputs"][0]["admission"],"candidate_only")
            record = self.inbox.revisions[value["outputs"][0]["record"]["revision_id"]]
            self.assertEqual(record["origin"]["method"]["name"],profile)
        self.assertFalse(hasattr(self.inbox,"bindings"))
        self.assertFalse(hasattr(self.inbox,"assessments"))

    def test_multi_lesson_and_artifact_outputs_are_distinct(self):
        value = fixture("harness_comparison")
        extra = copy.deepcopy(value["outputs"][0])
        extra["output_id"] += ":2"
        extra["record"]["lesson_id"] += ":2"
        extra["record"]["revision_id"] += ":2"
        value["outputs"].append(extra)
        receipt = self.ingest(value,trusted_fixture_manifest("harness_comparison"))
        self.assertEqual((receipt["lesson_count"],receipt["artifact_count"]),(2,1))
        self.assertEqual(len(self.inbox.revisions),2)
        self.assertEqual(receipt["outputs"][1]["admission"],"reference_only")

    def test_final_zero_output_is_valid_without_dummy_lesson(self):
        self.value["outputs"] = []
        receipt = self.ingest()
        self.assertEqual((receipt["outcome"],receipt["lesson_count"]),("no_lessons",0))
        self.assertEqual(self.inbox.revisions,{})
        self.assertTrue(next(iter(self.inbox.runs.values()))["closed"])

    def test_artifact_only_does_not_become_lesson(self):
        value = fixture("harness_comparison")
        value["outputs"] = value["outputs"][1:]
        receipt = self.ingest(value,trusted_fixture_manifest("harness_comparison"))
        self.assertEqual((receipt["lesson_count"],receipt["artifact_count"]),(0,1))
        self.assertEqual(self.inbox.revisions,{})

    def test_exact_replay_and_authorized_relay_preserve_original_receipt(self):
        first = self.ingest()
        state = self.snapshot()
        relay = replace(self.manifest,publisher_id="urn:example:authorized-relay")
        replay = self.ingest(manifest=relay)
        self.assertTrue(replay["replayed"])
        self.assertEqual(replay["receipt_id"],first["receipt_id"])
        self.assertEqual(replay["publisher_id"],first["publisher_id"])
        self.assertEqual(self.snapshot(),state)

    def test_altered_retry_cannot_replace_accepted_content_or_receipt(self):
        self.ingest()
        state = self.snapshot()
        self.value["outputs"][0]["record"]["recommendation"] = "Changed payload"
        with self.assertRaisesRegex(ProtocolError,"identity/body conflict"):
            self.ingest()
        self.assertEqual(self.snapshot(),state)

    def test_exact_bytes_identity_includes_json_whitespace(self):
        raw = json.dumps(self.value).encode()
        self.ingest(payload=raw)
        with self.assertRaisesRegex(ProtocolError,"identity/body conflict"):
            self.ingest(payload=raw+b" ")

    def test_new_submission_id_cannot_reuse_output_identity(self):
        self.value["final"] = False
        self.ingest()
        state = self.snapshot()
        retry = copy.deepcopy(self.value)
        retry["submission_id"] += ":other"
        retry["batch_sequence"] = 1
        with self.assertRaisesRegex(ProtocolError,"Output identity already used"):
            self.ingest(retry)
        self.assertEqual(self.snapshot(),state)

    def test_server_source_closure_cannot_be_removed(self):
        private = "urn:example:private-source"
        manifest = replace(self.manifest,source_closure=self.manifest.source_closure|{private})
        with self.assertRaisesRegex(ProtocolError,"source closure missing"):
            self.ingest(manifest=manifest)
        self.assertEqual(self.inbox.revisions,{})

    def test_tenant_scope_and_promotion_fields_are_not_client_inputs(self):
        for key,value in [("workspace_id","urn:example:workspace:other"),("active",True),("binding",{})]:
            with self.assertRaises(ProtocolError):
                self.ingest({**self.value,key:value})
        self.value["outputs"][0]["record"]["policy_ref"] = "urn:example:policy:public"
        with self.assertRaisesRegex(ProtocolError,"policy mismatch"):
            self.ingest()
        self.assertEqual(self.inbox.receipts,{})

    def test_extractor_and_transport_identity_are_distinct(self):
        self.value["outputs"][0]["record"]["origin"]["producer_id"] = self.value["adapter"]["id"]
        with self.assertRaisesRegex(ProtocolError,"origin mismatch"):
            self.ingest()
        self.assertEqual(self.inbox.revisions,{})

    def test_authoritative_report_for_different_candidate_rejected(self):
        value = fixture("harness_comparison")
        manifest = trusted_fixture_manifest("harness_comparison")
        report = value["reported_results"][0]
        report["subject"]["artifact_ref"]["version"] = "another-candidate"
        manifest = replace(manifest,report_snapshots={(report["report_ref"]["id"],report["report_ref"]["version"]):copy.deepcopy(report)})
        with self.assertRaisesRegex(ProtocolError,"Report (artifact subject mismatch|provenance differs)"):
            self.ingest(value,manifest)
        self.assertEqual(self.inbox.revisions,{})

    def test_rejected_skill_still_yields_failure_lesson_candidate(self):
        value = fixture("wiki_skill_evolution")
        receipt = self.ingest(value,trusted_fixture_manifest("wiki_skill_evolution"))
        self.assertEqual(receipt["outputs"][1]["reported_disposition"],"rejected")
        self.assertEqual(receipt["outputs"][0]["admission"],"candidate_only")
        self.assertEqual(value["reported_results"][0]["status"],"fail")

    def test_upstream_adopted_or_pass_report_cannot_activate(self):
        value = fixture("harness_comparison")
        receipt = self.ingest(value,trusted_fixture_manifest("harness_comparison"))
        self.assertEqual(value["reported_results"][0]["status"],"pass")
        self.assertEqual(receipt["outputs"][0]["admission"],"candidate_only")
        self.assertNotIn("approved",json.dumps(receipt))
        self.assertNotIn("Assessment",json.dumps(self.inbox.revisions))

    def test_versioned_evidence_manifest_and_artifact_changes_block(self):
        changed = copy.deepcopy(self.value)
        changed["outputs"][0]["evidence_refs"][0]["version"] = "2"
        with self.assertRaisesRegex(ProtocolError,"evidence version"):
            self.ingest(changed)
        changed = copy.deepcopy(self.value)
        changed["producer_run"]["input_manifest_ref"]["version"] = "2"
        with self.assertRaisesRegex(ProtocolError,"input snapshot mismatch"):
            self.ingest(changed)
        changed = fixture("harness_comparison")
        changed["outputs"][0]["artifact_refs"][0]["version"] = "2"
        with self.assertRaisesRegex(ProtocolError,"artifact version"):
            self.ingest(changed,trusted_fixture_manifest("harness_comparison"))

    def test_current_source_revocation_blocks_admission_and_replay(self):
        with self.assertRaisesRegex(ProtocolError,"authorization denied"):
            self.ingest(authorize=lambda *args:False)
        self.assertEqual(self.inbox.revisions,{})
        self.ingest()
        state = self.snapshot()
        with self.assertRaisesRegex(ProtocolError,"authorization denied"):
            self.ingest(authorize=lambda *args:False)
        self.assertEqual(self.snapshot(),state)

    def test_transitive_artifact_evidence_cannot_be_dropped_or_skip_authorization(self):
        value = fixture("harness_comparison")
        manifest = trusted_fixture_manifest("harness_comparison")
        extra = "urn:example:harness_comparison:evidence:private"
        versions = {**manifest.evidence_versions,extra:"7"}
        artifacts = copy.deepcopy(manifest.artifact_snapshots)
        next(iter(artifacts.values()))["evidence_refs"].append({"id":extra,"version":"7"})
        manifest = replace(manifest,evidence_versions=versions,artifact_snapshots=artifacts)
        with self.assertRaisesRegex(ProtocolError,"evidence closure missing"):
            self.ingest(value,manifest)
        value["outputs"][0]["record"]["evidence_refs"].append(extra)
        value["outputs"][0]["evidence_refs"].append({"id":extra,"version":"7"})
        with self.assertRaisesRegex(ProtocolError,"Artifact evidence closure missing"):
            self.ingest(value,manifest)
        value["outputs"][1]["evidence_refs"].append({"id":extra,"version":"7"})
        observed = []
        def deny_private(target,policy,refs):
            observed.extend(refs)
            return extra not in refs
        with self.assertRaisesRegex(ProtocolError,"authorization denied"):
            self.ingest(value,manifest,authorize=deny_private)
        self.assertIn(extra,observed)
        self.assertEqual(self.inbox.revisions,{})

    def test_replay_keeps_original_target_policy_and_respects_producer_revocation(self):
        receipt = self.ingest()
        other_target = {**self.manifest.target,"app_id":"urn:example:app:b","project_id":"urn:example:project:b"}
        moved = replace(self.manifest,target=other_target,policy_ref="urn:example:new-policy",attempt_id="urn:example:attempt:new")
        observed = []
        def authorize_original(target,policy,refs):
            observed.append((target,policy))
            return target == self.manifest.target and policy == self.manifest.policy_ref
        replay = self.ingest(manifest=moved,authorize=authorize_original)
        self.assertEqual(observed,[(self.manifest.target,self.manifest.policy_ref)])
        self.assertEqual(replay["target"],receipt["target"])
        self.assertEqual(replay["policy_ref"],receipt["policy_ref"])
        with self.assertRaisesRegex(ProtocolError,"authority revoked"):
            self.ingest(manifest=replace(self.manifest,can_submit=False))

    def test_invalid_second_output_leaves_no_partial_records_or_sequence(self):
        bad = copy.deepcopy(self.value["outputs"][0])
        bad["output_id"] += ":2"
        bad["record"]["lesson_id"] += ":2"
        bad["record"]["revision_id"] += ":2"
        bad["record"]["source_refs"] = []
        self.value["outputs"].append(bad)
        state = self.snapshot()
        with self.assertRaisesRegex(ProtocolError,"source closure missing"):
            self.ingest()
        self.assertEqual(self.snapshot(),state)

    def test_stale_attempt_and_closed_run_new_delivery_rejected_but_replay_allowed(self):
        self.ingest()
        current = replace(self.manifest,attempt_id="urn:example:attempt:new")
        self.assertTrue(self.ingest(manifest=current)["replayed"])
        with self.assertRaisesRegex(ProtocolError,"Stale"):
            self.ingest(self.next_batch(),current)
        with self.assertRaisesRegex(ProtocolError,"closed"):
            self.ingest(self.next_batch())

    def test_gap_old_sequence_and_final_ordering(self):
        self.value["final"] = False
        self.ingest()
        state = self.snapshot()
        with self.assertRaisesRegex(ProtocolError,"expected 1"):
            self.ingest(self.next_batch(2))
        self.assertEqual(self.snapshot(),state)
        self.ingest(self.next_batch(1))
        old = self.next_batch(0)
        with self.assertRaisesRegex(ProtocolError,"expected 2"):
            self.ingest(old)
        final = self.next_batch(2)
        final["final"] = True
        self.ingest(final)
        self.assertTrue(next(iter(self.inbox.runs.values()))["closed"])

    def test_revision_cas_full_snapshot_and_old_revision_preserved(self):
        self.value["final"] = False
        self.ingest()
        original = copy.deepcopy(self.value["outputs"][0]["record"])
        update = self.next_batch()
        output = update["outputs"][0]
        output.update(intent="revise",base_revision_id=original["revision_id"])
        output["record"].update(lesson_id=original["lesson_id"],previous_revision=original["revision_id"])
        self.ingest(update)
        self.assertEqual(self.inbox.revisions[original["revision_id"]],original)
        stale = copy.deepcopy(update)
        stale["submission_id"] += ":stale"
        stale["batch_sequence"] = 2
        stale["outputs"][0]["output_id"] += ":stale"
        stale["outputs"][0]["record"]["revision_id"] += ":stale"
        state = self.snapshot()
        with self.assertRaisesRegex(ProtocolError,"base/CAS mismatch"):
            self.ingest(stale)
        self.assertEqual(self.snapshot(),state)

    def test_unregistered_adapter_missing_authority_and_delta_rejected(self):
        changed = copy.deepcopy(self.value)
        changed["adapter"]["version"] = "unregistered"
        with self.assertRaisesRegex(ProtocolError,"adapter version"):
            self.ingest(changed)
        with self.assertRaisesRegex(ProtocolError,"manifest required"):
            self.inbox.ingest(json.dumps(self.value).encode(),trusted_manifest=None,authorize=lambda *args:True)
        changed = copy.deepcopy(self.value)
        changed["outputs"][0]["intent"] = "TAG"
        with self.assertRaises(ProtocolError):
            self.ingest(changed)

    def test_evidence_snapshot_uri_version_is_immutable_across_runs(self):
        self.ingest()
        evidence = self.value["outputs"][0]["record"]["evidence_refs"][0]
        self.assertEqual(self.inbox.evidence_pins,{evidence:"1"})
        value = self.next_batch()
        value["batch_sequence"] = 0
        value["producer_run"]["run_id"] += ":next"
        value["producer_run"]["attempt_id"] += ":next"
        output = value["outputs"][0]
        output["record"]["origin"]["run_id"] = value["producer_run"]["run_id"]
        manifest = replace(self.manifest,run_id=value["producer_run"]["run_id"],
            attempt_id=value["producer_run"]["attempt_id"],origin=output["record"]["origin"],evidence_versions={evidence:"2"})
        output["evidence_refs"][0]["version"] = "2"
        state = self.snapshot()
        with self.assertRaisesRegex(ProtocolError,"Immutable evidence snapshot version conflict"):
            self.ingest(value,manifest)
        self.assertEqual(self.snapshot(),state)
        self.assertTrue(self.ingest()["replayed"])
        # A genuine upstream update must use a NEW immutable snapshot URI.
        updated = evidence+":snapshot:2"
        output["record"]["evidence_refs"] = [updated]
        output["evidence_refs"] = [{"id":updated,"version":"2"}]
        manifest = replace(manifest,evidence_closure=frozenset({updated}),evidence_versions={updated:"2"})
        self.ingest(value,manifest)
        self.assertEqual(self.inbox.evidence_pins,{evidence:"1",updated:"2"})

    def test_wrapper_only_artifact_or_report_provenance_is_rejected(self):
        value = fixture("harness_comparison")
        record = value["outputs"][0]["record"]
        record["required_extensions"] = []
        record["extensions"] = {}
        with self.assertRaisesRegex(ProtocolError,"provenance missing from core"):
            self.ingest(value,trusted_fixture_manifest("harness_comparison"))
        self.assertEqual(self.inbox.evidence_pins,{})
        # An actual required artifact can use an artifact dependency instead.
        value["reported_results"] = []
        value["outputs"][1]["reported_disposition"] = "unknown"
        ref = value["outputs"][0]["artifact_refs"][0]
        record["dependencies"].append({**ref,"purpose":"artifact"})
        self.assertEqual(self.ingest(value,trusted_fixture_manifest("harness_comparison"))["lesson_count"],1)

    def test_provenance_must_be_required_and_cannot_add_unsubmitted_refs(self):
        for mutation in ("optional","extra_artifact","missing_report"):
            value = fixture("harness_comparison")
            record = value["outputs"][0]["record"]
            if mutation == "optional":
                record["required_extensions"] = []
            elif mutation == "extra_artifact":
                record["extensions"][PROVENANCE]["artifact_refs"].append({"id":"urn:example:private:artifact","version":"1"})
            else:
                record["extensions"][PROVENANCE]["reports"] = []
            with self.assertRaises(ProtocolError):
                self.ingest(value,trusted_fixture_manifest("harness_comparison"))
        self.assertEqual(self.inbox.revisions,{})

    def test_artifact_and_report_provenance_survive_core_and_optimizer_render(self):
        from datetime import datetime,timezone
        from composer import compose,mock_whitespace_counter
        for profile in ("harness_comparison","wiki_skill_evolution"):
            value,manifest = fixture(profile),trusted_fixture_manifest(profile)
            self.ingest(value,manifest)
            lesson = self.inbox.revisions[value["outputs"][0]["record"]["revision_id"]]
            revisions = RevisionStore();revisions.ingest(lesson)
            assessment = json.loads((ROOT/"examples/assessment_a.json").read_text())
            assessment.update(revision_id=lesson["revision_id"],target=manifest.target,evidence_refs=lesson["evidence_refs"])
            binding = json.loads((ROOT/"examples/binding_a_candidate.json").read_text())
            binding.update(revision_id=lesson["revision_id"],target=manifest.target,policy_ref=manifest.policy_ref)
            bindings = BindingStore();bindings.create(binding)
            active = {**binding,"generation":1,"decision":"approved","serving_state":"active","assessment_refs":[assessment["assessment_id"]]}
            decision = TrustedDecisionContext("urn:example:independent-reviewer",True,True,frozenset({(manifest.target["workspace_id"],manifest.target["app_id"])}))
            bindings.update(active,0,trusted_decision=decision,trusted_assessment=lambda key:assessment)
            args = {"packet_id":"urn:example:packet:roundtrip","run_id":"urn:example:run:roundtrip","consumer_mode":"optimizer_input","trigger":"offline",
                "recipe_version":"roundtrip-1","now":datetime(2026,12,9,12,tzinfo=timezone.utc),"ttl_seconds":60,
                "token_budget":5000,"token_counter":mock_whitespace_counter,"tokenizer_version":"mock-whitespace-roundtrip",
                "trusted_revision":revisions.records.get,"trusted_binding":bindings.get,"authorize":lambda *x:True,
                "dependency_version":lambda key:"1","current_permission_epoch":lambda target:"roundtrip-epoch"}
            candidates = [{"revision_id":lesson["revision_id"],"binding_id":active["binding_id"]}]
            context = (ROOT/"examples/context.json").read_bytes()
            self.assertEqual(compose(candidates,context,**args)["items"],[])  # Unknown required extension blocks.
            handler = make_provenance_handler(fetch_artifact=lambda ident,version:manifest.artifact_snapshots.get((ident,version)),
                fetch_report=lambda ident,version:manifest.report_snapshots.get((ident,version)),authorize_metadata=lambda *x:True)
            packet = compose(candidates,context,extension_handlers={PROVENANCE:handler},**args)
            self.assertEqual(len(packet["items"]),1)
            rendered = json.loads(packet["items"][0]["rendered"])
            self.assertEqual(rendered["extensions"][PROVENANCE],lesson["extensions"][PROVENANCE])
            denied = make_provenance_handler(fetch_artifact=lambda ident,version:manifest.artifact_snapshots.get((ident,version)),
                fetch_report=lambda ident,version:manifest.report_snapshots.get((ident,version)),authorize_metadata=lambda *x:False)
            self.assertEqual(compose(candidates,context,extension_handlers={PROVENANCE:denied},**args)["items"],[])

    def test_provenance_handler_checks_historical_version_and_exact_report_subject(self):
        value = fixture("harness_comparison")
        manifest = trusted_fixture_manifest("harness_comparison")
        payload = value["outputs"][0]["record"]["extensions"][PROVENANCE]
        context = {"target":manifest.target}
        calls = []
        def artifact(ident,version):
            calls.append((ident,version))
            return manifest.artifact_snapshots.get((ident,version))
        handler = make_provenance_handler(fetch_artifact=artifact,
            fetch_report=lambda ident,version:manifest.report_snapshots.get((ident,version)),authorize_metadata=lambda *x:True)
        self.assertIs(handler(payload,context),True)
        self.assertEqual(calls,[tuple(payload["artifact_refs"][0].values())])
        wrong = copy.deepcopy(next(iter(manifest.report_snapshots.values())))
        wrong["subject"]["artifact_ref"]["version"] = "newer-is-not-the-observed-version"
        handler = make_provenance_handler(fetch_artifact=artifact,fetch_report=lambda *x:wrong,authorize_metadata=lambda *x:True)
        self.assertIs(handler(payload,context),False)

    def test_producer_rejects_nonfinite_json_overflow(self):
        changed = copy.deepcopy(self.value)
        changed["outputs"][0]["record"]["extensions"]["urn:example:metric"] = {"measurement":1.0}
        payload = json.dumps(changed).replace('"measurement": 1.0','"measurement": 1e1000').encode()
        with self.assertRaisesRegex(ProtocolError,"finite JSON"):
            self.ingest(payload=payload)


if __name__ == "__main__":
    unittest.main()
