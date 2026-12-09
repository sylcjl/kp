"""A bounded, independent SQLite implementation for the maintenance experiment.

Only the baseline JSON schemas are reused (jsonschema validation); no baseline
Python engine is imported. One canonical trace producer, one structured-query
profile, one advisory mode and host-controlled local context are supported.
Multiple lineages share that fixed template; serving has a fixed whole-lesson
count/UTF-8 byte cap, not a tokenizer or model context-window guarantee. Database
record retention is unbounded; compaction and lifecycle retention are absent.
Runtime calls are serialized through one service instance's existing RLock.
Use one active runtime service instance/process per database; this is not a
cross-instance lease. Independent connections may still exercise adoption CAS.
Deliveries are durable INTERNAL receipts, not portable LessonContextPackets.
DemoPolicy is a fixture, not authentication/PDP. No model, production tool,
cross-process runtime slot transport, distributed transaction or efficacy claim.
"""
from contextlib import contextmanager
from datetime import datetime, timezone
from functools import wraps
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
from threading import RLock
from uuid import uuid4

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

NOW = datetime(2026, 12, 9, 12, tzinfo=timezone.utc)
TARGET = {"workspace_id": "urn:demo:workspace:1", "project_id": "urn:demo:project:1", "app_id": "urn:demo:app:1"}
TARGET_B = {**TARGET, "project_id": "urn:demo:project:2", "app_id": "urn:demo:app:2"}
ENV = {"model": "scripted-runtime-v1", "tool_contract": "tiny-schema-v1"}
POLICY, SOURCE = "urn:demo:policy:derived-use", "urn:demo:source:tiny-query"
TOOL, CAP = "urn:demo:tool:query", "urn:kp:capability:inspect-contract:1"
PROFILE = "urn:kp:context-profile:structured-query:1"
METHOD = {"name": "scripted-contract-recovery-demo", "version": "1"}
ATTRS = {"task.family": "structured_data_query", "schema.contract_status": "stale", "schema.contract_mode": "dynamic"}
MAX_LESSONS, MAX_CONTEXT_BYTES = 4, 8192
SCHEMAS = Path(__file__).resolve().parents[1] / "baseline" / "schema"
_schemas = {name: json.loads((SCHEMAS / file).read_text())
            for name, file in {"core": "klip.schema.json", "submission": "producer-submission.schema.json"}.items()}
_registry = Registry().with_resources((value["$id"], Resource.from_contents(value)) for value in _schemas.values())
VALIDATORS = {name: Draft202012Validator(value, registry=_registry, format_checker=FormatChecker()) for name, value in _schemas.items()}


class ProtocolError(Exception):
    def __init__(self, reason, status_code=422):
        self.reason, self.status_code, self.detail = reason, status_code, reason
        self.code = reason
        super().__init__(reason)


LessonError = ProtocolError


def canonical(value):
    try:
        return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise ProtocolError("invalid_json_value") from exc


def digest(value):
    return sha256(canonical(value).encode()).hexdigest()


def uid(kind):
    return "urn:minimal:" + kind + ":" + uuid4().hex


def validate(value, schema="core"):
    errors = list(VALIDATORS[schema].iter_errors(value))
    if errors:
        raise ProtocolError("schema_invalid: " + errors[0].message[:180])
    canonical(value)


def parse(raw):
    def pairs(items):
        obj = {}
        for key, value in items:
            if key in obj:
                raise ProtocolError("duplicate_json_key")
            obj[key] = value
        return obj
    try:
        value = json.loads(raw, object_pairs_hook=pairs, parse_constant=lambda _: (_ for _ in ()).throw(ProtocolError("nonfinite_json")))
        canonical(value)
        return value
    except (ValueError, TypeError, UnicodeError) as exc:
        raise ProtocolError("malformed_json") from exc


def serialized_runtime(method):
    """Keep committed clear and subsequent work in one local runtime boundary."""
    @wraps(method)
    def call(self, *args, **kwargs):
        with self.lock:
            return method(self, *args, **kwargs)
    return call


class DemoPolicy:
    """Explicit host fixture: never accept principal or tool grants from lessons."""
    def __init__(self):
        self.roles = {"producer": "produce", "reviewer": "review", "reviewer_a": "review", "reviewer_b": "review",
                      "runtime": "runtime", "other": "runtime", "runtime_b": "runtime"}
        self.allowed_targets = {actor: [TARGET, TARGET_B] for actor in ("producer", "reviewer")}
        self.allowed_targets.update({actor: [TARGET] for actor in ("reviewer_a", "runtime", "other")})
        self.allowed_targets.update({actor: [TARGET_B] for actor in ("reviewer_b", "runtime_b")})
        self.blocked_refs, self.retrieval_unavailable = set(), False
        self.tools_allowed = {"runtime": True, "runtime_b": True, "other": False}
        self.dependencies = {TOOL: "1"}

    def require(self, actor, role):
        if self.roles.get(actor) != role:
            raise ProtocolError("principal_role_denied", 403)

    def authorize(self, actor, target, policy, refs):
        return (actor in self.roles and target in self.allowed_targets.get(actor, []) and policy == POLICY
                and not self.blocked_refs.intersection(refs))


class LessonsService:
    """One lifecycle owner. Every write is an explicit SQLite transaction."""
    def __init__(self, path, policy=None):
        self.policy, self.lock, self.faults = policy or DemoPolicy(), RLock(), {}
        self.db = sqlite3.connect(str(path), isolation_level=None, timeout=10, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
            PRAGMA foreign_keys=ON;
            PRAGMA journal_mode=WAL;
            CREATE TABLE IF NOT EXISTS records(
                id TEXT PRIMARY KEY, kind TEXT NOT NULL, body TEXT NOT NULL,
                digest TEXT NOT NULL, valid INTEGER NOT NULL DEFAULT 1 CHECK(valid IN (0,1)));
            CREATE TRIGGER IF NOT EXISTS immutable_record BEFORE UPDATE OF id,kind,body,digest ON records
                BEGIN SELECT RAISE(ABORT, 'immutable record'); END;
            CREATE TABLE IF NOT EXISTS runs(
                id TEXT PRIMARY KEY, owner TEXT NOT NULL, source_run_id TEXT NOT NULL REFERENCES records(id),
                target TEXT NOT NULL, step INTEGER NOT NULL DEFAULT 0 CHECK(step>=0), context TEXT NOT NULL,
                slot_text TEXT NOT NULL DEFAULT '', delivery_id TEXT, injection_id TEXT);
            CREATE TABLE IF NOT EXISTS adoptions(
                target TEXT NOT NULL, lesson_id TEXT NOT NULL, revision_id TEXT NOT NULL REFERENCES records(id),
                assessment_id TEXT NOT NULL REFERENCES records(id), binding_id TEXT NOT NULL REFERENCES records(id),
                generation INTEGER NOT NULL CHECK(generation>0), PRIMARY KEY(target, lesson_id));
            CREATE TABLE IF NOT EXISTS receipts(
                id TEXT PRIMARY KEY, kind TEXT NOT NULL, owner TEXT NOT NULL,
                run_id TEXT REFERENCES runs(id), request_digest TEXT NOT NULL, body TEXT NOT NULL);
            CREATE TRIGGER IF NOT EXISTS immutable_receipt BEFORE UPDATE ON receipts
                BEGIN SELECT RAISE(ABORT, 'immutable receipt'); END;
        """)
        with self._tx("init"):
            self._put(SOURCE, "source", {"source_id": SOURCE, "version": "1"})

    def close(self):
        self.db.close()

    def set_fault(self, operation, when):
        if operation not in ("ingest", "adopt") or when not in ("before_commit", "after_commit"):
            raise ValueError("Only ingest/adopt before_commit/after_commit are supported")
        self.faults[operation] = when

    @contextmanager
    def _tx(self, operation):
        with self.lock:
            self.db.execute("BEGIN IMMEDIATE")
            try:
                yield
                fault = self.faults.pop(operation, None)
                if fault == "before_commit":
                    raise ProtocolError("injected_before_commit", 503)
                self.db.execute("COMMIT")
            except Exception:
                if self.db.in_transaction:
                    self.db.execute("ROLLBACK")
                raise
            if fault == "after_commit":
                raise ProtocolError("injected_after_commit_reply_lost", 503)

    def _put(self, rid, kind, body):
        old = self.db.execute("SELECT kind,digest FROM records WHERE id=?", (rid,)).fetchone()
        if old and (old["kind"] != kind or old["digest"] != digest(body)):
            raise ProtocolError("immutable_identity_conflict", 409)
        if not old:
            self.db.execute("INSERT INTO records(id,kind,body,digest) VALUES(?,?,?,?)", (rid, kind, canonical(body), digest(body)))

    def _record(self, rid, kind=None, valid=False):
        row = self.db.execute("SELECT * FROM records WHERE id=?", (rid,)).fetchone()
        if not row or (kind and row["kind"] != kind) or (valid and not row["valid"]):
            raise ProtocolError("missing_or_invalid_" + (kind or "record"))
        return json.loads(row["body"])

    def _receipt(self, rid, kind=None):
        row = self.db.execute("SELECT * FROM receipts WHERE id=?", (rid,)).fetchone()
        if not row or (kind and row["kind"] != kind):
            raise ProtocolError("unknown_internal_receipt")
        return row, json.loads(row["body"])

    def _save_receipt(self, rid, kind, actor, run_id, body, request=None):
        self.db.execute("INSERT INTO receipts VALUES(?,?,?,?,?,?)", (rid, kind, actor, run_id, digest(body if request is None else request), canonical(body)))

    def _owned(self, actor, run_id):
        self.policy.require(actor, "runtime")
        row = self.db.execute("SELECT * FROM runs WHERE id=?", (run_id,)).fetchone()
        if not row or row["owner"] != actor:
            raise ProtocolError("run_owner_denied", 403)
        return dict(row)

    def _clear(self, actor, run_id):
        with self._tx("clear"):
            run = self._owned(actor, run_id)
            self.db.execute("UPDATE runs SET slot_text='',delivery_id=NULL,injection_id=NULL WHERE id=?", (run_id,))
        return run

    @staticmethod
    def _trace(trace):
        row = {"net_total": 100}
        expected = [{"action": "query", "field": "invoice_total", "status": "failure", "error": "'invoice_total'"},
                    {"action": "inspect", "status": "success", "fields": ["net_total"]},
                    {"action": "query", "field": "net_total", "status": "success", "value": 100}]
        if trace is None:
            trace = []
            try:
                row["invoice_total"]
            except KeyError as exc:
                trace.append({"action": "query", "field": "invoice_total", "status": "failure", "error": str(exc)})
            trace += [{"action": "inspect", "status": "success", "fields": sorted(row)},
                      {"action": "query", "field": "net_total", "status": "success", "value": row["net_total"]}]
        if canonical(trace) != canonical(expected):
            raise ProtocolError("unsupported_trace_shape_or_unverified_toy_result")
        return trace

    def _head(self, target, lesson_id):
        for row in self.db.execute("SELECT body FROM records WHERE kind='lesson' ORDER BY rowid DESC"):
            lesson = json.loads(row[0])
            if lesson["lesson_id"] == lesson_id and self._record(lesson["origin"]["run_id"], "producer_run")["target"] == target:
                return lesson["revision_id"]
        return None

    def produce(self, actor="producer", *, trace=None, target=None, owner="runtime", lesson_id="urn:demo:lesson:inspect-contract"):
        self.policy.require(actor, "produce")
        if type(lesson_id) is not str or not lesson_id.startswith("urn:demo:lesson:") or not lesson_id.removeprefix("urn:demo:lesson:"):
            raise ProtocolError("unsupported_lesson_identity_namespace", 501)
        capture = "local_tool" if trace is None else "host_fixture"
        target, trace = target or TARGET, self._trace(trace)
        if not self.policy.authorize(actor, target, POLICY, [SOURCE]) or not self.policy.authorize(owner, target, POLICY, []):
            raise ProtocolError("target_denied", 403)
        self.policy.require(owner, "runtime")
        sr, run_id, eid, rid = uid("source-run"), uid("run"), uid("evidence"), uid("revision")
        with self._tx("produce"):
            self._record(SOURCE, "source", valid=True)
            base = self._head(target, lesson_id)
            lesson = {"protocol_version": "0.1", "type": "LessonRevision", "lesson_id": lesson_id,
                      "revision_id": rid, "created_at": NOW.isoformat(), "title": "Inspect a stale query contract", "content_language": "en",
                      "kind": "procedure", "statement": "A stale field query failed in the local trace.",
                      "recommendation": "If the dynamic contract is stale, inspect it before querying; the observed current field was net_total.",
                      "limitations": ["Single toy trace; no general task improvement is established.", "Never override a pinned contract."],
                      "targets": ["tool", "knowledge"], "consumption": {"modes": ["executor_guidance"], "triggers": ["before_tool"]},
                      "origin": {"producer_id": "urn:demo:producer:template", "run_id": sr, "task_id": uid("source-task"), "project_id": target["project_id"], "method": METHOD},
                      "applicability": {"profile": PROFILE, "requires": [{"field": "task.family", "op": "eq", "value": "structured_data_query"},
                           {"field": "schema.contract_status", "op": "eq", "value": "stale"}],
                           "excludes": [{"field": "schema.contract_mode", "op": "eq", "value": "pinned"}], "required_capabilities": [CAP]},
                      "dependencies": [{"id": TOOL, "version": "1", "purpose": "validity"}], "source_refs": [SOURCE], "evidence_refs": [eid],
                      "policy_ref": POLICY, "required_extensions": [], "extensions": {}}
            output = {"output_id": uid("output"), "kind": "lesson", "intent": "revise" if base else "create", "record": lesson,
                      "artifact_refs": [], "evidence_refs": [{"id": eid, "version": "1"}]}
            if base:
                lesson["previous_revision"], output["base_revision_id"] = base, base
            submission = {"submission_version": "0.1", "type": "ProducerSubmission", "submission_id": uid("submission"),
                          "adapter": {"id": "urn:demo:adapter:trace-reflection", "version": "1"},
                          "producer_run": {"run_id": sr, "attempt_id": sr + ":attempt:1", "method": METHOD, "input_manifest_ref": {"id": eid, "version": "1"}},
                          "batch_sequence": 0, "final": True, "outputs": [output], "reported_results": []}
            validate(lesson)
            validate(submission, "submission")
            self._put(eid, "trace", {"version": "1", "run_id": sr, "trace": trace, "capture": capture})
            self._put(sr, "producer_run", {"actor": actor, "target": target, "expected_submission": submission, "consumer_run_id": run_id})
            context = {"profile": PROFILE, "attributes": ATTRS, "capabilities": [CAP]}
            self.db.execute("INSERT INTO runs(id,owner,source_run_id,target,context) VALUES(?,?,?,?,?)", (run_id, owner, sr, canonical(target), canonical(context)))
        return {"run_id": run_id, "source_run_id": sr, "evidence_id": eid, "trace": trace, "submission": submission}

    @staticmethod
    def _supported(lesson, output):
        if lesson.get("required_extensions") or lesson.get("extensions") or output.get("artifact_refs"):
            raise ProtocolError("unsupported_extension_or_artifact_profile", 501)
        if lesson["consumption"] != {"modes": ["executor_guidance"], "triggers": ["before_tool"]} or lesson["applicability"]["profile"] != PROFILE:
            raise ProtocolError("unsupported_consumption_or_context_profile", 501)

    def ingest(self, actor, raw):
        self.policy.require(actor, "produce")
        submission = parse(raw)
        validate(submission, "submission")
        if len(submission["outputs"]) != 1 or submission["outputs"][0]["kind"] != "lesson" or submission["reported_results"]:
            raise ProtocolError("unsupported_producer_artifact_profile", 501)
        output = submission["outputs"][0]
        lesson, sid = output["record"], submission["submission_id"]
        validate(lesson)
        self._supported(lesson, output)
        request_hash = sha256(raw if isinstance(raw, bytes) else raw.encode()).hexdigest()
        with self._tx("ingest"):
            source = self._record(submission["producer_run"]["run_id"], "producer_run", valid=True)
            refs = lesson["source_refs"] + lesson["evidence_refs"]
            if source["actor"] != actor or not self.policy.authorize(actor, source["target"], lesson["policy_ref"], refs):
                raise ProtocolError("producer_provenance_denied", 403)
            for ref in refs:
                self._record(ref, valid=True)
            old = self.db.execute("SELECT * FROM receipts WHERE id=?", (sid,)).fetchone()
            if old:
                if old["owner"] != actor or old["request_digest"] != request_hash:
                    raise ProtocolError("submission_replay_conflict", 409)
                return json.loads(old["body"])
            if canonical(submission) != canonical(source["expected_submission"]):
                raise ProtocolError("submission_does_not_match_registered_capture")
            head = self._head(source["target"], lesson["lesson_id"])
            if output.get("base_revision_id") != head:
                raise ProtocolError("producer_head_conflict", 409)
            self._put(lesson["revision_id"], "lesson", lesson)
            result = {"submission_id": sid, "outputs": [{"output_id": output["output_id"], "kind": "lesson", "revision_id": lesson["revision_id"]}]}
            self.db.execute("INSERT INTO receipts VALUES(?,?,?,?,?,?)", (sid, "submission", actor, source["consumer_run_id"], request_hash, canonical(result)))
        return result

    def _authority(self, actor, lesson, target):
        refs = [lesson["revision_id"]] + lesson["source_refs"] + lesson["evidence_refs"]
        if not self.policy.authorize(actor, target, lesson["policy_ref"], refs):
            raise ProtocolError("derived_use_denied", 403)
        for ref in refs:
            self._record(ref, valid=True)
        for dep in lesson["dependencies"]:
            if self.policy.dependencies.get(dep["id"]) != dep["version"]:
                raise ProtocolError("dependency_version_mismatch")

    def adopt(self, actor, revision_id, expected_slot_generation, *, target=None, operation_id=None):
        self.policy.require(actor, "review")
        if type(expected_slot_generation) is not int or expected_slot_generation < 0:
            raise ProtocolError("invalid_generation")
        request = {"revision_id": revision_id, "expected": expected_slot_generation, "target": target or TARGET}
        target, op_id = request["target"], ("adopt:" + actor + ":" + operation_id) if operation_id else None
        with self._tx("adopt"):
            lesson = self._record(revision_id, "lesson", valid=True)
            source = self._record(lesson["origin"]["run_id"], "producer_run", valid=True)
            if source["actor"] == actor:
                raise ProtocolError("independent_reviewer_required", 403)
            self._authority(actor, lesson, target)
            if op_id:
                old = self.db.execute("SELECT * FROM receipts WHERE id=?", (op_id,)).fetchone()
                if old:
                    if old["request_digest"] != digest(request):
                        raise ProtocolError("adopt_replay_conflict", 409)
                    return json.loads(old["body"])
            slot = self.db.execute("SELECT * FROM adoptions WHERE target=? AND lesson_id=?", (canonical(target), lesson["lesson_id"])).fetchone()
            if expected_slot_generation != (slot["generation"] if slot else 0):
                raise ProtocolError("adoption_cas_conflict", 409)
            if canonical(lesson) != canonical(source["expected_submission"]["outputs"][0]["record"]):
                raise ProtocolError("unsupported_evaluator_subject", 501)
            checks = []
            for status, mode, expected in (("stale", "dynamic", None), ("current", "dynamic", "inapplicable_context"), ("stale", "pinned", "inapplicable_context")):
                context = {"profile": PROFILE, "attributes": {**ATTRS, "schema.contract_status": status, "schema.contract_mode": mode}, "capabilities": [CAP]}
                actual = self._context_reason({"context": canonical(context)})
                checks.append({"attributes": context["attributes"], "expected": expected, "actual": actual, "passed": actual == expected})
            if not all(check["passed"] for check in checks):
                raise ProtocolError("template_contract_checks_failed")
            aid, bid, generation = uid("assessment"), uid("binding"), expected_slot_generation + 1
            evaluation_id = uid("evaluation-evidence")
            self._put(evaluation_id, "assessment_evidence", {"revision_id": revision_id, "target": target, "checks": checks})
            assessment = {"protocol_version": "0.1", "type": "Assessment", "assessment_id": aid, "revision_id": revision_id,
                          "created_at": NOW.isoformat(), "assessor_id": "urn:demo:assessor:template-check", "assessor_version": "1",
                          "kind": "deterministic_test", "basis": "observational", "result": "supports", "target": target, "environment": ENV,
                          "evidence_refs": [*lesson["evidence_refs"], evaluation_id], "metrics": [{"name": "template_contract_checks", "value": len(checks), "unit": "checks"}]}
            binding = {"protocol_version": "0.1", "type": "AdoptionBinding", "binding_id": bid, "revision_id": revision_id, "target": target,
                       "environment": ENV, "generation": generation, "decision": "approved", "serving_state": "active", "assessment_refs": [aid], "policy_ref": POLICY}
            validate(assessment)
            validate(binding)
            self._put(aid, "assessment", assessment)
            self._put(bid, "binding", binding)
            self.db.execute("INSERT INTO adoptions VALUES(?,?,?,?,?,?) ON CONFLICT(target,lesson_id) DO UPDATE SET revision_id=excluded.revision_id,assessment_id=excluded.assessment_id,binding_id=excluded.binding_id,generation=excluded.generation",
                            (canonical(target), lesson["lesson_id"], revision_id, aid, bid, generation))
            result = {"assessment": assessment, "binding": binding, "slot_generation": generation}
            if op_id:
                self._save_receipt(op_id, "adopt", actor, None, result, request)
        return result

    @serialized_runtime
    def set_context(self, actor, run_id, *, attributes=None, profile=None, capabilities=None):
        self._clear(actor, run_id)
        with self._tx("context"):
            run = self._owned(actor, run_id)
            context = json.loads(run["context"])
            if attributes is not None:
                context["attributes"] = attributes
            if profile is not None:
                context["profile"] = profile
            if capabilities is not None:
                context["capabilities"] = capabilities
            canonical(context)
            self.db.execute("UPDATE runs SET context=? WHERE id=?", (canonical(context), run_id))

    def _context_reason(self, run):
        context = json.loads(run["context"])
        attrs, caps = context["attributes"], context["capabilities"]
        if context["profile"] != PROFILE:
            return "unknown_context_profile"
        if not isinstance(attrs, dict) or set(attrs) != set(ATTRS) or any(type(v) is not str for v in attrs.values()):
            return "unknown_context_attributes"
        if not isinstance(caps, list) or any(type(c) is not str for c in caps):
            return "unknown_capabilities"
        if CAP not in caps:
            return "unknown_required_capability"
        if attrs != ATTRS:
            return "inapplicable_context"
        return None

    def _eligible(self, actor, run, adoption):
        lesson = self._record(adoption["revision_id"], "lesson", valid=True)
        target = json.loads(run["target"])
        self._authority(actor, lesson, target)
        assessment = self._record(adoption["assessment_id"], "assessment", valid=True)
        if not self.policy.authorize(actor, target, POLICY, [adoption["assessment_id"]]):
            raise ProtocolError("assessment_use_denied", 403)
        if assessment["revision_id"] != lesson["revision_id"] or assessment["target"] != target or assessment["environment"] != ENV:
            raise ProtocolError("assessment_scope_mismatch")
        for ref in assessment["evidence_refs"]:
            self._record(ref, valid=True)
        if not self.policy.authorize(actor, target, POLICY, assessment["evidence_refs"]):
            raise ProtocolError("assessment_evidence_use_denied", 403)
        return lesson

    def _emit(self, actor, run, delivery):
        iid = uid("injection")
        refs = [{"revision_id": r["revision_id"], "binding_id": r["binding_id"]} for r in delivery["items"]]
        injection = {"injection_id": iid, "principal_id": actor, "run_id": run["id"], "packet_id": delivery["packet_id"],
                     "step_id": run["id"] + ":step:" + str(run["step"]), "step": run["step"], "target": json.loads(run["target"]),
                     "lesson_refs": refs, "slot_sha256": sha256(delivery["text"].encode()).hexdigest()}
        self.db.execute("UPDATE runs SET slot_text=?,delivery_id=?,injection_id=? WHERE id=?", (delivery["text"], delivery["packet_id"], iid, run["id"]))
        self._save_receipt(iid, "injection", actor, run["id"], injection)
        exposure = {"protocol_version": "0.1", "type": "UsageEvent", "event_id": iid + ":exposed", "source": "urn:demo:runtime:" + actor,
                    "occurred_at": NOW.isoformat(), "run_id": run["id"], "target": injection["target"], "stage": "exposed",
                    "selection_set_id": delivery["packet_id"], "observation_basis": "Local SQLite advisory slot written; no model invocation or causal benefit claim.", "lesson_refs": refs}
        validate(exposure)
        self._put(exposure["event_id"], "usage", exposure)
        return {"status": "injected", "packet_id": delivery["packet_id"], "injection_id": iid, "revision_ids": [r["revision_id"] for r in refs], "text": delivery["text"]}

    @staticmethod
    def _empty(reason):
        return {"status": "empty", "packet_id": None, "injection_id": None, "revision_ids": [], "text": "", "reason": reason}

    @serialized_runtime
    def refresh(self, actor, run_id):
        self._clear(actor, run_id)
        with self._tx("refresh"):
            run = self._owned(actor, run_id)
            if self.policy.retrieval_unavailable:
                raise ProtocolError("retrieval_unavailable", 503)
            reason = self._context_reason(run)
            if reason:
                return self._empty(reason)
            items, texts, reason = [], [], "no_adoption"
            for adoption in self.db.execute("SELECT * FROM adoptions WHERE target=? ORDER BY lesson_id", (run["target"],)).fetchall():
                if len(items) >= MAX_LESSONS:
                    break
                try:
                    lesson = self._eligible(actor, run, adoption)
                except ProtocolError as exc:
                    reason = exc.reason
                    continue
                text = "Advisory lesson: " + lesson["recommendation"] + " Limitations: " + " ".join(lesson["limitations"])
                if len("\n".join([*texts, text]).encode()) > MAX_CONTEXT_BYTES:
                    reason = "local_context_byte_limit"
                    continue
                items.append({"revision_id": lesson["revision_id"], "binding_id": adoption["binding_id"], "generation": adoption["generation"]})
                texts.append(text)
            if not items:
                return self._empty(reason)
            delivery = {"packet_id": uid("delivery"), "owner": actor, "run_id": run_id, "step": run["step"], "target": json.loads(run["target"]),
                        "context_digest": sha256(run["context"].encode()).hexdigest(), "items": items, "text": "\n".join(texts)}
            self._save_receipt(delivery["packet_id"], "delivery", actor, run_id, delivery)
            return self._emit(actor, run, delivery)

    def _cached(self, actor, run, packet_id):
        if self.policy.retrieval_unavailable:
            raise ProtocolError("retrieval_unavailable", 503)
        receipt, delivery = self._receipt(packet_id, "delivery")
        if len(delivery["items"]) > MAX_LESSONS or len(delivery["text"].encode()) > MAX_CONTEXT_BYTES:
            raise ProtocolError("local_context_budget_exceeded")
        if receipt["owner"] != actor or receipt["run_id"] != run["id"] or delivery["step"] != run["step"]:
            raise ProtocolError("receipt_owner_run_step_mismatch", 403)
        if delivery["context_digest"] != sha256(run["context"].encode()).hexdigest() or self._context_reason(run):
            raise ProtocolError("receipt_context_mismatch")
        for item in delivery["items"]:
            lesson = self._record(item["revision_id"], "lesson", valid=True)
            adoption = self.db.execute("SELECT * FROM adoptions WHERE target=? AND lesson_id=?", (run["target"], lesson["lesson_id"])).fetchone()
            if not adoption or adoption["binding_id"] != item["binding_id"] or adoption["generation"] != item["generation"]:
                raise ProtocolError("receipt_adoption_superseded")
            self._eligible(actor, run, adoption)
        return delivery

    @serialized_runtime
    def consume_cached(self, actor, run_id, packet_id):
        self._clear(actor, run_id)
        with self._tx("consume"):
            run = self._owned(actor, run_id)
            try:
                delivery = self._cached(actor, run, packet_id)
            except ProtocolError as exc:
                if exc.status_code == 503:
                    raise
                return self._empty(exc.reason)
            return self._emit(actor, run, delivery)

    @serialized_runtime
    def advance(self, actor, run_id):
        self._clear(actor, run_id)
        with self._tx("advance"):
            self._owned(actor, run_id)
            self.db.execute("UPDATE runs SET step=step+1 WHERE id=?", (run_id,))
        return self.runtime_slot(run_id)

    def retract(self, actor, kind, ref):
        self.policy.require(actor, "review")
        wanted = {"source": ("source",), "evidence": ("trace", "assessment_evidence"), "assessment": ("assessment",)}.get(kind)
        if wanted is None:
            raise ProtocolError("unsupported_retraction_kind", 501)
        with self._tx("retract"):
            record = self._record(ref)
            actual = self.db.execute("SELECT kind FROM records WHERE id=?", (ref,)).fetchone()[0]
            if actual not in wanted:
                raise ProtocolError("wrong_retraction_record_kind")
            if actual == "source":
                if actor != "reviewer":
                    raise ProtocolError("global_source_authority_denied", 403)
            else:
                target = record["target"] if "target" in record else self._record(record["run_id"], "producer_run")["target"]
                if target not in self.policy.allowed_targets.get(actor, []):
                    raise ProtocolError("retraction_target_denied", 403)
            self.db.execute("UPDATE records SET valid=0 WHERE id=?", (ref,))
        return {"ref": ref, "valid": False}

    @serialized_runtime
    def tool_action(self, actor, run_id, action, field_name=None):
        old = self._clear(actor, run_id)
        with self._tx("tool"):
            run = self._owned(actor, run_id)
            if not self.policy.tools_allowed.get(actor, False):
                raise ProtocolError("independent_tool_grant_denied", 403)
            if action not in ("inspect", "query") or (action == "query" and type(field_name) is not str):
                raise ProtocolError("unsupported_tool_action")
            injection = self._empty("baseline_without_lesson")
            if old["delivery_id"]:
                try:
                    delivery = self._cached(actor, run, old["delivery_id"])
                except ProtocolError as exc:
                    injection = self._empty(exc.reason)
                else:
                    injection = self._emit(actor, run, delivery)
            row, result = {"net_total": 100}, {"status": "success"}
            try:
                result["fields" if action == "inspect" else "value"] = sorted(row) if action == "inspect" else row[field_name]
            except KeyError as exc:
                result = {"status": "failure", "error": str(exc)}
            eid = uid("tool-outcome")
            observation = {"evidence_ref": eid, "actor": actor, "run_id": run_id, "step": run["step"], "step_id": run_id + ":step:" + str(run["step"]),
                           "target": json.loads(run["target"]), "action": action, "field_name": field_name, "result": result,
                           "injection_id": injection["injection_id"], "packet_id": injection["packet_id"]}
            self._put(eid, "tool_outcome", observation)
        return observation

    def usage(self, actor, body):
        self.policy.require(actor, "runtime")
        if set(body) != {"injection_id", "event"}:
            raise ProtocolError("invalid_usage_envelope")
        event, iid = body["event"], body["injection_id"]
        validate(event)
        if event["type"] != "UsageEvent":
            raise ProtocolError("usage_event_type_required")
        with self._tx("usage"):
            receipt, injection = self._receipt(iid, "injection")
            self._owned(actor, event["run_id"])
            expected = {"event_id": iid + ":outcome", "source": "urn:demo:runtime:" + actor, "run_id": injection["run_id"],
                        "target": injection["target"], "stage": "outcome", "selection_set_id": injection["packet_id"], "lesson_refs": injection["lesson_refs"]}
            if receipt["owner"] != actor or any(canonical(event[k]) != canonical(v) for k, v in expected.items()):
                raise ProtocolError("usage_receipt_binding_mismatch", 403)
            observations = [self._record(ref, "tool_outcome") for ref in event["outcome"]["evidence_refs"]]
            for observed in observations:
                if any(observed[k] != injection[k] for k in ("run_id", "step", "packet_id", "injection_id", "target")) or observed["actor"] != actor:
                    raise ProtocolError("tool_evidence_receipt_mismatch", 403)
            results = {o["result"]["status"] for o in observations}
            observed_result = next(iter(results)) if len(results) == 1 else "partial"
            if event["outcome"]["result"] != observed_result:
                raise ProtocolError("client_result_disagrees_with_observed_tool")
            self._put(event["event_id"], "usage", event)
        return {"accepted": True, "event_id": event["event_id"]}

    # Introspection is for local verification only; not a raw-evidence API.
    def get_revision(self, rid):
        return self._record(rid, "lesson")

    def get_injection(self, iid):
        return self._receipt(iid, "injection")[1]

    def get_delivery(self, pid):
        return self._receipt(pid, "delivery")[1]

    def runtime_slot(self, run_id):
        row = self.db.execute("SELECT slot_text,delivery_id,injection_id,step FROM runs WHERE id=?", (run_id,)).fetchone()
        if not row:
            raise ProtocolError("unknown_run")
        return {"text": row[0], "packet_id": row[1], "injection_id": row[2], "step": row[3]}

    def counts(self):
        result = {r[0]: r[1] for r in self.db.execute("SELECT kind,count(*) FROM records GROUP BY kind")}
        result.update({"receipt_" + r[0]: r[1] for r in self.db.execute("SELECT kind,count(*) FROM receipts GROUP BY kind")})
        result["runs"] = self.db.execute("SELECT count(*) FROM runs").fetchone()[0]
        result["adoptions"] = self.db.execute("SELECT count(*) FROM adoptions").fetchone()[0]
        result.update({"revisions": result.get("lesson", 0), "assessments": result.get("assessment", 0),
                       "events": result.get("usage", 0), "observations": result.get("tool_outcome", 0)})
        return result

    def state_snapshot(self):
        return {table: [dict(r) for r in self.db.execute("SELECT * FROM " + table + " ORDER BY rowid")]
                for table in ("records", "runs", "adoptions", "receipts")}
