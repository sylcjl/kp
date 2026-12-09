"""Synthetic source A: ordered tool events; not a LangSmith connector."""
from .common import AdapterError, shape, trace

NAME = "synthetic_tool_events_a"
FIXTURE = {"format": "tool-events.v1", "events": [
    {"action": "query", "field": "invoice_total", "status": "failure", "error": "'invoice_total'"},
    {"action": "inspect", "status": "success", "fields": ["net_total"]},
    {"action": "query", "field": "net_total", "status": "success", "value": 100},
]}


def normalize(value):
    shape(value, ("format", "events"))
    if value["format"] != "tool-events.v1":
        raise AdapterError("Unsupported source profile; artifacts are not flattened to traces")
    return trace(value["events"])
