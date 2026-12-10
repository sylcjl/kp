#!/usr/bin/env python3
"""Bounded native Harness2 demo importer. No LLM, network, or asset execution.

The configured lab runner is the only source authority in this experiment. File
digests establish immutable byte identity, not external provenance or truth. The
official scripted experience is preserved, never promoted to universal trust.
"""
from __future__ import annotations

import argparse
from copy import deepcopy
import csv
from dataclasses import asdict
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from hashlib import sha256
import io
import json
from pathlib import Path
import sys

TRIAL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TRIAL / "reference_runtime/reference"))
from klip import (BindingStore, ProtocolError, RevisionStore, TrustedDecisionContext,
                  validate_record)
from producer import (PROVENANCE, ProducerInbox, RunManifest,
                      make_provenance_handler, validate_submission)
from composer import compose, consume, mock_whitespace_counter

COMMIT = "6868817518876de8fd170c6a8354daca273b6191"
PROFILE = "urn:kp:context-profile:ledger-signed-sum:1"
CAPABILITY = "urn:kp:capability:edit-local-harness-script:1"
# Native OpencodeSurface scaffolding at the pinned commit is excluded by its
# read_tree(). All original bytes, including these stubs, remain in our catalog.
SURFACE_STUBS = {"skills/README.md", "sub_agents/README.md", "scripts/README.md", "plugin/README.md"}
DEMO_COMPONENTS = {"systemprompt.md", "guardrails.md", "LongTermMEMORY.md",
                   "tool_descriptions/tool_guidance.md", "scripts/summarize.py"}
ADAPTER = {"id": "urn:kp:lab:h2-native-demo-adapter", "version": "1"}
METHOD = {"name": "harness2_official_scripted_demo", "version": COMMIT}
VERIFIER = {"id": "urn:kp:lab:signed-arithmetic-verifier", "version": "1"}
TARGET = {"workspace_id": "urn:kp:lab:workspace", "project_id": "urn:kp:lab:h2-conversion",
          "app_id": "urn:kp:lab:optimizer-reader"}
POLICY = "urn:kp:lab:policy:optimizer-only"
ENVIRONMENT = {"producer": "official-scripted-demo", "upstream_commit": COMMIT,
               "tool_contract": "signed-ledger-python:1"}


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def dump(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(encoded(value))


def need(condition, message):
    if not condition:
        raise ProtocolError(message)


def register_snapshot(raw, out):
    """Local runner catalog, built independently from the submitted lesson body."""
    raw, out = raw.resolve(), out.resolve()
    need(raw != out and raw not in out.parents, "Output must be outside raw-run directory")
    files = {}
    for path in sorted(raw.rglob("*")):
        need(not path.is_symlink(), "Symlinks are not accepted in the lab run bundle")
        if not path.is_file():
            continue
        content = path.read_bytes()
        digest = sha256(content).hexdigest()
        obj = out / "objects" / digest
        obj.parent.mkdir(parents=True, exist_ok=True)
        if obj.exists():
            need(obj.read_bytes() == content, "Immutable object collision")
        else:
            obj.write_bytes(content)
        files[path.relative_to(raw).as_posix()] = {"sha256": digest, "bytes": len(content),
                                                  "object": "objects/" + digest}
    need(bool(files), "Empty native run")
    root_digest = sha256(encoded(files)).hexdigest()
    registration = {"bundle_sha256": root_digest, "source_repository": "google-research/harness2",
                    "upstream_commit": COMMIT, "authority": "local configured demo runner only",
                    "files": files, "lab_target": TARGET, "policy_ref": POLICY}
    dump(out / "source_manifest.json", registration)
    return registration


def verify_snapshot(raw, out, registration):
    need(sha256(encoded(registration["files"])).hexdigest() == registration["bundle_sha256"],
         "Source manifest digest changed")
    for relative, descriptor in registration["files"].items():
        for path in (raw / relative, out / descriptor["object"]):
            need(path.is_file() and not path.is_symlink(), "Missing source evidence: " + relative)
            data = path.read_bytes()
            need(len(data) == descriptor["bytes"] and sha256(data).hexdigest() == descriptor["sha256"],
                 "Changed source evidence: " + relative)


def snapshot_bytes(out, registration, relative):
    descriptor = registration["files"].get(relative)
    need(descriptor is not None, "Unregistered source path: " + relative)
    data = (out / descriptor["object"]).read_bytes()
    need(sha256(data).hexdigest() == descriptor["sha256"], "Changed immutable source object")
    return data


def snapshot_json(out, registration, relative):
    return json.loads(snapshot_bytes(out, registration, relative))


def native_edit(exp, labels):
    fields = {}
    for line in exp.get("edits", "").splitlines():
        key, separator, value = line.partition(":")
        need(bool(separator) and key not in fields, "Malformed or duplicate native edit field")
        fields[key] = value.strip()
    need(set(fields) == {"component", "candidates", "change", "observed", "verdict"}, "Unsupported native edit structure")
    candidates = [value.strip() for value in fields["candidates"].split(",")]
    need(candidates and len(candidates) == len(set(candidates)) and set(candidates).issubset(labels),
         "Native edit names an unknown or duplicate candidate")
    need(fields["component"] == "scripts/summarize.py" and fields["verdict"] == "helped",
         "Native edit requires a separately reviewed mapping")
    return {**fields, "candidate_labels": candidates}


def prepare_task(out, registration, task):
    """Known native demo profile, not a general-purpose semantic cue compiler."""
    need(task in {"ledger-1", "ledger-2"}, "Unsupported native demo task/profile")
    namespace = "demo-oc-agg1"
    base_path = f"runs/{namespace}/{task}"
    selection_path = base_path + "/selection/agg1/selection.json"
    selection = snapshot_json(out, registration, selection_path)
    summary = snapshot_json(out, registration, base_path + "/summary.json")
    exp = selection.get("experience", {})
    need(all(isinstance(exp.get(k), str) and exp[k].strip() for k in ("cue", "lesson", "evidence")),
         "Native experience has no supported entry")
    need(summary["domain"] == "accounting" and selection["mode"] == "agg" and selection["k"] == 1,
         "Unsupported native run profile")
    mode = summary["modes"]["agg"]
    need(summary["task_id"] == task and summary["k"] == 1 and summary["status"] == "ok"
         and mode["task_id"] == task and mode["mode"] == "agg" and mode["k"] == 1
         and mode["ledger"]["task_id"] == task and mode["ledger"]["mode"] == "agg"
         and mode["ledger"]["k"] == 1
         and summary["selections"]["agg"]["task_id"] == task,
         "Native summary/task/mode identity mismatch")
    need(all(summary["selections"]["agg"].get(key) == value for key, value in selection.items()),
         "Native selection and summary records disagree")
    for base_run in summary["base"]:
        expected_id = f"{namespace}/{task}/{base_run['label']}"
        need(base_run["label"] == "base1" and base_run["run_id"] == expected_id
             and base_run["run_dir"].replace("\\", "/").endswith("/executions/" + expected_id),
             "Native baseline rollout identity mismatch")
    need(selection["ok"] and not selection["fallback"] and selection["task_id"] == task,
         "Native selection was not successful")
    need(summary["selections"]["agg"]["experience"] == exp, "Selection/summary experience mismatch")
    selected = selection["chosen_label"]
    labels = summary["modes"]["agg"]["ledger"]["rollouts"]
    need(set(labels) == {"base1", "inv1", "dom1", "agg1"} and selected in labels,
         "Missing or unsupported rollout identity")
    edit = native_edit(exp, labels)
    need(selection["chosen_run_id"] == f"{namespace}/{task}/{selected}", "Chosen run identity mismatch")
    need(selection["chosen_run_dir"].replace("\\", "/").endswith("/executions/" + selection["chosen_run_id"]),
         "Chosen run path does not identify the selected run")
    need(exp["cue"] == "When a ledger includes credits and debits" and
         exp["lesson"] == "Include both signs when summing in scripts/summarize.py.",
         "New semantic lesson requires a separately reviewed profile mapping")
    csv_path = f"sources/{task}/ledger.csv"
    amounts = [Decimal(row["amount"]) for row in csv.DictReader(io.StringIO(snapshot_bytes(out, registration, csv_path).decode()))]
    has_mixed_signs = any(x < 0 for x in amounts) and any(x > 0 for x in amounts)
    need(has_mixed_signs, "Native cue does not match source ledger")
    expected = sum(amounts, Decimal(0))
    positive = sum((x for x in amounts if x > 0), Decimal(0))
    observed, evidence_paths = {}, [csv_path]
    for label in labels:
        run_prefix = f"executions/{namespace}/{task}/{label}"
        answer = snapshot_bytes(out, registration, run_prefix + "/answer.txt").decode().strip()
        trajectory = snapshot_bytes(out, registration, run_prefix + "/trajectory.md").decode()
        need(answer in trajectory, "Answer and trajectory disagree")
        observed[label] = answer
        evidence_paths.extend([run_prefix + "/answer.txt", run_prefix + "/trajectory.md"])
    need(observed["base1"] == f"Total: {positive:.2f}", "Base output does not match the observed filter")
    need(observed[selected] == f"Total: {expected:.2f}", "Chosen artifact fails independent signed-sum check")
    need(all(observed[label] == f"Total: {expected:.2f}" for label in edit["candidate_labels"]),
         "Native edit attribution conflicts with the named execution evidence")
    library = f"library/k1/agg/accounting/harnesses/{task}"
    tree_prefix = library + "/harness/"
    tree_files = {path[len(tree_prefix):]: entry["sha256"] for path, entry in registration["files"].items() if path.startswith(tree_prefix)}
    selected_prefix = base_path + f"/harnesses/{selected}/"
    selected_files = {path[len(selected_prefix):] for path in registration["files"] if path.startswith(selected_prefix)}
    base_files = {path[len("base/"):] for path in registration["files"] if path.startswith("base/")}
    need(set(tree_files) == selected_files - SURFACE_STUBS == base_files == DEMO_COMPONENTS,
         "Incomplete or unsupported native harness component set")
    for relative in tree_files:
        need(snapshot_bytes(out, registration, tree_prefix + relative) == snapshot_bytes(out, registration, base_path + f"/harnesses/{selected}/" + relative),
             "Library artifact differs from selected harness")
        if relative != "scripts/summarize.py":
            need(snapshot_bytes(out, registration, tree_prefix + relative) == snapshot_bytes(out, registration, "base/" + relative),
                 "Unexpected additional component change in single-edit demo")
    native_markdown = snapshot_bytes(out, registration, library + "/EXPERIENCE.md").decode()
    need(exp["lesson"] in native_markdown and exp["cue"] in native_markdown,
         "Native Markdown and structured experience disagree")
    source_script = snapshot_bytes(out, registration, "base/scripts/summarize.py")
    adopted_script = snapshot_bytes(out, registration, tree_prefix + "scripts/summarize.py")
    need(adopted_script == source_script.replace(b" if amount > 0", b""), "Unsupported harness edit")
    tree_digest = sha256(encoded(tree_files)).hexdigest()
    prefix = f"urn:kp:lab:h2:{registration['bundle_sha256']}:{task}"
    source_id = prefix + ":source"
    evidence = [{"id": prefix + ":evidence:" + str(i), "version": registration["files"][p]["sha256"]}
                for i, p in enumerate(evidence_paths)]
    catalog_evidence = [{**ref, "native_path": path, "kind": "source_input" if path == csv_path else "observed_execution"}
                        for ref, path in zip(evidence, evidence_paths)]
    created_at = summary["selections"]["agg"]["selected_at"]
    artifact_ref = {"id": prefix + ":artifact:adopted-harness", "version": tree_digest}
    artifact_output = prefix + ":output:artifact"
    arithmetic = {"scope": "independent arithmetic checks on this native run only", "task": task,
                  "expected_signed_sum": f"{expected:.2f}", "base_positive_only_sum": f"{positive:.2f}",
                  "observed_has_mixed_signs": has_mixed_signs,
                  "observed_outputs": observed, "selected_label": selected,
                  "native_edit_candidate_claim": edit["candidates"], "native_edit_candidate_labels": edit["candidate_labels"],
                  "native_edit_component": edit["component"], "native_edit_verdict": edit["verdict"],
                  "native_selection_trivial": selection.get("trivial", False),
                  "verifier": VERIFIER, "passed": True, "evidence_paths": evidence_paths,
                  "no_llm_calls": True, "no_causal_transfer_or_maintenance_claim": True}
    report_ref = {"id": prefix + ":report:local-arithmetic", "version": sha256(encoded(arithmetic)).hexdigest()}
    report = {"report_ref": report_ref, "subject": {"kind": "artifact", "output_id": artifact_output, "artifact_ref": artifact_ref},
              "status": "pass", "evidence_refs": evidence, "reporter": VERIFIER}
    origin = {"producer_id": "urn:kp:lab:producer:harness2-scripted-demo", "run_id": prefix + ":producer-run",
              "project_id": TARGET["project_id"], "task_id": prefix + ":task", "method": METHOD}
    lesson = {"protocol_version": "0.1", "type": "LessonRevision", "lesson_id": prefix + ":lesson",
              "revision_id": prefix + ":revision:1", "created_at": created_at,
              "title": "Include signed ledger amounts in the summarizer", "content_language": "en",
              "kind": "optimization_insight", "statement": exp["cue"] + ": " + exp["lesson"],
              "recommendation": exp["lesson"], "rationale": selection["why"],
              "limitations": ["Official scripted demo reflection, not an LLM-discovered lesson.",
                              "Arithmetic evidence applies to this native run and fixed signed-ledger contract only.",
                              "At k=1 the sole final was adopted without a competitive selector session.",
                              "Native confidence is a producer statement retained in the source snapshot.",
                              "The official DemoProposer ignores library contents when choosing its edit.",
                              "No cross-project, real-agent, business-benefit or maintenance claim."],
              "targets": ["harness"], "origin": origin,
              "consumption": {"modes": ["optimizer_input"], "triggers": ["offline"]},
              "applicability": {"profile": PROFILE, "requires": [
                  {"field": "task.family", "op": "eq", "value": "ledger_reconciliation"},
                  {"field": "ledger.amount_semantics", "op": "eq", "value": "signed_all"},
                  {"field": "ledger.has_mixed_signs", "op": "eq", "value": True},
                  {"field": "harness.component", "op": "eq", "value": "scripts/summarize.py"}],
                  "excludes": [], "required_capabilities": [CAPABILITY]},
              "dependencies": [{"id": "urn:kp:lab:contract:signed-ledger", "version": "1", "purpose": "validity"}],
              "source_refs": [source_id], "evidence_refs": [r["id"] for r in evidence], "policy_ref": POLICY,
              "required_extensions": [PROVENANCE], "extensions": {PROVENANCE: {
                  "artifact_refs": [artifact_ref], "reports": [{"report_ref": report_ref, "subject": report["subject"]}]}}}
    submission = {"submission_version": "0.1", "type": "ProducerSubmission", "submission_id": prefix + ":submission:1",
                  "adapter": ADAPTER, "producer_run": {"run_id": origin["run_id"], "attempt_id": prefix + ":attempt:1", "method": METHOD,
                      "input_manifest_ref": {"id": source_id, "version": registration["bundle_sha256"]}},
                  "batch_sequence": 0, "final": True, "outputs": [
                      {"output_id": prefix + ":output:lesson", "kind": "lesson", "intent": "create", "record": lesson,
                       "artifact_refs": [artifact_ref], "evidence_refs": evidence},
                      {"output_id": artifact_output, "kind": "artifact", "artifact_ref": artifact_ref,
                       "artifact_kind": "harness", "reported_disposition": "adopted", "evidence_refs": evidence}],
                  "reported_results": [report]}
    artifact = {"artifact_ref": artifact_ref, "artifact_kind": "harness", "source_refs": [source_id], "evidence_refs": evidence,
                "tree_files": tree_files, "native_tree_prefix": tree_prefix}
    manifest = RunManifest(publisher_id="urn:kp:lab:publisher:runner", producer_id=origin["producer_id"], target=TARGET,
        run_id=origin["run_id"], attempt_id=submission["producer_run"]["attempt_id"], method=METHOD,
        input_manifest_ref=submission["producer_run"]["input_manifest_ref"], origin=origin, source_closure=frozenset({source_id}),
        evidence_closure=frozenset(r["id"] for r in evidence), evidence_versions={r["id"]: r["version"] for r in evidence},
        policy_ref=POLICY, namespaces={key: prefix + ":" + key for key in ("submission", "output", "lesson", "revision")},
        allowed_adapters=frozenset({(ADAPTER["id"], ADAPTER["version"])}),
        artifact_snapshots={(artifact_ref["id"], artifact_ref["version"]): artifact},
        report_snapshots={(report_ref["id"], report_ref["version"]): report}, can_submit=True)
    validate_record(lesson)
    validate_submission(submission)
    return {"task": task, "prefix": prefix, "selection": selection, "lesson": lesson, "submission": submission,
            "manifest": manifest, "arithmetic": arithmetic, "artifact": artifact, "report": report,
            "catalog_evidence": catalog_evidence, "native_source": {"selection_path": selection_path,
              "summary_path": base_path + "/summary.json", "markdown_path": library + "/EXPERIENCE.md", "experience": exp}}


def lab_authorizer(prepared):
    m = prepared["manifest"]
    allowed = set(m.source_closure) | set(m.evidence_closure) | {prepared["lesson"]["revision_id"]}
    allowed |= {ref[0] for ref in m.artifact_snapshots} | {ref[0] for ref in m.report_snapshots}
    return lambda target, policy, refs: target == TARGET and policy == POLICY and set(refs).issubset(allowed)


def admit(raw, out, registration, prepared, inbox):
    verify_snapshot(raw, out, registration)
    # Re-derive this bounded mapping from pinned server catalog bytes. A caller's
    # edited recommendation or supplied RunManifest is never the source authority.
    trusted = prepare_task(out, registration, prepared["task"])
    need(encoded(prepared["submission"]) == encoded(trusted["submission"]),
         "Submitted mapping differs from registered native snapshot")
    return inbox.ingest(encoded(prepared["submission"]), trusted_manifest=trusted["manifest"], authorize=lab_authorizer(trusted))


def lab_delivery(prepared, inbox):
    lesson = inbox.revisions[prepared["lesson"]["revision_id"]]
    prefix, manifest = prepared["prefix"], prepared["manifest"]
    now = datetime.now(timezone.utc)
    assessment = {"protocol_version": "0.1", "type": "Assessment", "assessment_id": prefix + ":assessment:local-arithmetic",
                  "revision_id": lesson["revision_id"], "created_at": now.isoformat(), "assessor_id": VERIFIER["id"],
                  "assessor_version": VERIFIER["version"], "kind": "deterministic_test", "basis": "observational",
                  "result": "supports", "target": TARGET, "environment": ENVIRONMENT, "evidence_refs": lesson["evidence_refs"],
                  "metrics": [{"name": "selected_output_matches_signed_sum", "value": 1, "unit": "boolean", "denominator": 1}]}
    validate_record(assessment)
    binding = {"protocol_version": "0.1", "type": "AdoptionBinding", "binding_id": prefix + ":binding:lab-only",
               "revision_id": lesson["revision_id"], "target": TARGET, "generation": 0, "decision": "candidate",
               "serving_state": "inactive", "assessment_refs": [], "policy_ref": POLICY, "environment": ENVIRONMENT}
    revisions = RevisionStore(); revisions.ingest(lesson)
    bindings = BindingStore(); bindings.create(binding)
    context = {"profile": PROFILE, "target": TARGET, "environment": ENVIRONMENT,
               "attributes": {"task.family": "ledger_reconciliation", "ledger.amount_semantics": "signed_all",
                              "ledger.has_mixed_signs": prepared["arithmetic"]["observed_has_mixed_signs"],
                              "harness.component": "scripts/summarize.py"},
               "capabilities": [CAPABILITY], "capabilities_complete": True}
    handler = make_provenance_handler(fetch_artifact=lambda i,v: manifest.artifact_snapshots.get((i,v)),
        fetch_report=lambda i,v: manifest.report_snapshots.get((i,v)),
        authorize_metadata=lambda target,kind,ref: target == TARGET and
            (ref["id"],ref["version"]) in (manifest.artifact_snapshots if kind == "artifact" else manifest.report_snapshots))
    common = {"trusted_revision": revisions.records.get, "trusted_binding": bindings.get, "authorize": lab_authorizer(prepared),
              "dependency_version": lambda ident: "1" if ident == "urn:kp:lab:contract:signed-ledger" else None,
              "extension_handlers": {PROVENANCE: handler}, "current_permission_epoch": lambda target: "lab-epoch-1",
              "token_counter": mock_whitespace_counter, "tokenizer_version": "lab-whitespace-not-model-tokenizer",
              "consumer_mode": "optimizer_input", "trigger": "offline", "recipe_version": "native-demo-trial-1", "now": now}
    refs = [{"revision_id": lesson["revision_id"], "binding_id": binding["binding_id"]}]
    def make_packet(context_value=context, **overrides):
        args = {**common, "packet_id": prefix + ":packet", "run_id": prefix + ":consumer-run", "ttl_seconds": 60, "token_budget": 6000}
        args.update(overrides)
        return compose(refs, encoded(context_value), **args)
    candidate_packet = make_packet()
    active = {**binding, "generation": 1, "decision": "approved", "serving_state": "active", "assessment_refs": [assessment["assessment_id"]]}
    decision = TrustedDecisionContext("urn:kp:lab:arithmetic-reviewer", True, True, frozenset({(TARGET["workspace_id"], TARGET["app_id"])}))
    bindings.update(active, 0, trusted_decision=decision, trusted_assessment=lambda ident: assessment if ident == assessment["assessment_id"] else None)
    packet = make_packet()
    consumption = consume(packet, encoded(context), **common, run_id=prefix + ":consumer-run", current_token_budget=6000,
        trusted_packet=lambda ident: packet if ident == packet["packet_id"] else None,
        event_id=prefix + ":event:exposure-template", event_source="urn:kp:lab:context-reader")
    # Only write authorized text to a local context file. No downstream agent ran.
    controls = {"candidate_not_served": len(candidate_packet["items"]) == 0,
                "optimizer_packet_item_count": len(packet["items"]),
                "missing_provenance_handler_not_served": len(make_packet(extension_handlers={})["items"]) == 0,
                "revoked_permission_not_served": len(make_packet(authorize=lambda *args: False)["items"]) == 0,
                "executor_mode_not_served": len(make_packet(consumer_mode="executor_guidance")["items"]) == 0,
                "unknown_profile_not_served": len(make_packet({**context, "profile": "urn:unknown:profile"})["items"]) == 0,
                "wrong_amount_semantics_not_served": len(make_packet({**context, "attributes": {**context["attributes"], "ledger.amount_semantics": "positive_only"}})["items"]) == 0,
                "unmixed_ledger_not_served": len(make_packet({**context, "attributes": {**context["attributes"], "ledger.has_mixed_signs": False}})["items"]) == 0,
                "unknown_sign_mix_not_served": len(make_packet({**context, "attributes": {k:v for k,v in context["attributes"].items() if k != "ledger.has_mixed_signs"}})["items"]) == 0,
                "cross_target_not_served": len(make_packet({**context, "target": {**TARGET, "app_id": "urn:kp:lab:other-app"}})["items"]) == 0}
    need(controls["optimizer_packet_item_count"] == 1 and all(v is True for k,v in controls.items() if k != "optimizer_packet_item_count"), "Delivery gate control failed")
    return {"assessment": assessment, "candidate_binding": binding, "active_lab_binding": active, "context": context,
            "packet": packet, "consumption": consumption, "controls": controls,
            "claim": "Authorized context returned and saved locally; no agent injection/application/benefit observed."}


def run(raw, out):
    raw, out = Path(raw).resolve(), Path(out).resolve()
    registration = register_snapshot(raw, out)
    demo = snapshot_json(out, registration, "demo.json")
    need(demo["done"] == 2 and demo["failed"] == 0, "Official demo did not complete")
    inbox, task_results = ProducerInbox(), []
    for task in [item["task"] for item in demo["tasks"]]:
        prepared = prepare_task(out, registration, task)
        receipt = admit(raw, out, registration, prepared, inbox)
        replay = admit(raw, out, registration, prepared, inbox)
        need(replay["replayed"] and receipt["lesson_count"] == 1, "Admission/replay check failed")
        delivery = lab_delivery(prepared, inbox)
        dest = out / task
        for name in ("submission", "lesson", "arithmetic", "artifact", "report", "native_source", "catalog_evidence"):
            dump(dest / (name + ".json"), prepared[name])
        dump(dest / "receipt.json", receipt); dump(dest / "replay_receipt.json", replay)
        for name in ("assessment", "candidate_binding", "active_lab_binding", "context", "packet", "controls"):
            dump(dest / (name + ".json"), delivery[name])
        # A returned event is a template. It is not committed as an exposure or application.
        dump(dest / "consume_result.json", {**delivery["consumption"], "event_committed": False, "claim": delivery["claim"]})
        (dest / "optimizer_context.txt").write_text(delivery["consumption"]["text"], encoding="utf-8")
        m = prepared["manifest"]
        dump(dest / "trusted_manifest.json", {"publisher_id": m.publisher_id, "producer_id": m.producer_id, "target": m.target,
            "run_id": m.run_id, "attempt_id": m.attempt_id, "method": m.method, "input_manifest_ref": m.input_manifest_ref,
            "origin": m.origin, "source_closure": sorted(m.source_closure), "evidence_closure": sorted(m.evidence_closure),
            "evidence_versions": m.evidence_versions, "policy_ref": m.policy_ref, "namespaces": m.namespaces,
            "allowed_adapters": [list(x) for x in m.allowed_adapters], "artifact_snapshots": list(m.artifact_snapshots.values()),
            "report_snapshots": list(m.report_snapshots.values()), "can_submit": m.can_submit, "authority": "configured local lab runner; not enterprise identity"})
        task_results.append({"task": task, "lesson_count": receipt["lesson_count"], "artifact_count": receipt["artifact_count"],
            "evidence_reference_count": len(m.evidence_closure), "original_experience": prepared["native_source"]["experience"],
            "original_selection_reason": prepared["selection"]["why"], "arithmetic": prepared["arithmetic"],
            "candidate_admitted": True, "replay_deduplicated": True, "controls": delivery["controls"],
            "context_delivery_only": True, "business_adoption": False})
    mapping = [
        {"native": "cue", "action": "preserve + bound", "target": "source snapshot; explicit ledger applicability profile", "automatic_semantic_generalization": False},
        {"native": "lesson", "action": "direct copy", "target": "recommendation; cue + lesson forms statement"},
        {"native": "evidence", "action": "preserve claim + resolve", "target": "source snapshot + 9 versioned input/answer/trajectory refs per task"},
        {"native": "confidence", "action": "preserve only", "target": "native_source.json; no top-level trust field"},
        {"native": "edits", "action": "preserve + cross-check", "target": "native source; inv1 attribution remains distinct from selected agg1"},
        {"native": "why / chosen label / run ID", "action": "copy + identity check", "target": "rationale, origin, trusted manifest; trivial selection remains explicit"},
        {"native": "adopted harness tree", "action": "snapshot", "target": "artifact output + required provenance extension; no deployment"},
        {"native": "observed execution outputs", "action": "independent local arithmetic check", "target": "our versioned report/Assessment, not native selector score"},
        {"native": "tenant / policy / consumer mode", "action": "configured by lab host", "target": "lab-only target/policy; optimizer_input/offline"}]
    dump(out / "conversion_map.json", mapping)
    summary = {"status": "passed", "source_bundle_sha256": registration["bundle_sha256"], "native_files_pinned": len(registration["files"]),
               "official_execution_count": demo["execution_count"], "official_scripted_editor_calls": demo["editor_calls"], "llm_calls": 0,
               "lessons": len(task_results), "artifacts": len(task_results), "unique_recommendations": len({x["original_experience"]["lesson"] for x in task_results}),
               "automatic_merge": False, "context_packets": len(task_results), "agent_application_observed": False,
               "lab_authority_only": True, "original_minimal_service_changed": False, "tasks": task_results,
               "limits": ["Original official demo is deterministic and ignores lessons in its edit rule.",
                          "Only known native signed-ledger demo semantics are mapped; no general LLM cue compiler.",
                          "Source authority, policy and adoption are configured local lab fixtures, not enterprise integrations.",
                          "Reference inbox and bindings remain in-memory; production durability is untested.",
                          "Composer uses a whitespace counter, not a model tokenizer.",
                          "No causal learning, real-agent performance, production readiness or maintenance benefit measured."]}
    dump(out / "conversion_summary.json", summary)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-run", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    summary = run(args.raw_run, args.out)
    print(json.dumps({k: summary[k] for k in ("status", "lessons", "artifacts", "context_packets", "llm_calls", "agent_application_observed")}))


if __name__ == "__main__":
    main()
