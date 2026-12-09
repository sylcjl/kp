"""Producer admission reference: in-memory, single-threaded, no LLM or external calls.

RunManifest MUST be constructed by the authenticated server after authorizing the
publisher's delegation to this producer. Never construct it from the request body.
Artifact/report snapshots establish what upstream submitted, not causal validity.
No AdoptionBinding, Assessment, artifact installation, or serving activation occurs.
Production requires database transactions, durable replay receipts and run fencing.
"""
from copy import deepcopy
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
import json
from uuid import uuid4
from jsonschema import Draft202012Validator
from referencing import Registry, Resource
from klip import ROOT, SCHEMA, CHECKER, ProtocolError, _unique_keys, validate_record, strict_json_equal

SUBMISSION_SCHEMA = json.loads((ROOT/"schema/producer-submission.schema.json").read_text())
REGISTRY = Registry().with_resource(SCHEMA["$id"],Resource.from_contents(SCHEMA))
VALIDATOR = Draft202012Validator(SUBMISSION_SCHEMA,registry=REGISTRY,format_checker=CHECKER)
PROVENANCE = "urn:kp:extension:artifact-provenance:0.1"
PROVENANCE_SCHEMA = json.loads((ROOT/"schema/producer-provenance.schema.json").read_text())
PROVENANCE_VALIDATOR = Draft202012Validator(PROVENANCE_SCHEMA,format_checker=CHECKER)


@dataclass(frozen=True)
class RunManifest:
    """Authenticated server snapshot. Dicts are copied at admission, not client claims."""
    publisher_id: str
    producer_id: str
    target: dict
    run_id: str
    attempt_id: str
    method: dict
    input_manifest_ref: dict
    origin: dict
    source_closure: frozenset
    evidence_closure: frozenset
    evidence_versions: dict
    policy_ref: str
    namespaces: dict
    allowed_adapters: frozenset
    artifact_snapshots: dict
    report_snapshots: dict
    can_submit: bool
    closed: bool = False


def validate_submission(value):
    _need(strict_json_equal(value,value),"Submission must contain only finite JSON values")
    errors = list(VALIDATOR.iter_errors(value))
    if errors:
        raise ProtocolError(errors[0].message)
    return value


def _need(condition,message):
    if not condition:
        raise ProtocolError(message)


def _ref(value):
    return (value["id"],value["version"])


def _evidence(refs,manifest):
    _need(all(manifest.evidence_versions.get(x["id"]) == x["version"] for x in refs),"Unknown or changed evidence version")


def _artifact(ref,manifest):
    snapshot = manifest.artifact_snapshots.get(_ref(ref))
    _need(snapshot is not None and strict_json_equal(snapshot["artifact_ref"],ref),"Unknown or changed artifact version")
    _need(manifest.source_closure.issubset(snapshot["source_refs"]),"Artifact source closure missing")
    _evidence(snapshot["evidence_refs"],manifest)
    return snapshot


def _provenance_payload(value):
    _need(strict_json_equal(value,value) and PROVENANCE_VALIDATOR.is_valid(value),"Invalid producer provenance extension")
    keys = [_ref(r["report_ref"]) for r in value["reports"]]
    _need(len(keys) == len(set(keys)),"Duplicate provenance report reference")
    return value


def _preserved_provenance(output,reports):
    record = output["record"]
    wrapper = {_ref(x) for x in output["artifact_refs"]}
    dependencies = {(d["id"],d["version"]) for d in record["dependencies"] if d["purpose"] == "artifact"}
    payload = record["extensions"].get(PROVENANCE)
    if payload is None:
        _need(not reports and wrapper == dependencies,"Producer artifact/report provenance missing from core")
        return
    _need(PROVENANCE in record["required_extensions"],"Producer provenance extension must be required")
    _provenance_payload(payload)
    linked = {_ref(x) for x in payload["artifact_refs"]}
    _need(linked.issubset(wrapper) and wrapper == dependencies|linked,"Artifact provenance differs from authorized wrapper")
    expected = {_ref(r["report_ref"]):{"report_ref":r["report_ref"],"subject":r["subject"]} for r in reports}
    actual = {_ref(r["report_ref"]):r for r in payload["reports"]}
    _need(actual.keys() == expected.keys() and all(strict_json_equal(actual[k],expected[k]) for k in expected),"Report provenance differs from submitted subjects")


def make_provenance_handler(*,fetch_artifact,fetch_report,authorize_metadata):
    """Resolver extension handler backed by trusted catalog callbacks, no I/O here.

    fetch_*(id,version) returns exact historical snapshot metadata or None.
    authorize_metadata(target,kind,versioned_ref) must check current derived-use AND
    metadata-read permission. No current=latest, truth, activation or install grant.
    Catalog immutability/byte authenticity is the provider's separate obligation.
    """
    def handler(payload,context):
        try:
            _provenance_payload(payload)
            for ref in payload["artifact_refs"]:
                snapshot = fetch_artifact(*_ref(ref))
                if snapshot is None:
                    return None
                if not strict_json_equal(snapshot.get("artifact_ref"),ref):
                    return False
                allowed = authorize_metadata(context["target"],"artifact",ref)
                if allowed is not True:
                    return False if allowed is False else None
            for descriptor in payload["reports"]:
                ref = descriptor["report_ref"]
                snapshot = fetch_report(*_ref(ref))
                if snapshot is None:
                    return None
                if not strict_json_equal(snapshot.get("report_ref"),ref) or not strict_json_equal(snapshot.get("subject"),descriptor["subject"]):
                    return False
                allowed = authorize_metadata(context["target"],"report",ref)
                if allowed is not True:
                    return False if allowed is False else None
            return True
        except ProtocolError:
            return False
        except Exception:
            return None
    return handler


def _authorize(callback,manifest,refs,*,target=None,policy_ref=None):
    try:
        result = callback(manifest.target if target is None else target,
                          manifest.policy_ref if policy_ref is None else policy_ref,sorted(refs))
    except Exception as exc:
        raise ProtocolError("Current admission authorization unavailable") from exc
    _need(result is True,"Current admission authorization denied")


class ProducerInbox:
    """Staged atomicity demonstration; not thread-safe or durable storage.

    Full snapshots only. Revision and proposal-head maps contain candidates only.
    Registered evidence identity is preserved; this class has no success counters.
    """
    def __init__(self):
        self.revisions, self.owners, self.heads = {}, {}, {}
        self.outputs, self.receipts, self.runs = {}, {}, {}
        self.evidence_pins = {}  # GLOBAL snapshot URI -> immutable version; persist in production.

    def ingest(self,payload,*,trusted_manifest,authorize,now=None):
        _need(isinstance(trusted_manifest,RunManifest),"Authenticated run manifest required")
        manifest = deepcopy(trusted_manifest)
        _need(manifest.can_submit is True,"Producer submission authority revoked")
        _need(manifest.origin.get("producer_id") == manifest.producer_id and manifest.origin.get("run_id") == manifest.run_id and strict_json_equal(manifest.origin.get("method"),manifest.method),"Incoherent trusted extraction manifest")
        _need(manifest.evidence_closure.issubset(manifest.evidence_versions),"Unknown manifest evidence closure")
        _need(isinstance(payload,bytes),"Submission must be exact UTF-8 bytes")
        value = json.loads(payload.decode("utf-8"),object_pairs_hook=_unique_keys,
                           parse_constant=lambda x:(_ for _ in ()).throw(ProtocolError("Non-finite JSON")))
        validate_submission(value)
        owner = (manifest.target["workspace_id"],manifest.producer_id)
        key = (*owner,value["submission_id"])
        digest = sha256(payload).hexdigest()
        if key in self.receipts:
            old = self.receipts[key]
            _need(old["digest"] == digest,"Submission identity/body conflict")
            _authorize(authorize,manifest,old["auth_refs"],target=old["target"],policy_ref=old["policy_ref"])
            return {**deepcopy(old["receipt"]),"replayed":True}
        run = value["producer_run"]
        _need(run["run_id"] == manifest.run_id and run["attempt_id"] == manifest.attempt_id,"Stale or unregistered run attempt")
        _need(strict_json_equal(run["method"],manifest.method) and strict_json_equal(run["input_manifest_ref"],manifest.input_manifest_ref),"Run method/input snapshot mismatch")
        _need(_ref(value["adapter"]) in manifest.allowed_adapters,"Unregistered adapter version")
        _need(value["submission_id"].startswith(manifest.namespaces["submission"]),"Submission namespace denied")
        stream = (*owner,manifest.run_id,manifest.attempt_id)
        state = self.runs.get(stream,{"next_sequence":0,"closed":False})
        _need(not manifest.closed and not state["closed"],"Producer run is closed")
        expected = state["next_sequence"]
        _need(value["batch_sequence"] == expected,"Sequence mismatch; expected "+str(expected))
        staged, staged_outputs, new_heads, mappings = {}, {}, dict(self.heads), []
        auth_refs = set(manifest.source_closure) | set(manifest.evidence_closure)
        seen_outputs, seen_lessons = set(),set()
        by_id = {}
        for output in value["outputs"]:
            oid = output["output_id"]
            _need(oid.startswith(manifest.namespaces["output"]),"Output namespace denied")
            _need(oid not in seen_outputs,"Duplicate output ID in batch")
            seen_outputs.add(oid)
            output_key = (*stream,oid)
            _need(output_key not in self.outputs,"Output identity already used; replay original submission")
            by_id[oid] = output
            if output["kind"] == "artifact":
                artifact = _artifact(output["artifact_ref"],manifest)
                _need(output["artifact_kind"] == artifact["artifact_kind"],"Artifact kind mismatch")
                _evidence(output["evidence_refs"],manifest)
                artifact_evidence = {x["id"] for x in artifact["evidence_refs"]}
                _need(artifact_evidence.issubset({x["id"] for x in output["evidence_refs"]}),"Artifact evidence closure missing")
                auth_refs.update(artifact["source_refs"])
                auth_refs.add(output["artifact_ref"]["id"])
                auth_refs.update(artifact_evidence)
                auth_refs.update(x["id"] for x in output["evidence_refs"])
                mappings.append({"output_id":oid,"kind":"artifact","artifact_ref":output["artifact_ref"],
                                 "reported_disposition":output["reported_disposition"],"admission":"reference_only"})
            else:
                record = validate_record(output["record"])
                lesson_id,revision = record["lesson_id"],record["revision_id"]
                _need(lesson_id.startswith(manifest.namespaces["lesson"]) and revision.startswith(manifest.namespaces["revision"]),"Lesson/revision namespace denied")
                _need(strict_json_equal(record["origin"],manifest.origin) and record["origin"]["producer_id"] == manifest.producer_id,"Extractor origin mismatch")
                _need(record["policy_ref"] == manifest.policy_ref,"Server-assigned policy mismatch")
                required_sources = set(manifest.source_closure)
                required_evidence = set(manifest.evidence_closure)
                artifact_versions = {_ref(ref) for ref in output["artifact_refs"]}
                for ref in output["artifact_refs"]:
                    artifact = _artifact(ref,manifest)
                    required_sources.update(artifact["source_refs"])
                    required_evidence.update(x["id"] for x in artifact["evidence_refs"])
                    auth_refs.add(ref["id"])
                _need(required_sources.issubset(record["source_refs"]),"Lesson source closure missing")
                _need(required_evidence.issubset(record["evidence_refs"]) and all(x in manifest.evidence_versions for x in record["evidence_refs"]),"Lesson evidence closure missing or unknown")
                _need({x["id"] for x in output["evidence_refs"]} == set(record["evidence_refs"]),"Lesson evidence reference mapping mismatch")
                _evidence(output["evidence_refs"],manifest)
                _need(all((d["id"],d["version"]) in artifact_versions for d in record["dependencies"] if d["purpose"] == "artifact"),"Required artifact version not supplied")
                related_reports = [r for r in value["reported_results"] if
                    (r["subject"]["kind"] == "lesson" and r["subject"]["output_id"] == oid) or
                    (r["subject"]["kind"] == "artifact" and _ref(r["subject"]["artifact_ref"]) in artifact_versions)]
                _preserved_provenance(output,related_reports)
                _need(lesson_id not in seen_lessons and revision not in staged,"Multiple snapshots for one lesson in batch")
                seen_lessons.add(lesson_id)
                head_key = (*owner,lesson_id)
                if output["intent"] == "create":
                    _need(head_key not in new_heads and "previous_revision" not in record,"Create has an existing lineage or predecessor")
                else:
                    base = output["base_revision_id"]
                    _need(new_heads.get(head_key) == base and record.get("previous_revision") == base,"Revision base/CAS mismatch")
                    _need(base in self.revisions and self.revisions[base]["lesson_id"] == lesson_id,"Revision base identity mismatch")
                if revision in self.revisions:
                    _need(self.owners[revision] == owner and strict_json_equal(self.revisions[revision],record),"Immutable revision identity conflict")
                    raise ProtocolError("Revision already registered; replay original submission")
                staged[revision] = deepcopy(record)
                new_heads[head_key] = revision
                auth_refs.update(record["source_refs"])
                auth_refs.update(record["evidence_refs"])
                mappings.append({"output_id":oid,"kind":"lesson","revision_id":revision,"admission":"candidate_only"})
            staged_outputs[output_key] = deepcopy(output)
        seen_reports, dispositions = set(),{}
        for report in value["reported_results"]:
            ref = _ref(report["report_ref"])
            _need(ref not in seen_reports,"Duplicate report reference")
            seen_reports.add(ref)
            _need(strict_json_equal(manifest.report_snapshots.get(ref),report),"Unknown or altered upstream report snapshot")
            subject = report["subject"]
            output = by_id.get(subject["output_id"])
            _need(output is not None and output["kind"] == subject["kind"],"Report output subject mismatch")
            if subject["kind"] == "lesson":
                _need(subject["revision_id"] == output["record"]["revision_id"],"Report revision subject mismatch")
            else:
                _need(strict_json_equal(subject["artifact_ref"],output["artifact_ref"]),"Report artifact subject mismatch")
                dispositions.setdefault(subject["output_id"],set()).add(report["status"])
            _evidence(report["evidence_refs"],manifest)
            auth_refs.add(report["report_ref"]["id"])
            auth_refs.update(x["id"] for x in report["evidence_refs"])
        for output in value["outputs"]:
            if output["kind"] == "artifact" and output["reported_disposition"] in {"adopted","rejected"}:
                required = "pass" if output["reported_disposition"] == "adopted" else "fail"
                _need(required in dispositions.get(output["output_id"],set()),"Artifact disposition lacks matching upstream report")
        evidence_pins = {evidence_id:version for evidence_id,version in manifest.evidence_versions.items() if evidence_id in auth_refs}
        for evidence_id,version in evidence_pins.items():
            _need(type(version) is str and bool(version),"Evidence snapshot version required")
            _need(evidence_id not in self.evidence_pins or self.evidence_pins[evidence_id] == version,"Immutable evidence snapshot version conflict; use a new snapshot URI")
        _authorize(authorize,manifest,auth_refs)
        at = now or datetime.now(timezone.utc)
        _need(at.tzinfo is not None,"Trusted server timestamp must be timezone-aware")
        receipt = {"receipt_id":"urn:uuid:"+str(uuid4()),"submission_id":value["submission_id"],
                   "received_at":at.isoformat(),"payload_sha256":digest,"workspace_id":owner[0],
                   "target":deepcopy(manifest.target),"policy_ref":manifest.policy_ref,
                   "publisher_id":manifest.publisher_id,"producer_id":manifest.producer_id,
                   "outputs":deepcopy(mappings),"lesson_count":len(staged),"artifact_count":sum(x["kind"]=="artifact" for x in mappings),
                   "outcome":"candidates_admitted" if staged else "no_lessons","replayed":False}
        # Nothing above mutates inbox state. These writes model ONE production transaction.
        self.revisions.update(staged)
        self.owners.update({revision:owner for revision in staged})
        self.heads = new_heads
        self.outputs.update(staged_outputs)
        self.runs[stream] = {"next_sequence":expected+1,"closed":value["final"]}
        self.evidence_pins.update(evidence_pins)
        self.receipts[key] = {"digest":digest,"auth_refs":frozenset(auth_refs),"target":deepcopy(manifest.target),
                              "policy_ref":manifest.policy_ref,"receipt":deepcopy(receipt)}
        return receipt
