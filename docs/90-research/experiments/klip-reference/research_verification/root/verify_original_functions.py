"""Run isolated upstream pure functions; no LLM calls or benchmark claims.

Original source files are NOT bundled here. Fetch the pinned paths in sources.json
into --source-dir, then this runner verifies their Git blob IDs before parsing.
Only named function definitions are compiled; upstream module initializers,
SDK imports, installers and network operations are not executed.
"""
from __future__ import annotations
import argparse
import ast
from collections import defaultdict
import hashlib
import json
import logging
import math
from pathlib import Path
import random
from types import SimpleNamespace
from typing import Dict, List
import unittest

BASE = Path(__file__).resolve().parent

def load_function(path, name, namespace):
    source = path.read_bytes()
    manifest = json.loads((BASE / 'sources.json').read_text())
    row = next(x for x in manifest['sources'] if x['local_name'] == path.name)
    digest = hashlib.sha1(b'blob ' + str(len(source)).encode() + b'\0' + source).hexdigest()
    if digest != row['git_blob_sha']:
        raise ValueError(f'Source integrity mismatch: {path.name}')
    tree = ast.parse(source.decode('utf-8'))
    nodes = [x for x in tree.body if isinstance(x, ast.FunctionDef) and x.name == name]
    if len(nodes) != 1:
        raise ValueError(f'Expected exactly one function {name}')
    module = ast.Module(body=nodes, type_ignores=[])
    exec(compile(module, str(path), 'exec'), namespace)
    return namespace[name]

class UpstreamMechanismTests(unittest.TestCase):
    def test_late_reward_reaches_earlier_updates(self):
        self.assertEqual(advantage([[0, 0, 1], [0, 0, 0], [0, 0, 0]], zscore=False)[0], [1, 1, 1])
        self.assertEqual(advantage([[0, 0, 1], [0, 0, 0], [0, 0, 0]], zscore=False, credit='next')[0], [0, 0, 1])

    def test_no_reward_difference_gives_no_signal(self):
        self.assertEqual(advantage([[1, 0], [1, 0]]), [[0, 0], [0, 0]])

    def test_gamma_zero_reduces_to_next_task_credit(self):
        for seed in range(100):
            rng = random.Random(seed)
            rewards = [[rng.random() for _ in range(6)] for _ in range(4)]
            self.assertEqual(advantage(rewards, gamma=0), advantage(rewards, credit='next'))

    def test_suffix_reference_over_100_seeds(self):
        for seed in range(100):
            rng = random.Random(seed)
            rewards = [[rng.randint(0, 1) for _ in range(8)] for _ in range(4)]
            got = advantage(rewards, zscore=False)
            residual = [[rewards[g][k] - sum(rewards[h][k] for h in range(4) if h != g) / 3
                         for k in range(8)] for g in range(4)]
            for g in range(4):
                for k in range(8):
                    self.assertAlmostEqual(got[g][k], sum(residual[g][k:]))

    def test_trajectory_credit_does_not_identify_one_update(self):
        result = advantage([[1, 0, 1], [0, 0, 0]], credit='trajectory')
        self.assertEqual(len(set(result[0])), 1)

    def test_single_rollout_rejected(self):
        with self.assertRaises(ValueError):
            advantage([[1, 0, 1]])

    def samples(self):
        return [SimpleNamespace(group_index=g, index=t, metadata={'update_index':u},
                                reward=float((g+t+u)%2), remove_sample=False)
                for g in range(2) for t in range(3) for u in range(3)]

    def test_reward_hook_invariant_to_100_input_shuffles(self):
        args = SimpleNamespace(notetaker_k=3, notetaker_gamma=1.0, notetaker_credit='causal')
        original = self.samples()
        _, base = post_process(args, original)
        expected = {(s.group_index,s.index,s.metadata['update_index']):a for s,a in zip(original,base)}
        for seed in range(100):
            samples = list(original)
            random.Random(seed).shuffle(samples)
            _, result = post_process(args, samples)
            actual = {(s.group_index,s.index,s.metadata['update_index']):a for s,a in zip(samples,result)}
            self.assertEqual(actual, expected)

    def test_removed_trajectory_is_not_partially_credited(self):
        args = SimpleNamespace(notetaker_k=3)
        samples = self.samples()
        samples[0].remove_sample = True
        _, values = post_process(args, samples)
        self.assertEqual(values[:3], [0,0,0])

    def test_reasoningbank_select_memory_allows_same_task_if_screening_returns_it(self):
        # Documents behavior, not a full-pipeline exploit or blanket paper critique.
        ns = {'List':List, 'Dict':Dict, 'logger':logging.getLogger('upstream-test'),
              'screening':lambda **kw:([('same-task',99.0)],['same-task'])}
        select = load_function(SOURCE_DIR/'reasoningbank_memory.py', 'select_memory', ns)
        same = {'task_id':'same-task','memory':'fixture only'}
        self.assertEqual(select(1,[same], 'new query',task_id='same-task'), [same])

    def test_reasoningbank_empty_screening_returns_empty_mapping(self):
        ns = {'List':List, 'Dict':Dict, 'logger':logging.getLogger('upstream-test'),
              'screening':lambda **kw:([],[])}
        select = load_function(SOURCE_DIR/'reasoningbank_memory.py', 'select_memory', ns)
        self.assertEqual(select(3,[], 'query'), {})

if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--source-dir', type=Path, required=True)
    parser.add_argument('--result', type=Path, default=BASE/'results.json')
    args=parser.parse_args()
    SOURCE_DIR=args.source_dir
    advantage=load_function(SOURCE_DIR/'notetaker_advantage.py', 'causal_advantages',
                            {'math':math,'CREDITS':('causal','next','trajectory')})
    post_process=load_function(SOURCE_DIR/'notetaker_reward.py','post_process',
                              {'defaultdict':defaultdict,'causal_advantages':advantage})
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(UpstreamMechanismTests))
    report={'kind':'isolated_upstream_mechanism_tests','tests_run':result.testsRun,
            'failures':len(result.failures),'errors':len(result.errors),
            'passed':result.wasSuccessful(),'random_seed_range':'0..99 for three property checks',
            'limitations':['No model calls, training or paper benchmark reproduced',
                           'ReasoningBank screening is stubbed; only select_memory is executed',
                           'No per-lesson causal-effect claim']}
    args.result.parent.mkdir(parents=True,exist_ok=True)
    args.result.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    raise SystemExit(0 if result.wasSuccessful() else 1)
