#!/usr/bin/env python3
"""Credential-free tests of pinned original functions; NOT benchmark reproduction.

Upstream source files are byte-exact and retain their separate licenses. Sico's
model/delta modules and six upstream tests run unmodified in an isolated package.
Harness2 gate and Sico consolidation/scanner definitions are compiled from their
original AST nodes to avoid initializing model clients. EvoLib merge tests inject
fake embeddings and a fixed curator output; they test bookkeeping, not semantics.
"""
from __future__ import annotations

import ast
import hashlib
import importlib.util
import json
import math
import random
import re
import sys
import types
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np

BASE = Path(__file__).resolve().parent
RESULTS: list[dict] = []


def load_module(name, relpath):
    spec = importlib.util.spec_from_file_location(name, BASE / relpath)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def compile_definitions(name, relpath, wanted, globals_extra=None):
    """Compile selected ORIGINAL definitions; no function bodies are rewritten."""
    source = (BASE / relpath).read_text()
    parsed = ast.parse(source, filename=relpath)
    nodes = [n for n in parsed.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))
             and n.name in wanted]
    if len(nodes) != len(wanted):
        raise RuntimeError('Missing requested original definitions')
    future = ast.parse('from __future__ import annotations').body
    module = types.ModuleType(name)
    module.__package__ = 'app.experiences.playbook'
    module.__dict__.update(globals_extra or {})
    sys.modules[name] = module
    exec(compile(ast.Module(body=future + nodes, type_ignores=[]), relpath, 'exec'), module.__dict__)
    return module


def record(name, function, *, kind='original_function_regression', seed=None):
    try:
        details = function()
        RESULTS.append({'name': name, 'kind': kind, 'seed': seed, 'status': 'pass', 'details': details})
    except Exception as exc:
        RESULTS.append({'name': name, 'kind': kind, 'seed': seed, 'status': 'fail',
                        'exception': type(exc).__name__, 'message': str(exc)})


def integrity():
    manifest = json.loads((BASE / 'source_manifest.json').read_text())
    for item in manifest['sources']:
        raw = (BASE / item['local_path']).read_bytes()
        digest = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
        assert digest == item['git_blob_sha'], item['local_path']
        assert hashlib.sha256(raw).hexdigest() == item['sha256'], item['local_path']
    return {'byte_exact_original_files': len(manifest['sources'])}


record('pinned_source_integrity', integrity, kind='source_integrity')
te = load_module('pinned_te_lifecycle', 'upstream/tokeneconomizer/lifecycle.py')


def confirmed(*, fired=True, drift=True, high=False):
    obj = te.Lifecycle('example', high, drift=drift)
    for idx in range(1, 5):
        obj.update(idx, 'confirm', fired, True, {f'file{idx}.py'})
    return obj


def te_promotion():
    obj = te.Lifecycle('example', False)
    for idx in range(1, 4):
        obj.update(idx, 'confirm', True, True, {f'file{idx}.py'})
    assert obj.state == 'ACTIVE' and not obj.injectable()
    obj.update(4, 'confirm', True, True, {'file4.py'})
    assert obj.injectable()
    return {'after_three': 'ACTIVE but not injectable', 'after_four': 'injectable'}


def te_overlap():
    obj = te.Lifecycle('example', False)
    for idx in range(1, 9):
        obj.update(idx, 'confirm', True, True, {'same.py'})
    assert obj.state == 'CANDIDATE'
    env = te.Lifecycle('environment', False, drift=False)
    for idx in range(1, 4):
        env.update(idx, 'confirm', True, True, {'same.py'})
    assert env.state == 'ACTIVE'
    return {'code_fact': obj.state, 'environment_fact_drift_false': env.state}


def te_retirement():
    obj = confirmed()
    obj.update(5, 'contradict', True, True, {'other.py'})
    assert obj.state == 'RETIRED'
    score_at_retirement = obj.score(5)
    for idx in range(6, 50):
        obj.update(idx, 'confirm', True, True, {f'file{idx}.py'})
    assert obj.state == 'RETIRED' and not obj.injectable()
    return {'score_at_retirement': score_at_retirement, 'after_new_confirmations': obj.state}


def te_no_exercise():
    obj = confirmed()
    for idx in range(5, 1005):
        obj.update(idx, None, False, False, set())
    assert obj.state == 'ACTIVE' and obj.injectable()
    return {'after_unexercised_tasks': 1000, 'state': obj.state,
            'injectable': obj.injectable(), 'score': obj.score(1004), 'exercise_count': obj.fire_den}


def te_need_withhold():
    obj = te.Lifecycle('low-need', False)
    for idx in range(1, 5):
        obj.update(idx, 'confirm', idx == 1, True, {f'file{idx}.py'})
    assert obj.state == 'ACTIVE' and not obj.injectable()
    return {'state': obj.state, 'need_rate': obj.firing_rate(), 'injectable': obj.injectable()}


def te_negative_candidate():
    obj = te.Lifecycle('delayed-check', False)
    obj.update(0, 'contradict', True, True, set())
    for idx in range(1, 4):
        obj.update(idx, 'confirm', True, True, {f'file{idx}.py'})
    assert obj.state == 'ACTIVE' and obj.score(3) < 0
    before = {'state': obj.state, 'score': obj.score(3), 'injectable': obj.injectable()}
    obj.update(4, None, False, False, set())
    assert obj.state == 'RETIRED'
    return {'immediately_after_confirmation': before, 'after_next_update': obj.state}


for name, fn in [('te_confirmation_and_need_minimum', te_promotion),
                 ('te_edit_overlap_and_environment_exception', te_overlap),
                 ('te_negative_score_retirement_is_absorbing', te_retirement),
                 ('te_age_decay_alone_does_not_retire', te_no_exercise),
                 ('te_low_need_withholds_without_retirement', te_need_withhold),
                 ('te_candidate_negative_score_checked_on_next_update', te_negative_candidate)]:
    record(name, fn)


# Isolated package exports replace only package initialization, not source bodies.
for package in ('app', 'app.experiences', 'app.experiences.playbook'):
    m = types.ModuleType(package)
    m.__path__ = [str(BASE / 'upstream/sico')]
    sys.modules[package] = m
delta = load_module('app.experiences.playbook.delta', 'upstream/sico/delta.py')
sico = load_module('app.experiences.playbook.model', 'upstream/sico/model.py')
pkg = sys.modules['app.experiences.playbook']
pkg.Playbook, pkg.RetentionPolicy = sico.Playbook, sico.RetentionPolicy
upstream_tests = load_module('pinned_sico_upstream_tests', 'upstream/sico/test_playbook_prune.py')
for name in sorted(dir(upstream_tests)):
    if name.startswith('test_'):
        record('sico_upstream_' + name, getattr(upstream_tests, name), kind='unaltered_upstream_test')


def sico_under_cap():
    pb = sico.Playbook()
    bad = pb.add_bullet('general', 'harmful', metadata={'harmful': 20})
    assert pb.prune(sico.RetentionPolicy(max_bullets=2)) == 0
    assert pb.get_bullet(bad.id) is not None
    return {'harmful_under_cap_is_retained': True}


def sico_prompt_guard():
    pb = sico.Playbook()
    bullet = pb.add_bullet('general', 'previously helpful', metadata={'helpful': 20})
    batch = delta.DeltaBatch.from_json({'operations': [{'type': 'REMOVE', 'bullet_id': bullet.id}]})
    pb.apply_delta(batch)
    assert pb.get_bullet(bullet.id) is None
    return {'helpful_count_before': 20, 'remove_hard_deleted': True,
            'interpretation': 'prompt protection is not enforced by model mutation API'}


def sico_repeated_tag():
    pb = sico.Playbook()
    bullet = pb.add_bullet('general', 'lesson')
    batch = delta.DeltaBatch.from_json({'operations': [{'type': 'TAG', 'bullet_id': bullet.id,
                                                       'metadata': {'helpful': 1}}]})
    pb.apply_delta(batch)
    pb.apply_delta(batch)
    assert bullet.helpful == 2
    return {'same_delta_applied_twice_helpful': bullet.helpful,
            'scope': 'model-level API, not an end-to-end duplicate ingestion claim'}


def sico_decay_floor():
    now = datetime(2026, 12, 9, tzinfo=UTC)
    bullet = sico.Bullet('a', 'general', 'lesson', helpful=8)
    policy = sico.RetentionPolicy()
    bullet.updated_at = now.isoformat()
    fresh = policy.keep_score(bullet, now)
    bullet.updated_at = (now - timedelta(days=10000)).isoformat()
    old = policy.keep_score(bullet, now)
    assert math.isclose(old, fresh / 2)
    return {'fresh': fresh, 'very_old': old, 'discount_floor': 0.5}


for name, fn in [('sico_prune_does_nothing_under_cap', sico_under_cap),
                 ('sico_remove_has_no_helpful_guard', sico_prompt_guard),
                 ('sico_delta_tag_is_not_itself_idempotent', sico_repeated_tag),
                 ('sico_age_discount_is_bounded', sico_decay_floor)]:
    record(name, fn)


# Repeated synthetic trajectories exercise the ORIGINAL prune method, not an adapted policy.
def randomized_sico_prune(seed):
    rng = random.Random(seed)
    now = datetime(2026, 12, 9, tzinfo=UTC)
    pb = sico.Playbook()
    policy = sico.RetentionPolicy(max_bullets=rng.randint(5, 15))
    expected = []
    disposable = set()
    for idx in range(40):
        helpful, harmful, neutral = rng.randrange(15), rng.randrange(5), rng.randrange(8)
        age = rng.randrange(60)
        if idx % 9 == 0:
            helpful = harmful = neutral = 0
        b = pb.add_bullet('general', f'lesson {idx}', bullet_id=f'id-{idx}')
        b.helpful, b.harmful, b.neutral = helpful, harmful, neutral
        b.updated_at = (now - timedelta(days=age)).isoformat()
        if harmful > helpful or (helpful == harmful == neutral == 0 and age > 3):
            disposable.add(b.id)
        else:
            score = ((helpful + 1) / (helpful + harmful + neutral + 2)) * max(.5, .5 ** (age / 20))
            expected.append((score, b.updated_at, idx, b.id))
    expected.sort()
    overflow = max(0, len(expected) - policy.max_bullets)
    evicted = disposable | {item[3] for item in expected[:overflow]}
    removed = pb.prune(policy, now=now)
    assert removed == len(evicted)
    assert {b.id for b in pb.bullets()} == {f'id-{i}' for i in range(40)} - evicted
    assert len(pb.bullets()) <= policy.max_bullets
    return {'initial_bullets': 40, 'cap': policy.max_bullets, 'removed': removed}


for seed in range(30):
    record('sico_seeded_retention_replay', lambda s=seed: randomized_sico_prune(s),
           kind='synthetic_original_function_replay', seed=seed)


import dataclasses
import enum
import logging
import os

consolidator = compile_definitions(
    'app.experiences.playbook.isolated_consolidator', 'upstream/sico/consolidator.py',
    {'ConsolidationKind', 'ConsolidationAction', 'apply_consolidation_actions',
     '_apply_merge', '_apply_drop', '_apply_keep', '_apply_patch'},
    {'dataclass': dataclasses.dataclass, 'field': dataclasses.field, 'StrEnum': enum.StrEnum,
     'datetime': datetime, 'UTC': UTC, 'logger': logging.getLogger('isolated_consolidator')})
scanner = compile_definitions(
    'isolated_sico_scanner', 'upstream/sico/similarity.py', {'SimilarityScanner'},
    {'np': np, '_NUMPY_AVAILABLE': True, 'logger': logging.getLogger('isolated_scanner')})


def sico_merge():
    pb = sico.Playbook()
    a = pb.add_bullet('general', 'a', metadata={'helpful': 2})
    b = pb.add_bullet('general', 'b', metadata={'helpful': 3, 'harmful': 1})
    action = consolidator.ConsolidationAction(consolidator.ConsolidationKind.MERGE,
                                             [a.id, b.id], {'keep_id': a.id, 'merged_content': 'merged'})
    consolidator.apply_consolidation_actions([action], pb)
    assert a.helpful == 5 and a.harmful == 1 and a.content == 'merged'
    assert pb.get_bullet(b.id).status == 'invalid'
    assert len(pb.bullets()) == 1 and len(pb.bullets(include_invalid=True)) == 2
    return {'merge_sums_feedback': True, 'source_retained_as_invalid': True}


def sico_keep_scanner():
    pb = sico.Playbook()
    a = pb.add_bullet('general', 'a')
    b = pb.add_bullet('general', 'b')
    c = pb.add_bullet('other', 'c')
    for obj in (a, b, c):
        obj.embedding = [1., 0.]
    sc = scanner.SimilarityScanner.__new__(scanner.SimilarityScanner)
    sc.config = types.SimpleNamespace(similarity_threshold=.84, within_section_only=True)
    assert len(sc.detect_similar_pairs(pb)) == 1
    action = consolidator.ConsolidationAction(consolidator.ConsolidationKind.KEEP, [a.id, b.id],
                                             {'reasoning': 'different scope'})
    consolidator.apply_consolidation_actions([action], pb)
    assert len(sc.detect_similar_pairs(pb)) == 0
    return {'cross_section_pair_excluded': True, 'keep_decision_suppresses_pair': True,
            'embedding_inputs': 'synthetic vectors, no embedding model called'}


record('sico_consolidation_merge_soft_deletes', sico_merge, kind='original_ast_function_regression')
record('sico_scanner_sections_and_keep_decision', sico_keep_scanner, kind='original_ast_function_regression')


sys.path.insert(0, str(BASE / 'upstream/evolib'))
ev = load_module('pinned_evolib_agent', 'upstream/evolib/evolib_agent.py')


class FakeEmbedder:
    similarity = 1.0

    def embed_strings(self, texts):
        return [[1., 0.] for _ in texts]

    def embedding_similarity(self, a, b):
        return self.similarity


def evo_agent():
    return ev.EvoLibAgent(None, FakeEmbedder(), None, '', '', '', '', None, None)


def evo_ig():
    agent = evo_agent()
    value = agent.compute_IG(1., [.5, 1.])
    assert math.isclose(value, math.log(4 / 3))
    agent.skill_lib = {'a': [.2, [], 'doc', [1., 0.]]}
    agent.update_future_IG_for_skills(1., ['a'], [1., .5], [['a'], []])
    assert math.isclose(agent.skill_lib['a'][1][0], math.log(2))
    agent.update_future_IG_for_skills(1., ['a'], [1., .5], [['a'], ['a']])
    assert len(agent.skill_lib['a'][1]) == 1
    return {'IG': value, 'Future_IG': agent.skill_lib['a'][1], 'no_without_skill_baseline_no_update': True}


def evo_merge():
    agent = evo_agent()
    agent.skill_lib = {'old': [.2, [.3], 'doc', [1., 0.]]}
    agent.consolidate_skills = lambda skills: [('merged', 'merged doc')]
    agent.add_new_skills([('new', 'new doc')], .6)
    assert set(agent.skill_lib) == {'merged'}
    assert math.isclose(agent.skill_lib['merged'][0], .4)
    assert agent.skill_lib['merged'][1] == [.3]
    return {'new_IG': agent.skill_lib['merged'][0], 'old_future_IG_preserved': True,
            'limitation': 'fixed merge output and synthetic embeddings; not an LLM consolidation evaluation'}


def evo_threshold():
    agent = evo_agent()
    agent.embedder.similarity = .8
    agent.skill_lib = {'old': [.2, [], 'doc', [1., 0.]]}
    agent.add_new_skills([('new', 'new doc')], .6)
    assert set(agent.skill_lib) == {'old', 'new'}
    return {'similarity_equal_to_default_threshold': .8, 'merged': False, 'comparison': 'strict greater-than'}


record('evolib_IG_and_baseline_membership', evo_ig)
record('evolib_merge_score_and_history_bookkeeping', evo_merge)
record('evolib_threshold_boundary', evo_threshold)


harness = compile_definitions('isolated_harness_library', 'upstream/harness2/library.py',
                              {'has_experience', 'domain_dir'}, {'re': re})


def harness_gate():
    assert not harness.has_experience(None)
    assert not harness.has_experience({'cue': 'c', 'lesson': 'l'})
    assert not harness.has_experience({'cue': ' ', 'lesson': 'l', 'evidence': 'e'})
    assert harness.has_experience({'cue': 'c', 'lesson': 'l', 'evidence': 'unverified', 'confidence': 0})
    return {'required_nonblank_strings': ['cue', 'lesson', 'evidence'],
            'confidence_enforced_by_gate': False, 'evidence_truth_verified_by_gate': False}


record('harness2_experience_admission_shape_gate', harness_gate, kind='original_ast_function_regression')

summary = {
    'verification_date': '2026-12-09', 'python': sys.version.split()[0], 'numpy': np.__version__,
    'scope': 'Pinned original deterministic logic and upstream unit tests, synthetic data. No LLM calls, full agent tasks, latency/cost benchmarks, or paper-performance reproduction.',
    'runs': len(RESULTS), 'passed': sum(r['status'] == 'pass' for r in RESULTS),
    'failed': sum(r['status'] == 'fail' for r in RESULTS),
    'seeded_replays': 30, 'seeded_replay_bullets': 1200,
    'results': RESULTS,
}
(BASE / 'verification_results.json').write_text(json.dumps(summary, indent=2) + '\n')
print(json.dumps({k: v for k, v in summary.items() if k != 'results'}, indent=2))
for failed in (r for r in RESULTS if r['status'] != 'pass'):
    print(json.dumps(failed, indent=2))
sys.exit(1 if summary['failed'] else 0)
