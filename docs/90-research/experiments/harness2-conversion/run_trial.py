"""Rerun the pinned, credential-free Harness2 demo and the bounded KLIP bridge.

Every execution uses a new directory. Existing evidence is never overwritten.
This runs scripted official editors and real local Python, with zero model calls.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from hashlib import sha1, sha256
from importlib.metadata import version
import json
import os
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parent


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def verify_sources():
    checked = []
    upstream = json.loads((ROOT / "upstream_manifest.json").read_text())
    for item in upstream["files"]:
        path = ROOT / "upstream" / item["path"]
        raw = path.read_bytes()
        blob = sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        if blob != item["git_blob_sha"] or sha256(raw).hexdigest() != item["sha256"]:
            raise ValueError("Pinned upstream bytes changed: " + item["path"])
        checked.append("upstream/" + item["path"])
    runtime = json.loads((ROOT / "reference_runtime/SOURCE_MANIFEST.json").read_text())
    for item in runtime["files"]:
        path = ROOT / "reference_runtime" / item["path"]
        if sha256(path.read_bytes()).hexdigest() != item["trial_sha256"]:
            raise ValueError("Recorded trial runtime bytes changed: " + item["path"])
        checked.append("reference_runtime/" + item["path"])
    return checked


def snapshot_trial_sources(output):
    paths = [ROOT / name for name in ("run_trial.py", "upstream_manifest.json",
             "audit/raw_run_audit.py", "audit/bridge_reaudit.py", "bridge/run_conversion.py", "bridge/test_conversion.py")]
    paths += [p for p in (ROOT / "reference_runtime").rglob("*")
              if p.is_file() and "__pycache__" not in p.parts]
    recorded = {}
    for path in sorted(paths):
        rel = path.relative_to(ROOT).as_posix()
        raw = path.read_bytes()
        dest = output / "executed_sources" / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(raw)
        recorded[rel] = sha256(raw).hexdigest()
    write_json(output / "executed_source_manifest.json", recorded)
    return recorded


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="New output directory; existing paths are rejected")
    args = parser.parse_args(argv)
    if sys.version_info < (3, 12) or sys.version_info >= (3, 14):
        parser.error("Pinned upstream supports Python 3.12 or 3.13")
    output = (args.output or ROOT / "reruns" / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")).resolve()
    if output.exists():
        parser.error("Output already exists; choose a new directory: " + str(output))
    checked = verify_sources()
    dependencies = {name: version(name) for name in ("jsonschema", "referencing")}
    output.mkdir(parents=True, exist_ok=False)
    logs = output / "logs"
    logs.mkdir()
    source_snapshot = snapshot_trial_sources(output)
    summary = {
        "started_at": utc_now(),
        "scope": "Official scripted demo, native artifact conversion, local arithmetic assessment and bounded context delivery; no LLM calls or business efficacy claim.",
        "upstream_commit": "6868817518876de8fd170c6a8354daca273b6191",
        "source_files_verified": len(checked),
        "executed_source_manifest": "executed_source_manifest.json",
        "python_version": sys.version,
        "dependencies": dependencies,
        "output_directory": str(output),
        "stages": [],
        "passed": False,
    }
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "upstream")
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    stages = [
        ("official_demo", [sys.executable, "-m", "harness2.cli.demo", "--output", str(output / "raw_run"), "--k", "1", "--mode", "parallel"]),
        ("raw_evidence_audit", [sys.executable, str(ROOT / "audit/raw_run_audit.py"), "--raw-run", str(output / "raw_run"), "--out", str(output / "raw_audit.json")]),
        ("klip_conversion", [sys.executable, str(ROOT / "bridge/run_conversion.py"), "--raw-run", str(output / "raw_run"), "--out", str(output / "converted")]),
        ("conversion_boundaries", [sys.executable, str(ROOT / "bridge/test_conversion.py"), "--raw-run", str(output / "raw_run"), "--out", str(output / "conversion_tests.json")]),
        ("independent_bridge_audit", [sys.executable, str(ROOT / "audit/bridge_reaudit.py"), "--raw-run", str(output / "raw_run"), "--converted", str(output / "converted"), "--out", str(output / "bridge_review.json")]),
    ]
    summary_path = output / "run_summary.json"
    write_json(summary_path, summary)
    for name, command in stages:
        record = {"name": name, "command": command, "started_at": utc_now()}
        try:
            result = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True, timeout=180)
            (logs / (name + ".stdout.txt")).write_text(result.stdout, encoding="utf-8")
            (logs / (name + ".stderr.txt")).write_text(result.stderr, encoding="utf-8")
            record.update(returncode=result.returncode, passed=result.returncode == 0)
        except subprocess.TimeoutExpired:
            record.update(returncode=None, passed=False, error="stage_timeout_180_seconds")
        except OSError as exc:
            record.update(returncode=None, passed=False, error=str(exc))
        changed_sources = [rel for rel, digest in source_snapshot.items()
                           if sha256((ROOT / rel).read_bytes()).hexdigest() != digest]
        if changed_sources:
            record.update(passed=False, source_changed_during_run=changed_sources)
        record["finished_at"] = utc_now()
        summary["stages"].append(record)
        write_json(summary_path, summary)
        print(name + ": " + ("PASS" if record["passed"] else "FAIL"), flush=True)
        if not record["passed"]:
            print("Inspect stage logs: " + str(logs), file=sys.stderr)
            return 1
    summary["passed"] = True
    summary["finished_at"] = utc_now()
    write_json(summary_path, summary)
    print("Complete: " + str(summary_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
