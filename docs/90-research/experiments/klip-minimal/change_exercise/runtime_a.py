"""Synthetic runtime A: flat observations; no actual Agent framework invocation."""
from .common import AdapterError, shape, strings, observed_attributes

NAME = "synthetic_flat_runtime_a"
PROFILE = "urn:kp:context-profile:structured-query:1"
CAP = "urn:kp:capability:inspect-contract:1"
FIXTURE = {"format": "runtime-flat.v1", "task_family": "structured_data_query",
           "contract_status": "stale", "contract_mode": "dynamic", "capabilities": [CAP]}


def normalize(value):
    shape(value, ("format", "capabilities"), ("task_family", "contract_status", "contract_mode"))
    if value["format"] != "runtime-flat.v1":
        raise AdapterError("Unsupported runtime profile")
    return {"profile": PROFILE, "attributes": observed_attributes({
        "task.family": value.get("task_family"),
        "schema.contract_status": value.get("contract_status"),
        "schema.contract_mode": value.get("contract_mode"),
    }), "capabilities": strings(value["capabilities"])}


def missing_status(value):
    value.pop("contract_status", None)
    return value
