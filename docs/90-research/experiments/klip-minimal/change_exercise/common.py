"""Strict native-fixture readers. Identity and adoption authority stay in the host."""
from copy import deepcopy
import math


class AdapterError(ValueError):
    pass


def shape(value, required, optional=()):
    if not isinstance(value, dict):
        raise AdapterError("Expected an object")
    if not set(required).issubset(value) or set(value) - set(required) - set(optional):
        raise AdapterError("Missing or unsupported native fields")
    return value


def text(value):
    if not isinstance(value, str) or not value.strip():
        raise AdapterError("Expected a nonempty string")
    return value


def strings(value):
    if not isinstance(value, list) or any(not isinstance(x, str) or not x for x in value):
        raise AdapterError("Expected a string list")
    return list(value)


def trace(value):
    """Read the one supported demonstration trace, preserving observations exactly."""
    if not isinstance(value, list) or len(value) != 3:
        raise AdapterError("Only the explicit three-step trace profile is supported")
    first, second, third = value
    shape(first, ("action", "field", "status", "error"))
    shape(second, ("action", "status", "fields"))
    shape(third, ("action", "field", "status", "value"))
    if (first["action"], first["status"], second["action"], second["status"],
        third["action"], third["status"]) != ("query", "failure", "inspect", "success", "query", "success"):
        raise AdapterError("Unsupported observation ordering or outcome")
    text(first["field"]); text(first["error"]); text(third["field"])
    fields = strings(second["fields"])
    if not fields or third["field"] not in fields:
        raise AdapterError("Successful query has no supporting observed field")
    result = third["value"]
    if isinstance(result, bool) or not isinstance(result, (int, float)) or not math.isfinite(result):
        raise AdapterError("This demonstration accepts only a finite numeric observed result")
    return deepcopy(value)


def observed_attributes(values):
    """Absent observations stay absent; never invent stale/current/capability defaults."""
    out = {}
    allowed = {
        "task.family": {"structured_data_query"},
        "schema.contract_status": {"stale", "current", "missing"},
        "schema.contract_mode": {"dynamic", "pinned"},
    }
    for key, value in values.items():
        if value is None:
            continue
        if key not in allowed or not isinstance(value, str) or value not in allowed[key]:
            raise AdapterError("Unsupported context observation")
        out[key] = value
    return out
