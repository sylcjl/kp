"""Reproduce the saved runtime race, or verify the bounded current repair.

This local test instruments only the clear/work scheduling boundary. It does not
modify the subject source or baseline, and uses an isolated temporary database.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import threading
import types


def run(historical=False):
    root = Path(__file__).resolve().parent
    source = root / "history" / "service_600_lines.py" if historical else root / "service.py"
    module = types.ModuleType("runtime_concurrency_subject")
    # The retained bytes use the original file location for bundled-schema lookup.
    module.__file__ = str(root / "service.py")
    exec(compile(source.read_bytes(), module.__file__, "exec"), module.__dict__)
    with tempfile.TemporaryDirectory() as directory:
        service = module.LessonsService(Path(directory) / "race.sqlite")
        produced = service.produce()
        rid = service.ingest("producer", json.dumps(produced["submission"]).encode())["outputs"][0]["revision_id"]
        service.adopt("reviewer", rid, 0)
        cleared, resume, refresh_started, refresh_entered, refresh_done = (threading.Event() for _ in range(5))
        original_clear, observations, errors = service._clear, {}, []

        def instrumented_clear(actor, run_id):
            if threading.current_thread().name == "concurrent-refresh":
                refresh_entered.set()
            result = original_clear(actor, run_id)
            if threading.current_thread().name == "paused-tool":
                cleared.set()
                if not resume.wait(5):
                    raise RuntimeError("test release barrier timed out")
            return result

        def tool():
            try:
                observations["tool"] = service.tool_action("runtime", produced["run_id"], "query", "net_total")
            except Exception as exc:
                errors.append(repr(exc))

        def refresh():
            try:
                refresh_started.set()
                observations["refresh"] = service.refresh("runtime", produced["run_id"])
            except Exception as exc:
                errors.append(repr(exc))
            finally:
                refresh_done.set()

        service._clear = instrumented_clear
        first = threading.Thread(target=tool, name="paused-tool")
        second = threading.Thread(target=refresh, name="concurrent-refresh")
        first.start()
        if not cleared.wait(5):
            raise RuntimeError("tool did not reach the committed clear barrier")
        second.start()
        if not refresh_started.wait(5):
            raise RuntimeError("refresh thread did not start")
        entered_while_paused = refresh_entered.wait(0.5)
        completed_while_paused = refresh_done.wait(0.5) if entered_while_paused else False
        slot_while_paused = service.runtime_slot(produced["run_id"])
        resume.set()
        first.join(5)
        second.join(5)
        if first.is_alive() or second.is_alive():
            errors.append("thread did not finish")
        violation = entered_while_paused and completed_while_paused and bool(slot_while_paused["text"])
        result = {
            "subject": str(source.relative_to(root)),
            "source_sha256": sha256(source.read_bytes()).hexdigest(),
            "historical": historical,
            "scope": "two runtime calls sharing one LessonsService instance and one run",
            "refresh_entered_before_paused_tool_resumed": entered_while_paused,
            "refresh_completed_before_paused_tool_resumed": completed_while_paused,
            "slot_nonempty_before_paused_tool_resumed": bool(slot_while_paused["text"]),
            "tool_injection_id": observations.get("tool", {}).get("injection_id"),
            "refresh_status": observations.get("refresh", {}).get("status"),
            "counterexample_observed": violation,
            "errors": errors,
            "expectation_met": not errors and (violation if historical else not entered_while_paused),
            "limitations": "No multi-instance/process runtime lease; 0.5s scheduling observation is a local regression fixture.",
        }
        service.close()
        return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--historical", action="store_true")
    parser.add_argument("--output")
    options = parser.parse_args()
    report = run(options.historical)
    encoded = json.dumps(report, indent=2) + "\n"
    if options.output:
        Path(options.output).write_text(encoded)
    print(encoded, end="")
    raise SystemExit(0 if report["expectation_met"] else 1)
