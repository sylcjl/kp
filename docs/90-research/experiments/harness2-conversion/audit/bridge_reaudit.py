"""Independent native-byte cross-checks and reruns of two discovered counterexamples."""
import argparse
from copy import deepcopy
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile


ROOT = Path(__file__).resolve().parents[1]


def read_json(path):
    return json.loads(path.read_text())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-run", type=Path, default=ROOT / "raw_run")
    parser.add_argument("--converted", type=Path, default=ROOT / "results/converted")
    parser.add_argument("--out", type=Path, default=ROOT / "audit/bridge_review.json")
    args = parser.parse_args(argv)
    raw, converted = args.raw_run.resolve(), args.converted.resolve()
    source = ROOT / "bridge/run_conversion.py"
    source_hash = digest(source)
    spec = importlib.util.spec_from_file_location("independent_audit_bridge", source)
    bridge = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bridge)
    checks = []

    def check(name, value, detail=None):
        checks.append({"name": name, "pass": bool(value), "detail": detail})

    manifest = read_json(converted / "source_manifest.json")
    bad_files = []
    for rel, entry in manifest["files"].items():
        if digest(raw / rel) != entry["sha256"] or digest(converted / entry["object"]) != entry["sha256"]:
            bad_files.append(rel)
    check("every_registered_raw_and_archived_file_matches", not bad_files,
          {"files_checked": len(manifest["files"]), "mismatches": bad_files})
    summary = read_json(converted / "conversion_summary.json")
    check("summary_does_not_claim_agent_application", summary["agent_application_observed"] is False)
    check("zero_model_calls", summary["llm_calls"] == 0)
    check("two_lineages_one_recommendation_no_merge",
          summary["lessons"] == 2 and summary["unique_recommendations"] == 1 and summary["automatic_merge"] is False)
    for task in ("ledger-1", "ledger-2"):
        directory = converted / task
        lesson, evidence, artifact = (read_json(directory / name) for name in
                                     ("lesson.json", "catalog_evidence.json", "artifact.json"))
        source_record = read_json(directory / "native_source.json")
        native = read_json(raw / source_record["selection_path"])
        check(task + ":recommendation_is_native", lesson["recommendation"] == native["experience"]["lesson"])
        check(task + ":all_native_experience_fields_preserved", source_record["experience"] == native["experience"])
        check(task + ":confidence_not_promoted", "confidence" not in lesson)
        check(task + ":evidence_versions_bind_real_files",
              len(evidence) == 9 and all(e["version"] == digest(raw / e["native_path"]) for e in evidence))
        check(task + ":lesson_evidence_closure", set(lesson["evidence_refs"]) == {e["id"] for e in evidence})
        tree = raw / artifact["native_tree_prefix"]
        actual_tree = {p.relative_to(tree).as_posix(): digest(p) for p in tree.rglob("*") if p.is_file()}
        check(task + ":complete_artifact_matches_native_tree", artifact["tree_files"] == actual_tree and len(actual_tree) == 5)
        report = read_json(directory / "report.json")
        assessment = read_json(directory / "assessment.json")
        check(task + ":report_subject_is_exact_artifact", report["subject"]["artifact_ref"] == artifact["artifact_ref"])
        check(task + ":assessment_is_local_observation",
              assessment["kind"] == "deterministic_test" and assessment["basis"] == "observational"
              and assessment["assessor_id"] == "urn:kp:lab:signed-arithmetic-verifier")
        check(task + ":native_and_derived_reports_distinguished",
              native["trivial"] is True and report["reporter"]["id"] == "urn:kp:lab:signed-arithmetic-verifier")
        mixed = {"field": "ledger.has_mixed_signs", "op": "eq", "value": True}
        check(task + ":cue_not_broadened_to_unknown_signs", mixed in lesson["applicability"]["requires"])
        check(task + ":genuine_ledger_profile",
              lesson["applicability"]["profile"] == "urn:kp:context-profile:ledger-signed-sum:1")
        check(task + ":optimizer_only", lesson["consumption"] == {"modes": ["optimizer_input"], "triggers": ["offline"]})
        receipt = read_json(directory / "receipt.json")
        check(task + ":admission_is_candidate_only", receipt["outcome"] == "candidates_admitted"
              and receipt["outputs"][0]["admission"] == "candidate_only")
        consumption = read_json(directory / "consume_result.json")
        check(task + ":no_exposure_event_committed", consumption["event_committed"] is False)
        check(task + ":local_context_contains_native_lesson",
              native["experience"]["lesson"] in (directory / "optimizer_context.txt").read_text())
        controls = read_json(directory / "controls.json")
        check(task + ":recorded_delivery_controls", controls["optimizer_packet_item_count"] == 1
              and all(v is True for k, v in controls.items() if k != "optimizer_packet_item_count"))

    counterexamples = []
    for case in ("missing_native_library_systemprompt", "wrong_summary_task_id"):
        with tempfile.TemporaryDirectory(prefix="bridge-reaudit-", dir=ROOT / "audit") as td:
            temporary = Path(td)
            altered = temporary / "raw"
            shutil.copytree(raw, altered)
            if case == "missing_native_library_systemprompt":
                (altered / "library/k1/agg/accounting/harnesses/ledger-1/harness/systemprompt.md").unlink()
                expected_error = "component set"
            else:
                path = altered / "runs/demo-oc-agg1/ledger-1/summary.json"
                value = read_json(path)
                value["task_id"] = value["modes"]["agg"]["task_id"] = "ledger-2"
                path.write_text(json.dumps(value))
                expected_error = "identity mismatch"
            out = temporary / "converted"
            registration = bridge.register_snapshot(altered, out)
            try:
                bridge.prepare_task(out, registration, "ledger-1")
                result = {"case": case, "rejected": False, "error": None}
            except bridge.ProtocolError as exc:
                result = {"case": case, "rejected": True, "error": str(exc)}
            counterexamples.append(result)
            check("fixed_counterexample:" + case,
                  result["rejected"] and expected_error in result["error"], result)
    check("reviewed_bridge_source_did_not_change_during_audit", digest(source) == source_hash)
    result = {"scope": "Independent source/evidence/artifact binding readback and two previously observed import failures.",
              "bridge_sha256": source_hash,
              "profile_runtime_sha256": digest(ROOT / "reference_runtime/reference/klip.py"),
              "passed": all(c["pass"] for c in checks), "checks_passed": sum(c["pass"] for c in checks),
              "checks_total": len(checks), "checks": checks, "counterexamples": counterexamples,
              "limits": [
                  "Raw source authority is the configured local lab runner; hashes do not independently authenticate a remote producer.",
                  "Local deterministic arithmetic supports only the two observed fixtures and their fixed contract.",
                  "Lab assessment/reviewer/permission roles are configured fixtures, not human review or enterprise authorization integration.",
                  "Returned optimizer context is not observed agent injection, application, or model benefit."
              ]}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"passed": result["passed"], "checks_passed": result["checks_passed"],
                      "checks_total": result["checks_total"], "bridge_sha256": source_hash,
                      "counterexamples": counterexamples, "report": str(args.out)}))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
