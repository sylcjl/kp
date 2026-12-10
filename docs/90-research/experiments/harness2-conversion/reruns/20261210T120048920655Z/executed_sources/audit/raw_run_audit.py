"""Independent read-only audit of the already-executed official demo bundle."""
import argparse
import csv
import difflib
import hashlib
import json
from decimal import Decimal
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "raw_run"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-run", type=Path, default=ROOT / "raw_run")
    parser.add_argument("--out", type=Path, default=ROOT / "audit/raw_run_audit.json")
    args = parser.parse_args(argv)
    RAW = args.raw_run.resolve()
    checks = []
    task_reports = []

    def check(name, actual, expected=True):
        checks.append({"name": name, "pass": actual == expected,
                       "actual": actual, "expected": expected})

    demo = json.loads((RAW / "demo.json").read_text())
    check("official_tasks_completed", demo["done"], 2)
    check("official_tasks_failed", demo["failed"], 0)
    check("official_execution_count", demo["execution_count"], 8)
    check("official_editor_calls", demo["editor_calls"], 8)
    check("library_entries_before_tasks",
          [t["library_entries_before"]["agg"] for t in demo["tasks"]], [0, 1])

    for task in ("ledger-1", "ledger-2"):
        work = RAW / "runs/demo-oc-agg1" / task
        source = RAW / "sources" / task / "ledger.csv"
        amounts = [Decimal(r["amount"]) for r in csv.DictReader(source.open())]
        expected = sum(amounts, Decimal(0))
        positive_total = sum((x for x in amounts if x > 0), Decimal(0))
        summary = json.loads((work / "summary.json").read_text())
        selection_path = work / "selection/agg1/selection.json"
        selection = json.loads(selection_path.read_text())
        library = RAW / "library/k1/agg/accounting/harnesses" / task
        observations = {}
        for label in ("base1", "inv1", "dom1", "agg1"):
            execution = RAW / "executions/demo-oc-agg1" / task / label
            answer = (execution / "answer.txt").read_text().strip()
            observations[label] = answer
            value = positive_total if label == "base1" else expected
            check(task + ":answer:" + label, answer, f"Total: {value:.2f}")
            check(task + ":trajectory:" + label,
                  answer in (execution / "trajectory.md").read_text())
        check(task + ":chosen_label", selection["chosen_label"], "agg1")
        check(task + ":chosen_run_id", selection["chosen_run_id"],
              f"demo-oc-agg1/{task}/agg1")
        chosen_path = Path(selection["chosen_run_dir"])
        check(task + ":chosen_run_path",
              chosen_path.resolve(),
              (RAW / "executions/demo-oc-agg1" / task / "agg1").resolve())
        check(task + ":trivial_selection", selection["trivial"])
        check(task + ":single_final", selection["n_candidates"], 1)
        check(task + ":selection_experience_matches_summary",
              selection["experience"], summary["selections"]["agg"]["experience"])
        check(task + ":native_cue_lesson_evidence_present",
              all(isinstance(selection["experience"].get(k), str)
                  and selection["experience"][k].strip()
                  for k in ("cue", "lesson", "evidence")))
        markdown = (library / "EXPERIENCE.md").read_text()
        check(task + ":native_experience_matches_library",
              all(selection["experience"][k] in markdown
                  for k in ("cue", "lesson", "evidence", "confidence", "edits")))
        check(task + ":library_adoption_run_matches",
              f"run `{selection['chosen_run_id']}`" in markdown)
        base_files = {p.relative_to(RAW / "base").as_posix(): p
                      for p in (RAW / "base").rglob("*") if p.is_file()}
        library_files = {p.relative_to(library / "harness").as_posix(): p
                         for p in (library / "harness").rglob("*") if p.is_file()}
        check(task + ":library_retains_complete_base_file_set",
              set(base_files), set(library_files))
        differences = []
        for rel, path in library_files.items():
            check(task + ":library_matches_adopted_tree:" + rel,
                  digest(path), digest(work / "harnesses/agg1" / rel))
            if path.read_bytes() != base_files[rel].read_bytes():
                differences.append(rel)
        check(task + ":changed_components", sorted(differences), ["scripts/summarize.py"])
        before = (RAW / "base/scripts/summarize.py").read_text()
        after = (library / "harness/scripts/summarize.py").read_text()
        check(task + ":exact_script_change", after, before.replace(" if amount > 0", ""))
        task_reports.append({
            "task": task, "amounts": list(map(str, amounts)),
            "expected_signed_sum": str(expected), "observed": observations,
            "chosen_label": selection["chosen_label"],
            "chosen_run_id": selection["chosen_run_id"],
            "selection_was_trivial_single_final": selection["trivial"],
            "native_experience": selection["experience"],
            "source_sha256": digest(source),
            "selection_sha256": digest(selection_path),
            "library_experience_sha256": digest(library / "EXPERIENCE.md"),
            "library_harness_files": {k: digest(v) for k, v in sorted(library_files.items())},
            "script_diff": "".join(difflib.unified_diff(before.splitlines(True), after.splitlines(True),
                                                       fromfile="base", tofile="adopted")),
        })

    first_entry = RAW / "library/k1/agg/accounting/harnesses/ledger-1/EXPERIENCE.md"
    for stage in ("inv1", "dom1", "agg1"):
        copy = RAW / "runs/demo-oc-agg1/ledger-2/context" / stage / "library/harnesses/ledger-1/EXPERIENCE.md"
        check("ledger-2:prior_lesson_exposed:" + stage, digest(copy), digest(first_entry))

    result = {"scope": "Independent read-only arithmetic, identity and snapshot audit; no LLM calls or rerun of optimizer.",
              "passed": all(c["pass"] for c in checks),
              "checks_passed": sum(c["pass"] for c in checks), "checks_total": len(checks),
              "tasks": task_reports, "checks": checks,
              "limitations": [
                  "Official DemoProposer uses scripted edits and reflection, not model inference.",
                  "k=1 selection accepts a single final; adoption was not a comparative winner decision.",
                  "Prior lesson exposure is confirmed on disk; DemoProposer ignores it for its fixed edit policy.",
                  "The two tasks are predefined synthetic arithmetic fixtures, not business effectiveness evidence."
              ]}
    output = args.out.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, default=lambda v: str(v) if isinstance(v, Path) else sorted(v)) + "\n")
    print(json.dumps({"passed": result["passed"], "checks_passed": result["checks_passed"],
                      "checks_total": result["checks_total"], "report": str(output)}))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
