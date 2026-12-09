"""Record a complete local HTTP/ASGI walkthrough; no LLM or external network."""
from copy import deepcopy
import json
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'reference'))
from fastapi.testclient import TestClient
from vertical_slice import create_app, NOW, TARGET


def main():
    app = create_app()
    client, records = TestClient(app), []

    def post(label, path, body=None, actor='runtime', status=200):
        response = client.post(path, json=body, headers={'X-Demo-Principal': actor})
        if response.status_code != status:
            raise RuntimeError(f'{label}: {response.status_code}: {response.text}')
        payload = response.json()
        records.append({'stage': label, 'principal': actor, 'path': path,
                        'http_status': response.status_code, 'response': payload})
        return payload

    produced = post('capture_and_produce', '/demo/runs', actor='producer')
    submitted = post('admit_into_canonical_registry', '/producer/submissions', produced['submission'], actor='producer')
    rid, run_id = submitted['outputs'][0]['revision_id'], produced['run_id']
    before = post('candidate_not_servable', f'/runtime/{run_id}/refresh')
    assert before['status'] == 'empty'
    adoption = post('independent_demo_review_and_slot', '/review/adopt/' + rid,
                    {'expected_slot_generation': 0}, actor='reviewer')
    injected = post('compose_consume_commit_runtime_slot', f'/runtime/{run_id}/refresh')
    state = app.state.service.state
    packet = deepcopy(state.packets[injected['packet_id']])
    exact = state.revisions.records[rid]
    assert exact == produced['submission']['outputs'][0]['record']
    assert exact['origin']['run_id'] == produced['source_run_id'] != packet['run_id']
    assert packet['items'][0]['revision_id'] == rid
    # The scripted driver supplies the action; no model chooses or reads it.
    observed = post('scripted_tool_boundary_revalidation', f'/runtime/{run_id}/tool',
                    {'action': 'query', 'field': 'net_total'})
    iid = observed['injection_id']
    receipt = app.state.service.state.injections[iid]
    usage = {'injection_id': iid, 'event': {
        'protocol_version': '0.1', 'type': 'UsageEvent', 'event_id': iid + ':outcome',
        'source': 'urn:demo:runtime:runtime', 'occurred_at': NOW.isoformat(),
        'run_id': run_id, 'target': deepcopy(TARGET), 'stage': 'outcome',
        'selection_set_id': receipt['packet_id'], 'lesson_refs': deepcopy(receipt['lesson_refs']),
        'observation_basis': 'Scripted local dictionary query; no model use or causal attribution.',
        'outcome': {'scope': 'bundle', 'result': observed['result'], 'evidence_refs': [observed['evidence_ref']]}}}
    post('receipt_bound_outcome', '/runtime/usage', usage)
    post('idempotent_outcome_replay', '/runtime/usage', usage)
    post('retract_supporting_assessment', '/review/retract',
         {'kind': 'assessment', 'ref': adoption['assessment']['assessment_id']}, actor='reviewer')
    post('cached_packet_blocked', f'/runtime/{run_id}/consume/{packet["packet_id"]}', status=409)
    assert app.state.service.state.probes[run_id].advisory_slot == ''
    baseline = post('authorized_baseline_with_no_lesson_association', f'/runtime/{run_id}/tool', {'action': 'inspect'})
    assert baseline['injection_id'] is None
    report = {
        'report_date': '2026-12-09', 'scope': 'In-process ASGI contract demonstration only',
        'source_run_id': produced['source_run_id'], 'consumer_run_id': run_id, 'revision_id': rid,
        'same_admitted_revision_reached_runtime': True, 'source_and_consumer_runs_differ': True,
        'issued_packet': packet, 'actual_runtime_receipt': deepcopy(receipt), 'steps': records,
        'final_advisory_slot_empty': app.state.service.state.probes[run_id].advisory_slot == '',
        'model_calls': 0, 'external_service_calls': 0,
        'limits': ['Mock principals, memory state, fixed time, mock whitespace tokenizer.',
                   'Scripted actions do not interpret lesson language; tool result is not a business-task efficacy measure.',
                   'No actual LangGraph/ADK/PDP/DB integration or causal benefit measurement.']}
    path = ROOT / 'walkthrough_trace.json'
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({k: report[k] for k in ('source_run_id', 'consumer_run_id', 'revision_id',
                     'same_admitted_revision_reached_runtime', 'final_advisory_slot_empty', 'model_calls')}, ensure_ascii=False))
    print(f'{len(records)} observed HTTP stages written to {path.name}')


if __name__ == '__main__':
    main()
