"""Reproduce all four suites in a disposable copy, preserving historical reports.

The report is an engineering verification, not an agent-effectiveness benchmark.
The frozen baseline is never mutated by this runner. New reports go to reruns/.
"""
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parent


def main():
    baseline = json.loads((ROOT / "baseline_manifest.json").read_text())["sha256"]
    changed = [name for name, value in baseline.items()
               if sha256((ROOT / "baseline" / name).read_bytes()).hexdigest() != value]
    if changed:
        raise RuntimeError("Frozen baseline was changed: " + ", ".join(changed))
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    output = ROOT / "reruns" / stamp
    output.mkdir(parents=True)
    stages = [
        ("baseline", ["baseline/run_validation.py"], "baseline/conformance_results.json"),
        ("shared", ["validation/shared_scenarios.py", "--variant", "both", "--output", "shared_results.json"], "shared_results.json"),
        ("audit", ["validation/audit_tests.py"], "results/audit_results.json"),
        ("adapters", ["-m", "change_exercise.run_exercise", "--phase", "expanded"], "change_exercise/expanded_results.json"),
    ]
    records = []
    with tempfile.TemporaryDirectory(prefix="klip-complete-validation-") as temporary:
        work = Path(temporary)
        for name in ("baseline", "minimal", "validation", "change_exercise"):
            shutil.copytree(ROOT / name, work / name, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        shutil.copyfile(ROOT / "VALIDATION_SPEC.md", work / "VALIDATION_SPEC.md")
        before = sha256((work / "minimal/service.py").read_bytes()).hexdigest()
        for name, arguments, artifact in stages:
            start = time.perf_counter()
            result = subprocess.run([sys.executable, *arguments], cwd=work, capture_output=True, text=True, timeout=45)
            (output / (name + ".log")).write_text(result.stdout + result.stderr)
            produced = work / artifact
            if produced.exists():
                shutil.copyfile(produced, output / (name + "_results.json"))
            records.append({"name": name, "command": [sys.executable, *arguments],
                            "exit_code": result.returncode, "seconds": round(time.perf_counter()-start, 3),
                            "report": name + "_results.json", "log": name + ".log"})
            print(name + ": " + ("PASS" if result.returncode == 0 else "FAIL"))
        after = sha256((work / "minimal/service.py").read_bytes()).hexdigest()
    report = {"report_date": "2026-12-09", "executed_at_utc": datetime.now(timezone.utc).isoformat(),
              "all_commands_passed": all(x["exit_code"] == 0 for x in records),
              "core_sha256_before": before, "core_sha256_after": after,
              "core_unchanged": before == after, "baseline_snapshot_checked": True,
              "model_calls": 0, "native_framework_runs": 0, "stages": records,
              "interpretation": "Passing executable scenarios do not imply all G01-G16 capabilities are implemented; consult gate_status.json and the report."}
    (output / "summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print("Reports: " + str(output))
    return 0 if report["all_commands_passed"] and report["core_unchanged"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
