"""Generate the synthetic KLIP draft 0.1 schemas and examples; no network access."""
import hashlib
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
def obj(props, required=None):
    return {"type":"object", "properties":props, "required":list(props) if required is None else required, "additionalProperties":False}
def arr(items, minimum=0):
    return {"type":"array", "items":items, "minItems":minimum}
def enum(*values):
    return {"enum":list(values)}
def ref(name):
    return {"$ref":"#/$defs/"+name}
S={"type":"string","minLength":1}
URI={"type":"string","format":"uri"}
TIME={"type":"string","format":"date-time"}
SCALAR={"type":["string","number","boolean"]}
MODES=enum("executor_guidance","optimizer_input","curator_input","evaluator_input")
TRIGGERS=enum("task_start","before_tool","on_failure","before_output","offline")
TARGET=obj({"workspace_id":URI,"project_id":URI,"app_id":URI})
PRED=obj({"field":S,"op":enum("eq","in","contains"),"value":{} })
PRED["allOf"]=[{"if":{"properties":{"op":{"const":"in"}}},"then":{"properties":{"value":arr(SCALAR,1)}},"else":{"properties":{"value":SCALAR}}}]
ENV={"type":"object","additionalProperties":S,"minProperties":1}
DEFS={"target":TARGET,"predicate":PRED,"environment":ENV}
BASE={"protocol_version":{"const":"0.1"}}
LESSON={**BASE,"type":{"const":"LessonRevision"},"lesson_id":URI,"revision_id":URI,"created_at":TIME,
"title":S,"content_language":{"type":"string","pattern":"^[A-Za-z]{2,8}(-[A-Za-z0-9]{1,8})*$"},
"kind":enum("procedure","pitfall","decision_heuristic","optimization_insight"),
"statement":S,"recommendation":S,"rationale":S,"limitations":arr(S),
"targets":{**arr(enum("prompt","context","memory","tool","skill","harness","knowledge","model","evaluator"),1),"uniqueItems":True},
"consumption":obj({"modes":{**arr(MODES,1),"uniqueItems":True},"triggers":{**arr(TRIGGERS,1),"uniqueItems":True}}),
"origin":obj({"producer_id":URI,"agent_id":URI,"project_id":URI,"task_id":URI,"run_id":URI,
"method":obj({"name":S,"version":S})},["producer_id","method"]),
"applicability":obj({"profile":URI,"requires":arr(ref("predicate")),"excludes":arr(ref("predicate")),"required_capabilities":{**arr(URI),"uniqueItems":True}}),
"dependencies":arr(obj({"id":URI,"version":S,"purpose":enum("validity","artifact")})),
"source_refs":{**arr(URI),"uniqueItems":True},"evidence_refs":{**arr(URI,1),"uniqueItems":True},"policy_ref":URI,
"previous_revision":URI,"relations":arr(obj({"type":enum("derived_from","supersedes","specializes","generalizes","conflicts_with"),"revision_id":URI})),
"required_extensions":{**arr(URI),"uniqueItems":True},"extensions":{"type":"object","propertyNames":{"format":"uri"}}}
DEFS["LessonRevision"]=obj(LESSON,[k for k in LESSON if k not in {"rationale","previous_revision","relations"}])
ASSESS={**BASE,"type":{"const":"Assessment"},"assessment_id":URI,"revision_id":URI,"created_at":TIME,"assessor_id":URI,"assessor_version":S,
"kind":enum("human_review","deterministic_test","model_judgment","controlled_evaluation","transfer_evaluation"),
"basis":enum("observational","controlled","review"),"result":enum("supports","refutes","inconclusive"),"target":ref("target"),"environment":ref("environment"),
"evidence_refs":arr(URI,1),"metrics":arr(obj({"name":S,"value":{"type":"number"},"unit":S,"denominator":{"type":"integer","minimum":1}},["name","value","unit"])),
"sample_size":{"type":"integer","minimum":1},"comparison":obj({"baseline_ref":URI,"dataset_ref":URI,"split":S,"budget_equivalence":{"type":"boolean"}})}
DEFS["Assessment"]=obj(ASSESS,[k for k in ASSESS if k not in {"metrics","sample_size","comparison"}])
DEFS["Assessment"]["allOf"]=[{"if":{"properties":{"basis":{"const":"controlled"}}},"then":{"required":["sample_size","comparison"]}}]
BIND={**BASE,"type":{"const":"AdoptionBinding"},"binding_id":URI,"revision_id":URI,"target":ref("target"),"generation":{"type":"integer","minimum":0},
"decision":enum("candidate","approved","rejected"),"serving_state":enum("inactive","active","dormant","suspended","retired"),
"assessment_refs":{**arr(URI),"uniqueItems":True},"policy_ref":URI,"environment":ref("environment")}
DEFS["AdoptionBinding"]=obj(BIND)
DEFS["AdoptionBinding"]["allOf"]=[{"if":{"properties":{"serving_state":{"const":"active"}}},"then":{"properties":{"decision":{"const":"approved"},"assessment_refs":{"minItems":1}}}}]
USE={**BASE,"type":{"const":"UsageEvent"},"event_id":URI,"source":URI,"occurred_at":TIME,"run_id":URI,"target":ref("target"),
"stage":enum("eligible","exposed","selected","applied","outcome"),"selection_set_id":URI,"observation_basis":S,
"lesson_refs":arr(obj({"revision_id":URI,"binding_id":URI}),1),
"outcome":obj({"scope":{"const":"bundle"},"result":enum("success","failure","partial","unknown"),"evidence_refs":arr(URI,1),"comment":S},["scope","result","evidence_refs"])}
DEFS["UsageEvent"]=obj(USE,[k for k in USE if k!="outcome"])
DEFS["UsageEvent"]["allOf"]=[{"if":{"properties":{"stage":{"const":"outcome"}}},"then":{"required":["outcome"]},"else":{"not":{"required":["outcome"]}}}]
SCHEMA={"$schema":"https://json-schema.org/draft/2020-12/schema","$id":"urn:kp:klip:schema:0.1","title":"KP Lesson Interchange Protocol draft 0.1","oneOf":[ref(x) for x in ["LessonRevision","Assessment","AdoptionBinding","UsageEvent"]],"$defs":DEFS}
def save(name,value):
    (ROOT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
save("schema/klip.schema.json",SCHEMA)
PACKET=obj({"protocol_version":{"const":"0.1"},"type":{"const":"LessonContextPacket"},"packet_id":URI,"target":TARGET,"run_id":URI,
"consumer_mode":MODES,"trigger":TRIGGERS,"recipe_version":S,"created_at":TIME,"expires_at":TIME,
"context_fingerprint":{"type":"string","pattern":"^sha256:[0-9a-f]{64}$"},"permission_epoch":S,"tokenizer_version":S,
"token_budget":{"type":"integer","minimum":0},"tokens_used":{"type":"integer","minimum":0},
"items":arr(obj({"revision_id":URI,"binding_id":URI,"binding_generation":{"type":"integer","minimum":0},"rendered":S,"tokens":{"type":"integer","minimum":0}})),
"omissions":arr(obj({"revision_id":URI,"reason":enum("consumer_mode","trigger","explicit_conflict","token_budget")}))})
PACKET.update({"$schema":"https://json-schema.org/draft/2020-12/schema","$id":"urn:kp:klip:context-packet-schema:0.1",
"title":"Ephemeral KLIP lessons section; not a fifth durable record"})
save("schema/context-packet.schema.json",PACKET)
T={"workspace_id":"urn:example:workspace:shared","project_id":"urn:example:project:a","app_id":"urn:example:app:a"}
TB={**T,"project_id":"urn:example:project:b","app_id":"urn:example:app:b"}
E={"model":"mock-model-1","tool_contract":"structured-query-1"}
L={"protocol_version":"0.1","type":"LessonRevision","lesson_id":"urn:example:lesson:inspect-contract","revision_id":"urn:example:lesson:inspect-contract:rev:1","created_at":"2026-12-09T08:00:00Z",
"title":"Inspect missing or stale dynamic data contracts","content_language":"en","kind":"procedure",
"statement":"For a structured-data query using a dynamic contract, missing or stale schema information can invalidate otherwise plausible queries.",
"recommendation":"Resolve the current authorized contract before constructing the query; if it cannot be resolved, defer or ask for required information.",
"rationale":"The synthetic fixture contrasts an outdated field reference with a query built from the current contract.",
"limitations":["Synthetic demonstration; no measured effectiveness is claimed.","Pinned contracts require their own migration or repair workflow."],
"targets":["tool","skill","knowledge"],"origin":{"producer_id":"urn:example:producer:curator","agent_id":"urn:example:agent:a","project_id":T["project_id"],"task_id":"urn:example:task:101","run_id":"urn:example:run:101","method":{"name":"contrastive_trace_review","version":"demo-1"}},
"consumption":{"modes":["executor_guidance","optimizer_input"],"triggers":["before_tool","offline"]},
"applicability":{"profile":"urn:kp:context-profile:structured-query:1","requires":[{"field":"task.family","op":"eq","value":"structured_data_query"},{"field":"schema.contract_status","op":"in","value":["missing","stale"]}],"excludes":[{"field":"schema.contract_mode","op":"eq","value":"pinned"}],"required_capabilities":["urn:kp:capability:inspect-contract:1"]},
"dependencies":[{"id":"urn:example:contract:structured-query","version":"1","purpose":"validity"}],"source_refs":["urn:example:source:query-contract"],"evidence_refs":["urn:example:evidence:before","urn:example:evidence:after"],"policy_ref":"urn:example:policy:lessons","required_extensions":[],"extensions":{}}
A={"protocol_version":"0.1","type":"Assessment","assessment_id":"urn:example:assessment:a","revision_id":L["revision_id"],"created_at":"2026-12-09T09:00:00Z","assessor_id":"urn:example:reviewer:demo","assessor_version":"demo-1","kind":"human_review","basis":"review","result":"supports","target":T,"environment":E,"evidence_refs":L["evidence_refs"]}
B={"protocol_version":"0.1","type":"AdoptionBinding","binding_id":"urn:example:binding:a","revision_id":L["revision_id"],"target":T,"generation":0,"decision":"candidate","serving_state":"inactive","assessment_refs":[],"policy_ref":L["policy_ref"],"environment":E}
ACTIVE={**B,"generation":1,"decision":"approved","serving_state":"active","assessment_refs":[A["assessment_id"]]}
U={"protocol_version":"0.1","type":"UsageEvent","event_id":"urn:example:event:1","source":"urn:example:runtime:a","occurred_at":"2026-12-09T10:00:00Z","run_id":"urn:example:run:202","target":T,"stage":"outcome","selection_set_id":"urn:example:selection:202","observation_basis":"Synthetic test harness observed the final result; no per-lesson attribution.","lesson_refs":[{"revision_id":L["revision_id"],"binding_id":B["binding_id"]}],"outcome":{"scope":"bundle","result":"success","evidence_refs":["urn:example:evidence:202"]}}
for path,value in {"lesson.json":L,"assessment_a.json":A,"binding_a_candidate.json":B,"binding_a_active.json":ACTIVE,"assessment_b.json":{**A,"assessment_id":"urn:example:assessment:b","target":TB},"binding_b_active.json":{**ACTIVE,"binding_id":"urn:example:binding:b","target":TB,"assessment_refs":["urn:example:assessment:b"]},"usage_outcome.json":U}.items(): save("examples/"+path,value)
C={"profile":L["applicability"]["profile"],"target":T,"environment":E,"attributes":{"task.family":"structured_data_query","schema.contract_status":"stale","schema.contract_mode":"dynamic"},"capabilities":["urn:kp:capability:inspect-contract:1"],"capabilities_complete":True}
save("examples/context.json",C)
save("examples/adapter_a_state.json",{"scope":T,"environment":E,"task_family":"structured_data_query","contract_status":"stale","contract_mode":"dynamic","capabilities":C["capabilities"],"capabilities_complete":True})
save("examples/adapter_b_state.json",{"target":T,"environment":E,"task":{"category":"structured_data_query"},"data_contract":{"status":"stale","mode":"dynamic"},"tools":{"capability_ids":C["capabilities"],"inventory_complete":True}})
payload=(ROOT/"examples/lesson.json").read_text(encoding="utf-8")
save("examples/integrity_envelope.json",{"payload_encoding":"utf-8","payload":payload,"integrity":{"algorithm":"sha256","digest":hashlib.sha256(payload.encode("utf-8")).hexdigest()}})
save("examples/usage_cloudevent.json",{"specversion":"1.0","id":U["event_id"],"source":U["source"],"type":"org.example.klip.usage.v0_1","time":U["occurred_at"],"datacontenttype":"application/json","data":U})
from datetime import datetime, timezone
from composer import compose, consume, consumption_event, mock_whitespace_counter
PARGS={"packet_id":"urn:example:packet:202","run_id":U["run_id"],"consumer_mode":"executor_guidance","trigger":"before_tool","recipe_version":"demo-recipe-1",
"now":datetime(2026,12,9,10,0,tzinfo=timezone.utc),"ttl_seconds":60,"token_budget":2000,"token_counter":mock_whitespace_counter,"tokenizer_version":"mock-whitespace-v1-NOT-MODEL-TOKENS",
"trusted_revision":lambda key:L if key==L["revision_id"] else None,"trusted_binding":lambda key:ACTIVE if key==ACTIVE["binding_id"] else None,
"authorize":lambda *args:True,"dependency_version":lambda key:"1","current_permission_epoch":lambda target:"demo-permissions-1"}
P=compose(U["lesson_refs"],(ROOT/"examples/context.json").read_bytes(),**PARGS)
save("examples/context_packet.json",P)
save("examples/context_packet_optimizer.json",compose(U["lesson_refs"],(ROOT/"examples/context.json").read_bytes(),**{**PARGS,"packet_id":"urn:example:packet:optimizer:202","consumer_mode":"optimizer_input","trigger":"offline"}))
save("examples/usage_exposed.json",consumption_event(P,stage="exposed",event_id="urn:example:event:exposed:202",source=U["source"],occurred_at=U["occurred_at"],observation_basis="Synthetic adapter confirms it injected the complete returned text."))
save("examples/usage_applied.json",consumption_event(P,stage="applied",event_id="urn:example:event:applied:202",source=U["source"],occurred_at=U["occurred_at"],observation_basis="Synthetic trace observer recorded a contract lookup associated with this revision; no causal effect claimed.",observed_revision_ids=[L["revision_id"]]))
