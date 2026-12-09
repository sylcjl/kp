"""Offline deterministic checks of original ExpeL rule operations; no model run."""
from __future__ import annotations
import ast
import hashlib
import itertools
import json
import re
import sys
from pathlib import Path
from typing import List, Tuple

ROOT = Path(__file__).resolve().parent
REPEATS = 5


def load_functions():
    manifest = json.loads((ROOT / 'sources.json').read_text())
    for item in manifest['sources']:
        body = (ROOT / 'upstream' / item['path']).read_bytes()
        blob = hashlib.sha1(b'blob ' + str(len(body)).encode() + b'\0' + body).hexdigest()
        assert blob == item['git_blob_sha'], item['path']
    path = ROOT / 'upstream/agent/expel.py'
    tree = ast.parse(path.read_text())
    names = {'parse_rules', 'retrieve_rule_index', 'is_existing_rule', 'update_rules'}
    nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
    assert {n.name for n in nodes} == names
    namespace = dict(re=re, List=List, Tuple=Tuple)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), 'exec'), namespace)
    return namespace, len(manifest['sources'])


def run_once(ns):
    update = ns['update_rules']
    rule = 'Use parameterized SQL.'
    results = []
    added = update([], [('ADD', rule)])
    assert added == [(rule, 2)]
    agreed = update(added.copy(), [('AGREE 1', rule)])
    assert agreed == [(rule, 3)]
    first_remove = update(added.copy(), [('REMOVE 1', rule)])
    second_remove = update(first_remove.copy(), [('REMOVE 1', rule)])
    assert first_remove == [(rule, 1)] and second_remove == []
    results.append({'case': 'counter_based_removal', 'observed': {'add': 2, 'agree_after_add': 3, 'remove_after_add': 1, 'second_remove': 'absent'}})

    removed_full = update(added.copy(), [('REMOVE 1', rule)], list_full=True)
    assert removed_full == []
    results.append({'case': 'capacity_changes_remove_strength', 'observed': 'count 2 survives one ordinary REMOVE but is deleted with list_full=True.'})

    extended = rule + ' Also enforce tenant scope.'
    outcome = update(added.copy(), [('ADD', extended)])
    assert outcome == added
    results.append({'case': 'substring_dedup_discards_extension', 'observed': 'ADD containing existing text plus an additional condition is ignored.'})

    duplicate = update([], [('ADD', rule), ('ADD', rule)])
    assert duplicate == [(rule, 2), (rule, 2)]
    results.append({'case': 'same_batch_duplicate_adds', 'observed': 'Two identical ADDs in one empty-base batch both survive.'})

    replay = update(update(added.copy(), [('AGREE 1', rule)]), [('AGREE 1', rule)])
    assert replay == [(rule, 4)]
    results.append({'case': 'agree_retry_not_idempotent', 'observed': 'Repeated identical AGREE moves count 2 → 4.'})

    unusual_index = update([(rule, 2), ('Preserve a backup.', 2)], [('EDIT 0', 'Validate the target.')])
    assert ('Validate the target.', 3) in unusual_index and ('Preserve a backup.', 2) not in unusual_index
    results.append({'case': 'zero_edit_index_changes_last_rule', 'observed': 'EDIT 0 reaches Python index −1 and rewrites the last rule.'})

    permutations = []
    for ops in itertools.permutations([('ADD', rule), ('ADD', extended)]):
        state = []
        for op in ops:
            state = update(state, [op])
        permutations.append(state)
    assert len(permutations[0]) == 1 and len(permutations[1]) == 2
    results.append({'case': 'sequential_add_order_changes_rule_set', 'observed': permutations})

    assert ns['parse_rules']('ADD: Keep incomplete text') == []
    assert ns['parse_rules']('AGREE 1: Use parameterized SQL.') == [('AGREE 1', rule)]
    results.append({'case': 'parser_requires_terminal_period', 'observed': 'A standalone incomplete sentence is omitted.'})

    parser_output = ns['parse_rules']('ADD: Use parameterized SQL.\nADD: Keep incomplete text\nAGREE 1: Use parameterized SQL.')
    assert parser_output == [('ADD', rule), ('ADD', rule)]
    results.append({'case': 'parser_cross_line_operation_misattribution', 'observed': parser_output,
                    'note': 'The optional prefix regex includes whitespace; the incomplete ADD line absorbs the following AGREE label.'})
    return results


def main():
    namespace, count = load_functions()
    runs = [run_once(namespace) for _ in range(REPEATS)]
    assert all(run == runs[0] for run in runs)
    result = {'repository': 'LeapLabTHU/ExpeL', 'commit': 'e41ec9a24823e7b560c561ab191441b56d9bcefc',
              'source_blobs_verified': count, 'python': sys.version.split()[0], 'repeat_count': REPEATS,
              'cases_per_repeat': len(runs[0]), 'all_behavior_checks_matched': True, 'all_repeats_identical': True,
              'method': 'Unchanged original pure functions selected by AST; synthetic rule operations; no network or credentials.',
              'limitations': 'No original agent/task benchmark run. Counters represent operation history, not causal task efficacy.',
              'cases': runs[0]}
    (ROOT / 'results.json').write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps({k: result[k] for k in ['repeat_count', 'cases_per_repeat', 'all_behavior_checks_matched', 'all_repeats_identical']}))


if __name__ == '__main__':
    main()
