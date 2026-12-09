"""Synthetic runtime B: nested host observations, not a native ADK adapter."""
from .common import AdapterError, shape, strings, observed_attributes

NAME = "synthetic_nested_runtime_b"
PROFILE = "urn:kp:context-profile:structured-query:1"
CAP = "urn:kp:capability:inspect-contract:1"
FIXTURE = {"format": "runtime-nested.v1", "task": {"kind": "structured_data_query"},
           "schema": {"contract": {"state": "stale", "strategy": "dynamic"}},
           "tools": {"capabilities": [CAP]}}


def normalize(value):
    shape(value, ("format", "task", "schema", "tools"))
    if value["format"] != "runtime-nested.v1":
        raise AdapterError("Unsupported runtime profile")
    shape(value["task"], (), ("kind",))
    shape(value["schema"], ("contract",))
    shape(value["schema"]["contract"], (), ("state", "strategy"))
    shape(value["tools"], ("capabilities",))
    contract = value["schema"]["contract"]
    return {"profile": PROFILE, "attributes": observed_attributes({
        "task.family": value["task"].get("kind"),
        "schema.contract_status": contract.get("state"),
        "schema.contract_mode": contract.get("strategy"),
    }), "capabilities": strings(value["tools"]["capabilities"])}


def missing_status(value):
    value["schema"]["contract"].pop("state", None)
    return value
