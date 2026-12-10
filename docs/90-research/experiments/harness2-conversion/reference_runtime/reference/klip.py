"""KLIP draft 0.1 contract demonstration, NOT a production registry/security service.

No external calls. TrustedDecisionContext, authorization, dependency lookup, and
normalized runtime context MUST be supplied by authenticated server integrations.
The example adapters only translate synthetic input shapes; they are not SDKs.
"""
from copy import deepcopy
from dataclasses import dataclass
from datetime import datetime
from hashlib import sha256
import json
import math
from pathlib import Path
import re
from urllib.parse import urlsplit
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = json.loads((ROOT / "schema/klip.schema.json").read_text(encoding="utf-8"))
CHECKER = FormatChecker()


@CHECKER.checks("uri")
def absolute_uri(value):
    # Restricted ASCII absolute-URI identifier profile; no network resolution.
    if not isinstance(value, str):
        return True
    if not value.isascii() or not re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:.+$", value):
        return False
    if re.search(r"[\s<>\"{}|\\^`]", value) or re.search(r"%(?![0-9A-Fa-f]{2})", value):
        return False
    try:
        parsed = urlsplit(value)
        if parsed.scheme in ("http", "https"):
            return bool(parsed.hostname) and (parsed.port is None or 0 <= parsed.port <= 65535)
        return bool(parsed.path)
    except ValueError:
        return False


@CHECKER.checks("date-time")
def timestamp(value):
    if not isinstance(value, str):
        return True
    if not re.match(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2})$", value):
        return False
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).tzinfo is not None
    except ValueError:
        return False


VALIDATOR = Draft202012Validator(SCHEMA, format_checker=CHECKER)
PROFILE = "urn:kp:context-profile:structured-query:1"
PROFILE_FIELDS = {"task.family", "schema.contract_status", "schema.contract_mode", "task.tags"}
# Trial addition: an explicitly registered native signed-ledger context profile.
# It does not change the existing structured-query profile or the core schema.
PROFILE_FIELDS_BY_ID = {
    PROFILE: PROFILE_FIELDS,
    "urn:kp:context-profile:ledger-signed-sum:1": {
        "task.family", "ledger.amount_semantics", "ledger.has_mixed_signs", "harness.component"
    },
}
MATCH, NO_MATCH, UNKNOWN = "match", "no_match", "unknown"


class ProtocolError(ValueError):
    pass


def strict_json_equal(left, right):
    """Compare JSON structure without Python's True == 1 coercion.

    Object key order is irrelevant; array order matters. Finite int/float values
    use JSON number equality. Booleans are a different JSON type. Non-JSON values,
    non-string object keys and cycles are rejected. This is not a byte digest or
    cross-language canonicalization scheme.
    """
    active_left, active_right = set(), set()
    def compare(a, b):
        ta, tb = type(a), type(b)
        if ta in (int, float) and tb in (int, float):
            return ((ta is not float or math.isfinite(a)) and
                    (tb is not float or math.isfinite(b)) and a == b)
        if ta is not tb:
            return False
        if ta in (str, bool) or a is None:
            return a == b
        if ta not in (dict, list):
            return False
        if id(a) in active_left or id(b) in active_right:
            return False
        active_left.add(id(a))
        active_right.add(id(b))
        try:
            if ta is dict:
                return (all(type(k) is str for k in a) and all(type(k) is str for k in b)
                        and a.keys() == b.keys() and all(compare(a[k], b[k]) for k in a))
            return len(a) == len(b) and all(compare(x, y) for x, y in zip(a, b))
        finally:
            active_left.remove(id(a))
            active_right.remove(id(b))
    return compare(left, right)


def validate_record(record):
    if not strict_json_equal(record, record):
        raise ProtocolError("Record must contain only finite JSON values")
    errors = sorted(VALIDATOR.iter_errors(record), key=lambda x: str(list(x.path)))
    if errors:
        raise ProtocolError(errors[0].message)
    if record["type"] == "LessonRevision":
        if not set(record["required_extensions"]).issubset(record["extensions"]):
            raise ProtocolError("Required extension payload is missing")
        if record.get("previous_revision") == record["revision_id"]:
            raise ProtocolError("A revision cannot be its own predecessor")
    return record


def _unique_keys(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise ProtocolError("Duplicate JSON key: " + key)
        value[key] = item
    return value


def parse_payload(payload, expected_sha256=None):
    """Hash the exact UTF-8 payload bytes, including whitespace; no canonicalization.

    A digest checks integrity only, not truth, issuer identity, or authorization.
    """
    if not isinstance(payload, bytes):
        raise ProtocolError("Payload must be bytes")
    if expected_sha256 is not None and sha256(payload).hexdigest() != expected_sha256:
        raise ProtocolError("Payload digest mismatch")
    record = json.loads(payload.decode("utf-8"), object_pairs_hook=_unique_keys,
                        parse_constant=lambda x: (_ for _ in ()).throw(ProtocolError("Non-finite JSON number")))
    return validate_record(record)


def _scalar(value):
    return type(value) in (str, int, float, bool)


def _compatible(a, b):
    if type(a) is bool or type(b) is bool:
        return type(a) is type(b)
    if type(a) in (int, float) and type(b) in (int, float):
        return True
    return type(a) is type(b)


def predicate_result(predicate, attributes, allowed_fields=None):
    field, op, expected = predicate["field"], predicate["op"], predicate["value"]
    if field not in (PROFILE_FIELDS if allowed_fields is None else allowed_fields) or field not in attributes:
        return UNKNOWN
    actual = attributes[field]
    if op == "eq":
        if not _scalar(actual) or not _compatible(actual, expected):
            return UNKNOWN
        return MATCH if actual == expected else NO_MATCH
    if op == "in":
        if not _scalar(actual) or not any(_compatible(actual, x) for x in expected):
            return UNKNOWN
        return MATCH if any(_compatible(actual, x) and actual == x for x in expected) else NO_MATCH
    if op == "contains":
        if not isinstance(actual, list) or not all(_scalar(x) for x in actual):
            return UNKNOWN
        if actual and not any(_compatible(x, expected) for x in actual):
            return UNKNOWN
        return MATCH if any(_compatible(x, expected) and x == expected for x in actual) else NO_MATCH
    return UNKNOWN


def applicability_result(lesson, context):
    rule = lesson["applicability"]
    fields = PROFILE_FIELDS_BY_ID.get(rule["profile"])
    if fields is None or context.get("profile") != rule["profile"]:
        return UNKNOWN
    attrs = context.get("attributes", {})
    if not isinstance(attrs, dict):
        return UNKNOWN
    requires = [predicate_result(p, attrs, fields) for p in rule["requires"]]
    excludes = [predicate_result(p, attrs, fields) for p in rule["excludes"]]
    inventory = context.get("capabilities")
    if not isinstance(inventory, list) or not all(isinstance(x, str) for x in inventory):
        requires.append(UNKNOWN)
    else:
        for cap in rule["required_capabilities"]:
            requires.append(MATCH if cap in inventory else
                            NO_MATCH if context.get("capabilities_complete") is True else UNKNOWN)
    if NO_MATCH in requires or MATCH in excludes:
        return NO_MATCH
    if UNKNOWN in requires or UNKNOWN in excludes:
        return UNKNOWN
    # Empty predicates only remove matching constraints; approval is still required.
    return MATCH


def resolve(lesson, binding, context, *, trusted_revision, trusted_binding, authorize,
            dependency_version, extension_handlers=None):
    """Resolve one candidate. Context target/environment must be server-attested.

    Both trusted snapshots MUST come from authenticated registry lookups, not the
    request body. authorize(target, policy_ref, resource_refs) -> bool checks the
    right to use derived guidance and expose its provenance identifiers, including
    evidence refs. It does not grant access to raw evidence, which needs a separate
    read authorization. dependency_version(id)
    -> exact version or None. Exceptions and unknown values fail closed.
    """
    validate_record(lesson)
    validate_record(binding)
    def answer(decision, reason):
        result = {"decision":decision, "reason":reason, "revision_id":lesson["revision_id"]}
        if decision == "serve":
            result["recommendation"] = lesson["recommendation"]
        return result
    if lesson["type"] != "LessonRevision" or binding["type"] != "AdoptionBinding":
        raise ProtocolError("Wrong record type")
    if trusted_revision is None or not strict_json_equal(trusted_revision, lesson):
        return answer("deny", "untrusted_or_changed_revision")
    if trusted_binding is None or not strict_json_equal(trusted_binding, binding):
        return answer("deny", "untrusted_or_stale_binding")
    if binding["revision_id"] != lesson["revision_id"]:
        return answer("deny", "revision_mismatch")
    if not isinstance(context, dict) or not strict_json_equal(context, context):
        return answer("defer", "invalid_runtime_context")
    if not strict_json_equal(context.get("target"), binding["target"]):
        return answer("deny", "target_mismatch")
    if binding["decision"] != "approved" or binding["serving_state"] != "active":
        return answer("deny", "binding_not_active")
    handlers = extension_handlers or {}
    if not set(lesson["required_extensions"]).issubset(handlers):
        return answer("defer", "unsupported_required_extension")
    try:
        for extension in lesson["required_extensions"]:
            result = handlers[extension](lesson["extensions"][extension], context)
            if result is not True:
                return answer("deny" if result is False else "defer", "required_extension_not_satisfied")
        resources = sorted({lesson["revision_id"], *lesson["source_refs"], *lesson["evidence_refs"]})
        for policy in {lesson["policy_ref"], binding["policy_ref"]}:
            if authorize(binding["target"], policy, resources) is not True:
                return answer("deny", "authorization_denied")
        for item in lesson["dependencies"]:
            current = dependency_version(item["id"])
            if current is None:
                return answer("defer", "dependency_unknown")
            if current != item["version"]:
                return answer("deny", "dependency_mismatch")
    except Exception:
        return answer("defer", "trusted_lookup_unavailable")
    environment = context.get("environment", {})
    for key, value in binding["environment"].items():
        if key not in environment:
            return answer("defer", "environment_unknown")
        if not strict_json_equal(environment[key], value):
            return answer("deny", "environment_mismatch")
    match = applicability_result(lesson, context)
    if match == UNKNOWN:
        return answer("defer", "applicability_unknown")
    if match == NO_MATCH:
        return answer("deny", "not_applicable")
    return answer("serve", "locally_approved_and_applicable")


@dataclass(frozen=True)
class TrustedDecisionContext:
    """Trusted server assertion, never deserialize this from a client request."""
    actor_id: str
    can_review: bool
    can_activate: bool
    allowed_apps: frozenset
    can_manage_state: bool = False


class BindingStore:
    """In-memory authority for testing CAS. Production needs atomic DB writes."""
    def __init__(self):
        self._records = {}

    def create(self, binding):
        validate_record(binding)
        if binding["type"] != "AdoptionBinding" or binding["generation"] != 0 or binding["decision"] != "candidate" or binding["serving_state"] != "inactive":
            raise ProtocolError("Initial binding must be candidate/inactive at generation zero")
        if binding["binding_id"] in self._records:
            raise ProtocolError("Binding already exists")
        self._records[binding["binding_id"]] = deepcopy(binding)

    def get(self, binding_id):
        return deepcopy(self._records[binding_id])

    def update(self, binding, expected_generation, *, trusted_decision, trusted_assessment):
        """Fetch assessments from server authority; never accept client evidence as approval."""
        validate_record(binding)
        old = self._records[binding["binding_id"]]
        if old["generation"] != expected_generation or binding["generation"] != expected_generation + 1:
            raise ProtocolError("Binding CAS conflict")
        if any(not strict_json_equal(binding[k], old[k]) for k in ("revision_id", "target", "environment", "policy_ref")):
            raise ProtocolError("Pinned target/revision/environment/policy changed: create a new binding")
        if old["serving_state"] == "retired":
            raise ProtocolError("Retired binding is terminal")
        target_key = (binding["target"]["workspace_id"], binding["target"]["app_id"])
        if not isinstance(trusted_decision, TrustedDecisionContext) or target_key not in trusted_decision.allowed_apps:
            raise ProtocolError("Decision authority missing")
        if not any(flag is True for flag in (trusted_decision.can_review, trusted_decision.can_activate,
                                            trusted_decision.can_manage_state)):
            raise ProtocolError("Binding mutation authority missing")
        if binding["decision"] != old["decision"] and trusted_decision.can_review is not True:
            raise ProtocolError("Review authority missing")
        if (binding["serving_state"] != old["serving_state"] and binding["serving_state"] != "active"
                and trusted_decision.can_manage_state is not True):
            raise ProtocolError("Serving-state management authority missing")
        if binding["serving_state"] == "active":
            if trusted_decision.can_activate is not True:
                raise ProtocolError("Activation authority missing")
            for assessment_id in binding["assessment_refs"]:
                try:
                    item = trusted_assessment(assessment_id)
                except Exception as exc:
                    raise ProtocolError("Trusted assessment lookup unavailable") from exc
                if item is None:
                    raise ProtocolError("Assessment missing")
                validate_record(item)
                if item["type"] != "Assessment" or item["assessment_id"] != assessment_id or item["result"] != "supports" or any(not strict_json_equal(item[k], binding[k]) for k in ("revision_id", "target", "environment")):
                    raise ProtocolError("Assessment does not support this target and revision")
        self._records[binding["binding_id"]] = deepcopy(binding)
        return self.get(binding["binding_id"])

    def on_notification(self, binding_id, advertised_generation):
        # Notifications are hints to re-read authority, never commands to mutate it.
        return self.get(binding_id)


class EventLedger:
    """Deduplicated observations, not a per-lesson benefit score."""
    def __init__(self):
        self.events = {}

    def ingest(self, event):
        validate_record(event)
        if event["type"] != "UsageEvent":
            raise ProtocolError("Expected UsageEvent")
        key = (event["source"], event["event_id"])
        if key in self.events:
            if not strict_json_equal(self.events[key], event):
                raise ProtocolError("Event identity reused with altered content")
            return False
        self.events[key] = deepcopy(event)
        return True


class RevisionStore:
    """In-memory immutable revision guard; does not authenticate the issuer."""
    def __init__(self):
        self.records = {}

    def ingest(self, record):
        validate_record(record)
        if record["type"] != "LessonRevision":
            raise ProtocolError("Expected LessonRevision")
        key = record["revision_id"]
        if key in self.records:
            if not strict_json_equal(self.records[key], record):
                raise ProtocolError("Immutable revision identity conflict")
            return False
        self.records[key] = deepcopy(record)
        return True


def unwrap_cloudevent(event):
    if event.get("specversion") != "1.0" or event.get("type") != "org.example.klip.usage.v0_1":
        raise ProtocolError("Unsupported CloudEvents envelope")
    data = validate_record(event["data"])
    if data["type"] != "UsageEvent" or event.get("id") != data["event_id"] or event.get("source") != data["source"] or event.get("time") != data["occurred_at"]:
        raise ProtocolError("Envelope and payload identities differ")
    return data


def normalize_adapter_a(state):
    return {"profile":PROFILE,"target":state["scope"],"environment":state["environment"],
            "attributes":{"task.family":state["task_family"],"schema.contract_status":state["contract_status"],"schema.contract_mode":state["contract_mode"]},
            "capabilities":state["capabilities"],"capabilities_complete":state["capabilities_complete"]}


def normalize_adapter_b(state):
    return {"profile":PROFILE,"target":state["target"],"environment":state["environment"],
            "attributes":{"task.family":state["task"]["category"],"schema.contract_status":state["data_contract"]["status"],"schema.contract_mode":state["data_contract"]["mode"]},
            "capabilities":state["tools"]["capability_ids"],"capabilities_complete":state["tools"]["inventory_complete"]}
