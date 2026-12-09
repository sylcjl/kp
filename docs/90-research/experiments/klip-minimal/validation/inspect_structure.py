"""Record source ownership and imports; line counts are not a cost benchmark."""
import ast
from hashlib import sha256
from importlib.metadata import version
import json
from pathlib import Path
import platform
import sqlite3
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def source(path):
    value = path.read_text()
    tree = ast.parse(value)
    return {"path": str(path.relative_to(ROOT)), "sha256": sha256(path.read_bytes()).hexdigest(),
            "physical_lines": len(value.splitlines()),
            "nonblank_lines": sum(bool(line.strip()) for line in value.splitlines()),
            "imports": sorted({node.module or "" for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)} |
                              {alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names})}


def main():
    files = [ROOT / "baseline/reference" / name for name in ("klip.py", "composer.py", "producer.py", "vertical_slice.py")]
    fresh = subprocess.run([sys.executable, "-c", "import json,sys; import minimal.service; print(json.dumps({x:x in sys.modules for x in ['klip','composer','producer','vertical_slice']}))"], cwd=ROOT, capture_output=True, text=True, check=True)
    report = {"environment": {"python": platform.python_version(), "sqlite": sqlite3.sqlite_version,
                              **{name: version(name) for name in ("jsonschema", "referencing", "fastapi", "starlette", "httpx")}},
              "baseline_implementation_files": [source(p) for p in files],
              "minimal_implementation_files": [source(ROOT / "minimal" / name) for name in ("__init__.py", "service.py")],
              "minimal_test_only_files": [str(p.relative_to(ROOT)) for p in sorted((ROOT / "minimal").rglob("*.py"))
                                          if p not in (ROOT / "minimal/__init__.py", ROOT / "minimal/service.py")],
              "adapter_implementation_files": [source(p) for p in sorted((ROOT / "change_exercise").glob("*.py")) if p.name not in ("run_exercise.py", "__init__.py")],
              "minimal_imports_in_fresh_python_process": json.loads(fresh.stdout),
              "reused_contracts": [{"path": str(p.relative_to(ROOT)), "bytes": p.stat().st_size, "sha256": sha256(p.read_bytes()).hexdigest()}
                                   for p in [ROOT / "baseline/schema/klip.schema.json", ROOT / "baseline/schema/producer-submission.schema.json"]],
              "sqlite_tables": ["records", "runs", "adoptions", "receipts"],
              "scope_caveats": ["The baseline includes a FastAPI transport; the new module has no HTTP transport.",
                                "The new module adds local SQLite persistence while removing generic packet/extension/producer pathways.",
                                "Both expose high-level centralized service methods. Fewer caller callbacks are not a demonstrated advantage.",
                                "Line counts describe these snapshots only; no maintenance effort percentage is estimated.",
                                "There is no real agent SDK, native source connector, external PDP or model call."]}
    (ROOT / "structure_metrics.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"baseline_physical_lines": sum(x["physical_lines"] for x in report["baseline_implementation_files"]),
                      "minimal_physical_lines": sum(x["physical_lines"] for x in report["minimal_implementation_files"]),
                      "imported_old_engines": report["minimal_imports_in_fresh_python_process"]}))


if __name__ == "__main__":
    main()
