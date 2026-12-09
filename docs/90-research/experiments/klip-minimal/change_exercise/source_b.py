"""Synthetic source B: diagnostic response bundle, not a Harness²/WikiSkill export."""
from .common import AdapterError, shape, trace

NAME = "synthetic_diagnostic_bundle_b"
FIXTURE = {"format": "diagnostic-bundle.v1", "required_features": [], "diagnostics": {"steps": [
    {"operation": "lookup", "request": {"column": "invoice_total"},
     "response": {"ok": False, "error": "'invoice_total'"}},
    {"operation": "describe", "response": {"ok": True, "columns": ["net_total"]}},
    {"operation": "lookup", "request": {"column": "net_total"},
     "response": {"ok": True, "value": 100}},
]}}


def normalize(value):
    shape(value, ("format", "diagnostics"), ("required_features",))
    if value["format"] != "diagnostic-bundle.v1" or value.get("required_features", []) != []:
        raise AdapterError("Unsupported profile or required features; artifact semantics cannot be dropped")
    shape(value["diagnostics"], ("steps",))
    steps = value["diagnostics"]["steps"]
    if not isinstance(steps, list) or len(steps) != 3:
        raise AdapterError("Expected three diagnostic observations")
    first, second, third = steps
    shape(first, ("operation", "request", "response"))
    shape(second, ("operation", "response"))
    shape(third, ("operation", "request", "response"))
    shape(first["request"], ("column",)); shape(third["request"], ("column",))
    shape(first["response"], ("ok", "error"))
    shape(second["response"], ("ok", "columns"))
    shape(third["response"], ("ok", "value"))
    if (first["operation"], second["operation"], third["operation"]) != ("lookup", "describe", "lookup"):
        raise AdapterError("Unsupported diagnostic operation sequence")
    if first["response"]["ok"] is not False or second["response"]["ok"] is not True or third["response"]["ok"] is not True:
        raise AdapterError("Unsupported outcome sequence or non-boolean status")
    return trace([
        {"action": "query", "field": first["request"]["column"], "status": "failure", "error": first["response"]["error"]},
        {"action": "inspect", "status": "success", "fields": second["response"]["columns"]},
        {"action": "query", "field": third["request"]["column"], "status": "success", "value": third["response"]["value"]},
    ])
