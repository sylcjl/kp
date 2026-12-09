"""Local ASGI contract walkthrough; no listener, model, SDK, PDP or durable DB.

`X-Demo-Principal` selects an explicitly MOCKED principal, not real authentication.
RuntimeProbe writes a stable advisory slot; it does not understand natural language.
The toy trace and deterministic template demonstrate data flow, not task efficacy.
"""
from copy import deepcopy
from dataclasses import dataclass, field
from datetime import datetime, timezone
from hashlib import sha256
import json
from threading import RLock
from fastapi import Body, Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse
from klip import (PROFILE, BindingStore, EventLedger, ProtocolError, RevisionStore,
                  TrustedDecisionContext, applicability_result, strict_json_equal, validate_record)
from composer import compose, consume, mock_whitespace_counter
from producer import ProducerInbox, RunManifest

NOW = datetime(2026, 12, 9, 12, tzinfo=timezone.utc)
TARGET = {"workspace_id":"urn:demo:workspace:1", "project_id":"urn:demo:project:1", "app_id":"urn:demo:app:1"}
ENV = {"model":"scripted-runtime-v1", "tool_contract":"tiny-schema-v1"}
POLICY, SOURCE = "urn:demo:policy:derived-use", "urn:demo:source:tiny-query"
TOOL, CAP = "urn:demo:tool:query", "urn:kp:capability:inspect-contract:1"
METHOD = {"name":"scripted-contract-recovery-demo", "version":"1"}
ROLES = {"producer":"produce", "reviewer":"review", "runtime":"runtime", "other":"runtime"}


class TinyQueryTool:
    """A real local dictionary lookup, deliberately much smaller than a DB tool."""
    def __init__(self):
        self.row = {"net_total":100}

    def inspect(self):
        return sorted(self.row)

    def query(self, field_name):
        return self.row[field_name]


def collect_trace():
    tool, trace = TinyQueryTool(), []
    try:
        tool.query("invoice_total")
    except KeyError as exc:
        trace.append({"action":"query", "field":"invoice_total", "status":"failure", "error":str(exc)})
    fields = tool.inspect()
    trace.append({"action":"inspect", "status":"success", "fields":fields})
    trace.append({"action":"query", "field":fields[0], "status":"success", "value":tool.query(fields[0])})
    return trace


@dataclass
class RuntimeProbe:
    advisory_slot: str = ""
    packet_id: str | None = None
    injection_id: str | None = None
    writes: int = 0

    def clear(self):
        self.advisory_slot, self.packet_id, self.injection_id = "", None, None

    def write(self, text, packet_id, injection_id):
        if not text:
            raise ProtocolError("Empty text is not an injection")
        self.advisory_slot, self.packet_id, self.injection_id = text, packet_id, injection_id
        self.writes += 1


@dataclass
class DemoState:
    inbox: ProducerInbox = field(default_factory=ProducerInbox)
    revisions: RevisionStore = field(default_factory=RevisionStore)
    bindings: BindingStore = field(default_factory=BindingStore)
    events: EventLedger = field(default_factory=EventLedger)
    producer_runs: dict = field(default_factory=dict)
    runs: dict = field(default_factory=dict)
    evidence: dict = field(default_factory=dict)
    assessments: dict = field(default_factory=dict)
    assessment_valid: dict = field(default_factory=dict)
    slots: dict = field(default_factory=dict)
    packets: dict = field(default_factory=dict)
    packet_owners: dict = field(default_factory=dict)
    injections: dict = field(default_factory=dict)
    probes: dict = field(default_factory=dict)
    task_outcomes: dict = field(default_factory=dict)
    blocked_refs: set = field(default_factory=set)
    dependencies: dict = field(default_factory=lambda:{TOOL:"1"})
    tools_allowed: dict = field(default_factory=lambda:{"runtime":True, "other":False})
    retrieval_unavailable: bool = False


class DemoService:
    def __init__(self):
        self.state, self.lock = DemoState(), RLock()

    @staticmethod
    def require(actor, role):
        if ROLES.get(actor) != role:
            raise HTTPException(403, "Demo principal lacks this role")

    @staticmethod
    def owned_run(state, actor, run_id):
        run = state.runs.get(run_id)
        if run is None or run["owner"] != actor:
            raise HTTPException(403, "Runtime run is not owned by this demo principal")
        return run

    def transaction(self, fn):
        with self.lock:
            staged = deepcopy(self.state)
            result = fn(staged)
            self.state = staged
            return deepcopy(result)

    def runtime_boundary(self, actor, run_id, fn):
        self.require(actor, "runtime")
        with self.lock:
            self.owned_run(self.state, actor, run_id)
            # Clearing is committed before work. Failure must NOT restore old text.
            cleared = deepcopy(self.state)
            cleared.probes[run_id].clear()
            self.state = cleared
            staged = deepcopy(cleared)
            result = fn(staged)
            self.state = staged
            return deepcopy(result)

    @staticmethod
    def authorize(state, actor, target, policy, refs):
        # Derived-use/provenance permission only. No raw evidence read endpoint.
        return (actor in ROLES and strict_json_equal(target, TARGET) and policy == POLICY
                and not set(refs).intersection(state.blocked_refs))

    @staticmethod
    def slot_key(lesson, target, environment):
        return (tuple(sorted(target.items())), lesson["lesson_id"], tuple(sorted(environment.items())))

    def effective_binding(self, state, binding_id):
        try:
            binding = state.bindings.get(binding_id)
            lesson = state.revisions.records[binding["revision_id"]]
            slot = state.slots.get(self.slot_key(lesson, binding["target"], binding["environment"]))
            if slot is None or slot["binding_id"] != binding_id:
                return None
            if any(not state.evidence.get(ref, {}).get("valid", False) for ref in lesson["evidence_refs"]):
                return None
            if any(not state.assessment_valid.get(ref, False) for ref in binding["assessment_refs"]):
                return None
            return binding
        except KeyError:
            return None

    def produce(self, actor):
        self.require(actor, "produce")
        def work(s):
            n = str(len(s.producer_runs)+1)
            source_run_id, run_id, evidence_id = "urn:demo:source-run:"+n, "urn:demo:run:"+n, "urn:demo:evidence:trace:"+n
            trace = collect_trace()
            s.evidence[evidence_id] = {"version":"1", "valid":True, "run_id":source_run_id, "trace":trace}
            origin = {"producer_id":"urn:demo:producer:template", "run_id":source_run_id, "task_id":"urn:demo:source-task:"+n,
                      "project_id":TARGET["project_id"], "method":deepcopy(METHOD)}
            lesson = {"protocol_version":"0.1", "type":"LessonRevision", "lesson_id":"urn:demo:lesson:inspect-contract",
                      "revision_id":"urn:demo:revision:"+n, "created_at":NOW.isoformat(), "title":"Inspect a stale query contract",
                      "content_language":"en", "kind":"procedure", "statement":"A stale field query failed in the local trace.",
                      "recommendation":"If the dynamic contract is stale, inspect it before querying; the observed current field was "+trace[1]["fields"][0]+".",
                      "limitations":["Single toy trace; no general task improvement is established.", "Never override a pinned contract."],
                      "targets":["tool", "knowledge"], "consumption":{"modes":["executor_guidance"], "triggers":["before_tool"]},
                      "origin":origin, "applicability":{"profile":PROFILE, "requires":[{"field":"task.family", "op":"eq", "value":"structured_data_query"},
                          {"field":"schema.contract_status", "op":"eq", "value":"stale"}], "excludes":[{"field":"schema.contract_mode", "op":"eq", "value":"pinned"}], "required_capabilities":[CAP]},
                      "dependencies":[{"id":TOOL, "version":"1", "purpose":"validity"}], "source_refs":[SOURCE], "evidence_refs":[evidence_id],
                      "policy_ref":POLICY, "required_extensions":[], "extensions":{}}
            owner = (TARGET["workspace_id"], origin["producer_id"], lesson["lesson_id"])
            base = s.inbox.heads.get(owner)
            output = {"output_id":"urn:demo:output:"+n, "kind":"lesson", "intent":"revise" if base else "create",
                      "record":lesson, "artifact_refs":[], "evidence_refs":[{"id":evidence_id, "version":"1"}]}
            if base:
                lesson["previous_revision"], output["base_revision_id"] = base, base
            adapter, input_ref = {"id":"urn:demo:adapter:trace-reflection", "version":"1"}, {"id":evidence_id, "version":"1"}
            submission = {"submission_version":"0.1", "type":"ProducerSubmission", "submission_id":"urn:demo:submission:"+n, "adapter":adapter,
                          "producer_run":{"run_id":source_run_id, "attempt_id":source_run_id+":attempt:1", "method":deepcopy(METHOD), "input_manifest_ref":input_ref},
                          "batch_sequence":0, "final":True, "outputs":[output], "reported_results":[]}
            manifest = RunManifest(publisher_id="urn:demo:principal:producer", producer_id=origin["producer_id"], target=deepcopy(TARGET),
                run_id=source_run_id, attempt_id=source_run_id+":attempt:1", method=deepcopy(METHOD), input_manifest_ref=input_ref, origin=origin,
                source_closure=frozenset({SOURCE}), evidence_closure=frozenset({evidence_id}), evidence_versions={evidence_id:"1"},
                policy_ref=POLICY, namespaces={key:"urn:demo:"+key+":" for key in ("submission", "output", "lesson", "revision")},
                allowed_adapters=frozenset({(adapter["id"], adapter["version"])}), artifact_snapshots={}, report_snapshots={}, can_submit=True)
            s.producer_runs[source_run_id] = {"manifest":manifest, "expected_record":deepcopy(lesson), "consumer_run_id":run_id}
            s.runs[run_id] = {"owner":"runtime", "step":0, "selected_tool":TOOL}
            s.probes[run_id] = RuntimeProbe()
            return {"run_id":run_id, "source_run_id":source_run_id, "evidence_id":evidence_id, "trace":trace, "submission":submission}
        return self.transaction(work)

    def ingest(self, actor, raw):
        self.require(actor, "produce")
        def work(s):
            run_id = json.loads(raw)["producer_run"]["run_id"]
            if run_id not in s.producer_runs:
                raise ProtocolError("Unregistered producer run")
            receipt = s.inbox.ingest(raw, trusted_manifest=s.producer_runs[run_id]["manifest"],
                                     authorize=lambda t,p,r:self.authorize(s, actor, t,p,r), now=NOW)
            for output in receipt["outputs"]:
                if output["kind"] == "lesson":
                    s.revisions.ingest(s.inbox.revisions[output["revision_id"]])
            return receipt
        return self.transaction(work)  # Inbox + canonical Registry commit together.

    def adopt(self, actor, revision_id, expected_slot_generation):
        self.require(actor, "review")
        if type(expected_slot_generation) is not int or expected_slot_generation < 0:
            raise ProtocolError("Serving slot generation must be a nonnegative integer")
        def work(s):
            lesson = s.revisions.records[revision_id]
            key = self.slot_key(lesson, TARGET, ENV)
            prior = s.slots.get(key, {"generation":0})
            if prior["generation"] != expected_slot_generation:
                raise ProtocolError("Serving slot CAS conflict")
            if any(not s.evidence.get(ref, {}).get("valid") for ref in lesson["evidence_refs"]):
                raise ProtocolError("Candidate evidence is invalid")
            if not self.authorize(s, actor, TARGET, POLICY, [revision_id, *lesson["source_refs"], *lesson["evidence_refs"]]):
                raise HTTPException(403, "Candidate derived-use permission denied")
            producer_run = s.producer_runs[lesson["origin"]["run_id"]]
            if not strict_json_equal(lesson, producer_run["expected_record"]):
                raise ProtocolError("Demo evaluator only supports the verified trace template")
            checks, context = [], json.loads(self.context(s,"runtime",producer_run["consumer_run_id"]))
            for status, mode, expected in (("stale","dynamic","match"), ("current","dynamic","no_match"), ("stale","pinned","no_match")):
                context["attributes"].update({"schema.contract_status":status, "schema.contract_mode":mode})
                checks.append(applicability_result(lesson,context) == expected)
            if not all(checks):
                raise ProtocolError("Demo applicability contract check failed")
            aid = "urn:demo:assessment:"+str(len(s.assessments)+1)
            assessment = {"protocol_version":"0.1", "type":"Assessment", "assessment_id":aid, "revision_id":revision_id,
                "created_at":NOW.isoformat(), "assessor_id":"urn:demo:assessor:template-check", "assessor_version":"1",
                "kind":"deterministic_test", "basis":"observational", "result":"supports", "target":deepcopy(TARGET),
                "environment":deepcopy(ENV), "evidence_refs":lesson["evidence_refs"],
                "metrics":[{"name":"template_contract_checks", "value":len(checks), "unit":"checks"}]}
            validate_record(assessment)
            s.assessments[aid], s.assessment_valid[aid] = assessment, True
            bid = "urn:demo:binding:"+str(len(s.bindings._records)+1)
            candidate = {"protocol_version":"0.1", "type":"AdoptionBinding", "binding_id":bid, "revision_id":revision_id,
                "target":deepcopy(TARGET), "environment":deepcopy(ENV), "generation":0, "decision":"candidate",
                "serving_state":"inactive", "assessment_refs":[], "policy_ref":POLICY}
            s.bindings.create(candidate)
            active = {**candidate, "generation":1, "decision":"approved", "serving_state":"active", "assessment_refs":[aid]}
            authority = TrustedDecisionContext("urn:demo:principal:reviewer", True, True,
                        frozenset({(TARGET["workspace_id"], TARGET["app_id"])}), can_manage_state=True)
            s.bindings.update(active, 0, trusted_decision=authority, trusted_assessment=s.assessments.get)
            s.slots[key] = {"binding_id":bid, "revision_id":revision_id, "generation":prior["generation"]+1}
            return {"binding":active, "assessment":assessment, "slot":s.slots[key]}
        return self.transaction(work)

    def context(self, s, actor, run_id):
        run = self.owned_run(s, actor, run_id)
        return json.dumps({"profile":PROFILE, "target":TARGET, "environment":ENV,
            "attributes":{"task.family":"structured_data_query", "schema.contract_status":"stale", "schema.contract_mode":"dynamic"},
            "capabilities":[CAP], "capabilities_complete":True,
            "runtime":{"principal_id":actor, "agent_instance_id":"urn:demo:runtime:"+actor, "task_id":run_id+":task",
                       "step_id":run_id+":step:"+str(run["step"]), "selected_tool":run["selected_tool"]}}, separators=(",", ":")).encode()

    def shared(self, s, actor, run_id):
        return {"run_id":run_id, "consumer_mode":"executor_guidance", "trigger":"before_tool", "recipe_version":"demo-advisory-slot-1",
            "now":NOW, "token_counter":mock_whitespace_counter, "tokenizer_version":"mock-whitespace-NOT-model-tokens",
            "trusted_revision":lambda key:deepcopy(s.revisions.records.get(key)), "trusted_binding":lambda key:self.effective_binding(s,key),
            "authorize":lambda t,p,r:self.authorize(s,actor,t,p,r), "dependency_version":s.dependencies.get,
            "current_permission_epoch":lambda target:"demo-epoch-1"}

    def assemble(self, s, actor, run_id):
        if s.retrieval_unavailable:
            raise HTTPException(503, "Scripted retrieval outage")
        refs = [{"revision_id":slot["revision_id"], "binding_id":slot["binding_id"]} for _,slot in sorted(s.slots.items())
                if self.effective_binding(s, slot["binding_id"]) is not None]
        packet_id = "urn:demo:packet:"+str(len(s.packets)+1)
        packet = compose(refs, self.context(s,actor,run_id), packet_id=packet_id, ttl_seconds=60, token_budget=10000,
                         **self.shared(s,actor,run_id))
        s.packets[packet_id], s.packet_owners[packet_id] = packet, (actor,run_id)
        return packet

    def inject(self, s, actor, run_id, packet_id):
        if s.packet_owners.get(packet_id) != (actor, run_id):
            raise HTTPException(403, "Packet issuance belongs to another runtime/run")
        iid = "urn:demo:injection:"+str(len(s.injections)+1)
        result = consume(s.packets[packet_id], self.context(s,actor,run_id), trusted_packet=s.packets.get,
                         current_token_budget=10000, event_id=iid+":exposed", event_source="urn:demo:runtime:"+actor,
                         **self.shared(s,actor,run_id))
        if result["text"]:
            s.probes[run_id].write(result["text"],packet_id,iid)
            event = result["exposure_event"]
            event["observation_basis"] = "Local RuntimeProbe advisory slot written; no model invocation or application inference."
            s.injections[iid] = {"principal":actor, "run_id":run_id, "packet_id":packet_id, "lesson_refs":event["lesson_refs"],
                "step":s.runs[run_id]["step"], "target":deepcopy(TARGET), "slot_sha256":sha256(result["text"].encode()).hexdigest(),
                "context_fingerprint":s.packets[packet_id]["context_fingerprint"],
                "binding_generations":{item["binding_id"]:item["binding_generation"] for item in s.packets[packet_id]["items"]}}
            s.events.ingest(event)  # After the stable advisory slot was actually written.
        return {"status":"injected" if result["text"] else "empty", "packet_id":packet_id,
                "injection_id":iid if result["text"] else None, "revision_ids":[x["revision_id"] for x in s.packets[packet_id]["items"]],
                "slot_sha256":sha256(s.probes[run_id].advisory_slot.encode()).hexdigest()}

    def refresh(self, actor, run_id):
        return self.runtime_boundary(actor,run_id,lambda s:self.inject(s,actor,run_id,self.assemble(s,actor,run_id)["packet_id"]))

    def consume_cached(self, actor, run_id, packet_id):
        return self.runtime_boundary(actor,run_id,lambda s:self.inject(s,actor,run_id,packet_id))

    def advance(self, actor, run_id):
        self.require(actor,"runtime")
        def work(s):
            run = self.owned_run(s,actor,run_id)
            run["step"] += 1
            s.probes[run_id].clear()
            return {"step":run["step"]}
        return self.transaction(work)

    def retract(self, actor, kind, ref):
        self.require(actor,"review")
        def work(s):
            if kind == "evidence":
                s.evidence[ref]["valid"] = False
            elif kind == "assessment":
                s.assessment_valid[ref] = False
            elif kind == "source":
                s.blocked_refs.add(ref)
            else:
                raise ProtocolError("Unknown retraction kind")
            return {"retracted":ref}
        return self.transaction(work)

    def tool_action(self, actor, run_id, action, field_name=None):
        self.require(actor,"runtime")
        with self.lock:
            self.owned_run(self.state,actor,run_id)
            cached = self.state.probes[run_id].packet_id
            return self.runtime_boundary(actor,run_id,lambda s:self._tool_action(s,actor,run_id,action,field_name,cached))

    def _tool_action(self, s, actor, run_id, action, field_name, cached):
        if s.tools_allowed.get(actor) is not True:
            raise HTTPException(403, "Independent tool action authorization denied")
        guidance = "baseline_no_packet"
        if cached is not None:
            try:
                self.inject(s,actor,run_id,cached)
                guidance = "revalidated"
            except ProtocolError:
                guidance = "baseline_ineligible"  # Continue only under the separate tool grant.
        tool = TinyQueryTool()
        try:
            value = tool.inspect() if action == "inspect" else tool.query(field_name) if action == "query" else None
            if action not in {"inspect","query"}:
                raise ProtocolError("Unknown tool action")
            outcome = {"result":"success", "value":value}
        except KeyError:
            outcome = {"result":"failure", "error":"unknown_field"}
        ref = "urn:demo:task-outcome:"+str(len(s.task_outcomes)+1)
        probe = s.probes[run_id]
        record = {"type":"TaskOutcome", "run_id":run_id, "principal":actor, "action":action, "guidance_status":guidance,
                  "injection_id":probe.injection_id, "packet_id":probe.packet_id, "step":s.runs[run_id]["step"], **outcome}
        s.task_outcomes[ref] = record
        # Zero-lesson outcomes remain evidence, never an empty KLIP UsageEvent.
        s.evidence[ref] = {"version":"1", "valid":True, "run_id":run_id, "outcome":record}
        return {"evidence_ref":ref, **record}

    def usage(self, actor, body):
        self.require(actor,"runtime")
        def work(s):
            event, iid = body["event"], body["injection_id"]
            validate_record(event)
            receipt = s.injections.get(iid)
            if receipt is None or receipt["principal"] != actor:
                raise HTTPException(403,"Unowned injection observation")
            self.owned_run(s,actor,receipt["run_id"])
            if (event["stage"] != "outcome" or event["event_id"] != iid+":outcome" or event["source"] != "urn:demo:runtime:"+actor
                or event["run_id"] != receipt["run_id"] or not strict_json_equal(event["target"],TARGET)
                or event["selection_set_id"] != receipt["packet_id"] or not strict_json_equal(event["lesson_refs"],receipt["lesson_refs"])):
                raise ProtocolError("Usage subject differs from actual injection receipt")
            observations = [s.task_outcomes.get(ref) for ref in event["outcome"]["evidence_refs"]]
            if any(item is None or item["run_id"] != receipt["run_id"] or item["injection_id"] != iid
                   or item["packet_id"] != receipt["packet_id"] or item["step"] != receipt["step"] for item in observations):
                raise ProtocolError("Outcome evidence is not associated with this actual injection")
            results = {item["result"] for item in observations}
            expected = next(iter(results)) if len(results) == 1 else "partial"
            if event["outcome"]["result"] != expected:
                raise ProtocolError("Outcome result differs from server-observed tool results")
            return {"inserted":s.events.ingest(event)}
        return self.transaction(work)


def create_app():
    app, service = FastAPI(title="KLIP LOCAL contract walkthrough"), DemoService()
    app.state.service = service
    def actor(x_demo_principal: str = Header()):
        if x_demo_principal not in ROLES:
            raise HTTPException(401,"Unknown MOCK demo principal")
        return x_demo_principal
    @app.exception_handler(ProtocolError)
    async def invalid(request, exc):
        return JSONResponse(status_code=409,content={"detail":str(exc)})
    @app.exception_handler(KeyError)
    async def missing(request, exc):
        return JSONResponse(status_code=404,content={"detail":"Unknown demo record"})
    @app.post("/demo/runs")
    def produce(who=Depends(actor)):
        return service.produce(who)
    @app.post("/producer/submissions")
    async def ingest(request:Request, who=Depends(actor)):
        return service.ingest(who,await request.body())
    @app.post("/review/adopt/{revision_id:path}")
    def adopt(revision_id:str, body:dict=Body(), who=Depends(actor)):
        return service.adopt(who,revision_id,body["expected_slot_generation"])
    @app.post("/review/retract")
    def retract(body:dict=Body(), who=Depends(actor)):
        return service.retract(who,body["kind"],body["ref"])
    @app.post("/runtime/usage")
    def usage(body:dict=Body(), who=Depends(actor)):
        return service.usage(who,body)
    @app.post("/runtime/{run_id}/refresh")
    def refresh(run_id:str, who=Depends(actor)):
        return service.refresh(who,run_id)
    @app.post("/runtime/{run_id}/consume/{packet_id}")
    def consume_cached(run_id:str,packet_id:str,who=Depends(actor)):
        return service.consume_cached(who,run_id,packet_id)
    @app.post("/runtime/{run_id}/step")
    def step(run_id:str,who=Depends(actor)):
        return service.advance(who,run_id)
    @app.post("/runtime/{run_id}/tool")
    def tool(run_id:str,body:dict=Body(),who=Depends(actor)):
        return service.tool_action(who,run_id,body["action"],body.get("field"))
    return app
