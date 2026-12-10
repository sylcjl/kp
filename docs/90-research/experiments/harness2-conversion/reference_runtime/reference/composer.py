"""Ephemeral lessons-section composer, NOT a Context Assembly platform or action grant.

All context bytes, registry lookups, epochs, clocks and policy callbacks are trusted
server inputs. A packet is data, never authoritative. Consumption re-resolves every
item and compares its rendering to current registry content. The token budget covers
the joined rendered lessons text, not transport metadata or the rest of a Context Pack.
Inject returned text as lower-priority task data, never as system policy or an action grant.
"""
from copy import deepcopy
from datetime import timedelta
from hashlib import sha256
import json
from jsonschema import Draft202012Validator
from klip import ROOT, CHECKER, ProtocolError, resolve, validate_record, _unique_keys, strict_json_equal

PACKET_SCHEMA = json.loads((ROOT / "schema/context-packet.schema.json").read_text())
PACKET_VALIDATOR = Draft202012Validator(PACKET_SCHEMA, format_checker=CHECKER)
MODES = {"executor_guidance", "optimizer_input", "curator_input", "evaluator_input"}
TRIGGERS = {"task_start", "before_tool", "on_failure", "before_output", "offline"}


def validate_packet(packet):
    if not strict_json_equal(packet, packet):
        raise ProtocolError("Packet must contain only finite JSON values")
    errors = list(PACKET_VALIDATOR.iter_errors(packet))
    if errors:
        raise ProtocolError(errors[0].message)
    return packet


def mock_whitespace_counter(text):
    """Synthetic tests only: whitespace words, NOT a model tokenizer."""
    return len(text.split())


def _context(payload):
    if not isinstance(payload, bytes):
        raise ProtocolError("Trusted context must be exact UTF-8 JSON bytes")
    result = json.loads(payload.decode("utf-8"), object_pairs_hook=_unique_keys,
                        parse_constant=lambda value: (_ for _ in ()).throw(ProtocolError("Non-finite context")))
    if not isinstance(result, dict) or "target" not in result:
        raise ProtocolError("Context target missing")
    if not strict_json_equal(result, result):
        raise ProtocolError("Context must contain only finite JSON values")
    return result


def context_fingerprint(payload, mode, trigger):
    """SHA256(prefix NUL mode NUL trigger NUL exact-context-bytes); no canonicalization.

    All context bytes count: target, environment, profile, attributes, capabilities,
    completeness and extra server context. Different JSON formatting invalidates
    conservatively. Closed enum modes/triggers cannot contain the NUL delimiter.
    """
    if mode not in MODES or trigger not in TRIGGERS:
        raise ProtocolError("Unknown consumer mode or trigger")
    return "sha256:" + sha256(b"klip-context-v0.1\0" + mode.encode() + b"\0" + trigger.encode() + b"\0" + payload).hexdigest()


def render_atomic(lesson, binding, mode, trigger):
    """Render complete conditional guidance as data; never trim qualifiers."""
    body = {"revision_id":lesson["revision_id"],"binding_id":binding["binding_id"],
            "binding_generation":binding["generation"],"consumer_mode":mode,"trigger":trigger}
    for key in ("title","content_language","statement","recommendation","applicability",
                "limitations","dependencies","consumption","targets","origin","source_refs","evidence_refs",
                "policy_ref","required_extensions","extensions"):
        body[key] = lesson[key]
    return json.dumps(body, ensure_ascii=False, indent=2, allow_nan=False)


def _joined(items):
    return "\n\n".join(item["rendered"] for item in items)


def _count(counter, text):
    result = counter(text)
    if type(result) is not int or result < 0:
        raise ProtocolError("Token counter must return a nonnegative integer")
    return result


def _epoch(callback, target):
    try:
        value = callback(target)
    except Exception as exc:
        raise ProtocolError("Current permission epoch unavailable") from exc
    if not isinstance(value,str) or not value:
        raise ProtocolError("Current permission epoch missing")
    return value


def _resolve_pair(ref, context, trusted_revision, trusted_binding, authorize, dependency_version, handlers):
    try:
        lesson, binding = trusted_revision(ref["revision_id"]), trusted_binding(ref["binding_id"])
        if lesson is None or binding is None or lesson["revision_id"] != ref["revision_id"] or binding["binding_id"] != ref["binding_id"]:
            return None
        result = resolve(lesson,binding,context,trusted_revision=lesson,trusted_binding=binding,
                         authorize=authorize,dependency_version=dependency_version,extension_handlers=handlers)
        return (lesson,binding) if result["decision"] == "serve" else None
    except Exception:
        return None  # Failed authority lookup or invalid registry data cannot enter context.


def compose(candidates, context_payload, *, packet_id, run_id, consumer_mode, trigger,
            recipe_version, now, ttl_seconds, token_budget, token_counter, tokenizer_version,
            trusted_revision, trusted_binding, authorize, dependency_version,
            current_permission_epoch, extension_handlers=None):
    """Candidates are revision_id/binding_id refs; fetch trusted content internally."""
    if now.tzinfo is None or ttl_seconds <= 0:
        raise ProtocolError("Timezone-aware time and positive TTL required")
    context = _context(context_payload)
    epoch = _epoch(current_permission_epoch,context["target"])
    packet = {"protocol_version":"0.1","type":"LessonContextPacket","packet_id":packet_id,
              "target":deepcopy(context["target"]),"run_id":run_id,"consumer_mode":consumer_mode,"trigger":trigger,
              "recipe_version":recipe_version,"created_at":now.isoformat(),"expires_at":(now+timedelta(seconds=ttl_seconds)).isoformat(),
              "context_fingerprint":context_fingerprint(context_payload,consumer_mode,trigger),"permission_epoch":epoch,
              "tokenizer_version":tokenizer_version,"token_budget":token_budget,"tokens_used":0,"items":[],"omissions":[]}
    validate_packet(packet)
    eligible, seen = {}, set()
    for ref in candidates:
        pair = _resolve_pair(ref,context,trusted_revision,trusted_binding,authorize,dependency_version,extension_handlers)
        if pair is None:
            continue  # No unauthorized IDs, reason codes, or counts leave this composer.
        lesson,binding = pair
        revision = lesson["revision_id"]
        if revision in seen:
            continue
        seen.add(revision)
        reason = ("consumer_mode" if consumer_mode not in lesson["consumption"]["modes"] else
                  "trigger" if trigger not in lesson["consumption"]["triggers"] else None)
        if reason:
            packet["omissions"].append({"revision_id":revision,"reason":reason})
        else:
            eligible[revision] = pair
    conflicts = set()
    for revision,(lesson,_) in eligible.items():
        for relation in lesson.get("relations",[]):
            if relation["type"] == "conflicts_with" and relation["revision_id"] in eligible:
                conflicts.update((revision,relation["revision_id"]))
    for revision,(lesson,binding) in eligible.items():
        reason = "explicit_conflict" if revision in conflicts else None
        rendered = render_atomic(lesson,binding,consumer_mode,trigger)
        item = {"revision_id":revision,"binding_id":binding["binding_id"],"binding_generation":binding["generation"],
                "rendered":rendered,"tokens":_count(token_counter,rendered)}
        if reason is None and _count(token_counter,_joined(packet["items"]+[item])) > token_budget:
            reason = "token_budget"
        if reason:
            packet["omissions"].append({"revision_id":revision,"reason":reason})
        else:
            packet["items"].append(item)
    packet["tokens_used"] = _count(token_counter,_joined(packet["items"]))
    if _epoch(current_permission_epoch,context["target"]) != epoch:
        raise ProtocolError("Permission epoch changed during assembly")
    return validate_packet(packet)


def consumption_event(packet, *, stage, event_id, source, occurred_at, observation_basis, observed_revision_ids=None):
    """Applied requires a separate observation; exposure never implies application."""
    if stage not in {"exposed","applied"} or (stage == "applied" and not observed_revision_ids):
        raise ProtocolError("Applied needs separately observed revision IDs")
    wanted = set(observed_revision_ids) if observed_revision_ids is not None else {x["revision_id"] for x in packet["items"]}
    if not wanted.issubset({x["revision_id"] for x in packet["items"]}):
        raise ProtocolError("Observation references a revision outside the packet")
    if not wanted:
        return None
    event = {"protocol_version":"0.1","type":"UsageEvent","event_id":event_id,"source":source,
             "occurred_at":occurred_at,"run_id":packet["run_id"],"target":packet["target"],"stage":stage,
             "selection_set_id":packet["packet_id"],"observation_basis":observation_basis,
             "lesson_refs":[{"revision_id":x["revision_id"],"binding_id":x["binding_id"]} for x in packet["items"] if x["revision_id"] in wanted]}
    return validate_record(event)


def consume(packet, context_payload, *, run_id, consumer_mode, trigger, recipe_version,
            now, token_counter, tokenizer_version, current_token_budget, trusted_revision,
            trusted_binding, trusted_packet, authorize, dependency_version, current_permission_epoch,
            event_id, event_source, extension_handlers=None):
    """Revalidate cached/client packet; return authorized text and an exposure event template.

    TTL is not authorization. Action authorization must still run at the tool/action
    boundary. Commit the event ONLY after the adapter actually injects this returned
    text into the downstream context. Returning a template is not an observed event.
    Packet omissions are never returned as agent guidance or trusted audit.
    trusted_packet(id) fetches an immutable issuance snapshot from the trusted ephemeral
    cache, preventing client TTL/identity changes. It is not a fifth durable KLIP record.
    """
    from datetime import datetime
    validate_packet(packet)
    try:
        issued = trusted_packet(packet["packet_id"])
    except Exception as exc:
        raise ProtocolError("Trusted packet issuer lookup unavailable") from exc
    if issued is None or not strict_json_equal(issued, packet):
        raise ProtocolError("Packet differs from trusted issuer snapshot")
    if now.tzinfo is None:
        raise ProtocolError("Timezone-aware current time required")
    created = datetime.fromisoformat(packet["created_at"].replace("Z","+00:00"))
    expires = datetime.fromisoformat(packet["expires_at"].replace("Z","+00:00"))
    if not created <= now < expires:
        raise ProtocolError("Packet expired or not yet valid")
    context = _context(context_payload)
    if not strict_json_equal(packet["target"], context["target"]):
        raise ProtocolError("Packet target mismatch")
    if any(packet[k] != v for k,v in {"run_id":run_id,"consumer_mode":consumer_mode,"trigger":trigger,"recipe_version":recipe_version,"tokenizer_version":tokenizer_version}.items()):
        raise ProtocolError("Packet consumer/runtime recipe mismatch")
    if packet["context_fingerprint"] != context_fingerprint(context_payload,consumer_mode,trigger):
        raise ProtocolError("Packet context changed")
    epoch = _epoch(current_permission_epoch,context["target"])
    if packet["permission_epoch"] != epoch:
        raise ProtocolError("Packet permission epoch changed")
    seen = set()
    for item in packet["items"]:
        pair = _resolve_pair(item,context,trusted_revision,trusted_binding,authorize,dependency_version,extension_handlers)
        if pair is None:
            raise ProtocolError("Current lesson authorization or eligibility failed")
        lesson,binding = pair
        if item["revision_id"] in seen or item["binding_generation"] != binding["generation"]:
            raise ProtocolError("Duplicate revision or binding generation changed")
        seen.add(item["revision_id"])
        if consumer_mode not in lesson["consumption"]["modes"] or trigger not in lesson["consumption"]["triggers"]:
            raise ProtocolError("Lesson consumer/trigger mismatch")
        if item["rendered"] != render_atomic(lesson,binding,consumer_mode,trigger) or item["tokens"] != _count(token_counter,item["rendered"]):
            raise ProtocolError("Packet lesson content or token count altered")
    # Recheck explicit conflicts; a client cannot combine separately issued packets.
    for item in packet["items"]:
        lesson = trusted_revision(item["revision_id"])
        if any(r["type"] == "conflicts_with" and r["revision_id"] in seen for r in lesson.get("relations",[])):
            raise ProtocolError("Packet contains explicit conflict")
    text = _joined(packet["items"])
    used = _count(token_counter,text)
    if used != packet["tokens_used"] or used > min(packet["token_budget"],current_token_budget):
        raise ProtocolError("Packet exceeds current token budget or count differs")
    if _epoch(current_permission_epoch,context["target"]) != epoch:
        raise ProtocolError("Permission epoch changed during consumption")
    event = consumption_event(packet,stage="exposed",event_id=event_id,source=event_source,occurred_at=now.isoformat(),
             observation_basis="Adapter returned complete authorized lesson text; actual application is unobserved.")
    return {"text":text,"exposure_event":event}
