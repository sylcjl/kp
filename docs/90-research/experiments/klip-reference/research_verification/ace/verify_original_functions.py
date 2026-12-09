"""Offline ACE source-behavior audit. No model weights, API calls, or setup scripts.

The AST loader selects original, unchanged definitions from pinned source files.
For analyzer tests only, embeddings and LLM responses are explicit fixtures.
These are behavior checks, not a reproduction of the paper's benchmark.
"""
from __future__ import annotations

import ast
import contextlib
import hashlib
import io
import itertools
import json
import re
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

ROOT = Path(__file__).resolve().parent
UPSTREAM = ROOT / 'upstream'
REPEATS = 5


def source_namespace(relative, names, extra=None):
    path = UPSTREAM / relative
    tree = ast.parse(path.read_text())
    definitions = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name in names]
    assert {n.name for n in definitions} == set(names)
    namespace = dict(re=re, json=json, np=np, Any=Any, Dict=Dict, List=List,
                     Optional=Optional, Tuple=Tuple, DEDUP_AVAILABLE=True)
    namespace.update(extra or {})
    exec(compile(ast.Module(body=definitions, type_ignores=[]), str(path), 'exec'), namespace)
    return namespace


def verify_sources():
    manifest = json.loads((ROOT / 'sources.json').read_text())
    for item in manifest['sources']:
        body = (UPSTREAM / item['path']).read_bytes()
        blob = hashlib.sha1(b'blob ' + str(len(body)).encode() + b'\0' + body).hexdigest()
        assert blob == item['git_blob_sha'], item['path']
    return len(manifest['sources'])


class MockCompletion:
    def __init__(self, mode):
        self.mode = mode

    def create(self, **kwargs):
        if self.mode == 'raise':
            raise RuntimeError('fixture: no LLM available')
        if self.mode == 'malformed':
            text = 'fixture: unparsable response'
        elif self.mode == 'forged':
            text = '[invented-id] helpful=999 harmful=0 :: fixture merged content'
        else:
            prompt = kwargs['messages'][0]['content']
            identifier = re.search(r'Keep the ID from the first entry: \[([^\]]+)\]', prompt).group(1)
            helpful, harmful = re.search(r'Use combined counts: helpful=(\d+) harmful=(\d+)', prompt).groups()
            text = f'[{identifier}] helpful={helpful} harmful={harmful} :: fixture merged content'
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=text))])


def analyzer(mode='valid', vectors=None):
    ns = source_namespace('ace/core/bulletpoint_analyzer.py', ['parse_playbook_line', 'BulletpointAnalyzer'])
    client = SimpleNamespace(chat=SimpleNamespace(completions=MockCompletion(mode)))
    instance = ns['BulletpointAnalyzer'](client, 'offline-fixture-model')
    # Only this expensive dependency boundary is replaced. Original analyze/group/merge run unchanged.
    instance._compute_embeddings = lambda bullets: np.array(vectors if vectors is not None else [[1., 0.]] * len(bullets))
    return instance, ns


def run_once():
    results = []
    slug = source_namespace('utils.py', ['get_section_slug'])['get_section_slug']
    play = source_namespace('playbook_utils.py', ['parse_playbook_line', 'format_playbook_line',
                            'update_bullet_counts', 'apply_curator_operations', 'extract_json_from_text'],
                            {'get_section_slug': slug})
    base = '## COMMON MISTAKES TO AVOID\n[err-00001] helpful=1 harmful=0 :: First instruction.'
    apply = play['apply_curator_operations']

    deleted, next_id = apply(base, [{'type': 'DELETE', 'bullet_id': 'err-00001'}], 2)
    assert deleted == base and next_id == 2
    results.append({'case': 'unsupported_delete_is_noop', 'observed': 'Original bullet retained; next ID unchanged.'})

    op = {'type': 'ADD', 'section': 'COMMON MISTAKES TO AVOID', 'content': 'Another instruction.'}
    once, n1 = apply(base, [op], 2)
    twice, n2 = apply(once, [op], n1)
    assert twice.count('Another instruction.') == 2 and n2 == 4
    results.append({'case': 'add_retry_not_idempotent', 'observed': 'Same operation replay creates err-00002 and err-00003.'})

    tags = [{'id': 'err-00001', 'tag': 'helpful'}]
    updated = play['update_bullet_counts'](play['update_bullet_counts'](base, tags), tags)
    assert 'helpful=3' in updated
    results.append({'case': 'counter_retry_not_idempotent', 'observed': 'Replayed helpful tags increment 1 → 3.'})

    pair = ('## COMMON MISTAKES TO AVOID\n'
            '[err-00001] helpful=1 harmful=4 :: First instruction.\n'
            '[err-00002] helpful=8 harmful=0 :: Complementary condition to preserve.')
    for mode in ('malformed', 'raise'):
        item, _ = analyzer(mode)
        result = item.analyze(pair, merge=True)
        assert 'err-00002' not in result and 'helpful=1 harmful=4' in result
        results.append({'case': f'merge_{mode}_drops_other_sources',
                        'observed': 'Only first bullet remains; second text and its counters are not retained.'})

    item, _ = analyzer('forged')
    result = item.analyze(pair, merge=True)
    assert '[invented-id] helpful=999 harmful=0' in result
    results.append({'case': 'merge_accepts_llm_identity_and_counters',
                    'observed': 'Regex-valid output changed ID and helpful count to fixture values.'})

    order_outputs = []
    bullet_lines = pair.splitlines()[1:]
    for perm in itertools.permutations(bullet_lines):
        item, _ = analyzer()
        result = item.analyze('## COMMON MISTAKES TO AVOID\n' + '\n'.join(perm), merge=False)
        parsed = [item for line in result.splitlines() if (item := play['parse_playbook_line'](line))]
        assert len(parsed) == 1
        order_outputs.append(parsed[0]['id'])
    assert len(set(order_outputs)) == 2
    results.append({'case': 'dedup_keep_first_order_dependence', 'observed': order_outputs,
                    'note': 'Counters do not select the retained item in simple dedup mode.'})

    # Cosine(A,C)=cosine(B,C)=sqrt(3)/2 > .85; cosine(A,B)=.5.
    vectors = [[1., 0.], [.5, np.sqrt(3)/2], [np.sqrt(3)/2, .5]]
    triple = '## OTHERS\n' + '\n'.join(f'[misc-{i:05d}] helpful=1 harmful=0 :: fixture {i}' for i in range(1, 4))
    item, _ = analyzer(vectors=vectors)
    _, bullets, _ = item._parse_playbook(triple)
    groups = item._find_similar_groups(bullets, np.array(vectors), .85)
    indices = [g['indices'] for g in groups]
    assert indices == [[0, 2], [1, 2]]
    output = item.analyze(triple, threshold=.85, merge=True)
    merged = [p for line in output.splitlines() if (p := play['parse_playbook_line'](line))]
    assert sum(p['helpful'] for p in merged) == 4
    results.append({'case': 'overlapping_similarity_groups', 'observed': indices,
                    'helpful_before': 3, 'helpful_after_fixture_merges': 4,
                    'note': 'Synthetic vectors establish algorithm behavior, not natural language similarity accuracy.'})

    item, ns = analyzer()
    ns['DEDUP_AVAILABLE'] = False
    assert item.analyze(pair) == pair
    results.append({'case': 'missing_dedup_dependencies_preserve_input', 'observed': 'Analyzer returns original playbook unchanged.'})

    curator_ns = source_namespace('ace/core/curator.py', ['Curator'],
                                 {'extract_json_from_text': play['extract_json_from_text']})
    curator = curator_ns['Curator'].__new__(curator_ns['Curator'])
    malformed = {'reasoning': 'fixture summary', 'operations': [{'type': 'ADD', 'section': [], 'content': {'x': 1}}]}
    validated = curator._extract_and_validate_operations(json.dumps(malformed))
    assert validated == malformed
    results.append({'case': 'add_validator_checks_presence_not_field_types',
                    'observed': 'List section and object content pass _extract_and_validate_operations.'})
    return results


def main():
    sources_checked = verify_sources()
    runs = []
    captured = io.StringIO()
    with contextlib.redirect_stdout(captured):
        for _ in range(REPEATS):
            runs.append(run_once())
    assert all(run == runs[0] for run in runs)
    result = {
        'repository': 'ace-agent/ace', 'commit': '82709de050e1db6e6ef2f07bcb0393560b94992a',
        'source_blobs_verified': sources_checked, 'python': sys.version.split()[0], 'numpy': np.__version__,
        'repeat_count': REPEATS, 'cases_per_repeat': len(runs[0]),
        'all_behavior_checks_matched': True, 'all_repeats_identical': True,
        'method': 'Original AST definitions; synthetic normalized embeddings; fixture LLM responses; no network or credentials.',
        'limitations': 'No real embedding/LLM run; no benchmark-performance, task efficacy, or production-integration claim.',
        'cases': runs[0],
    }
    (ROOT / 'results.json').write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
    (ROOT / 'run.log').write_text(captured.getvalue())
    print(json.dumps({k: result[k] for k in ['repeat_count', 'cases_per_repeat', 'all_behavior_checks_matched', 'all_repeats_identical']}))


if __name__ == '__main__':
    main()
