"""Narrow offline audit of GoogleCloudPlatform/knowledge-compiler WikiSkill helpers.

This is NOT the WikiSkill authors' benchmark reproduction. Original evaluator
definitions run against temporary synthetic files with apply_impact=False.
The original OKF parser is imported after its module-level statements were inspected.
No external scripts, model calls, network operations, or real vault changes occur.
"""
from __future__ import annotations
import ast
from collections import defaultdict
import difflib
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
import tempfile
from typing import Any

ROOT = Path(__file__).resolve().parent
UPSTREAM = ROOT / 'upstream'
REPEATS = 3


def verify_sources():
    sources = json.loads((ROOT / 'sources.json').read_text())['sources']
    for item in sources:
        body = (UPSTREAM / item['path']).read_bytes()
        digest = hashlib.sha1(b'blob ' + str(len(body)).encode() + b'\0' + body).hexdigest()
        assert digest == item['git_blob_sha'], item['path']
    return len(sources)


def definitions(relative, functions, assignments, extra):
    path = UPSTREAM / relative
    tree = ast.parse(path.read_text())
    selected = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in functions:
            selected.append(node)
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            if any(isinstance(t, ast.Name) and t.id in assignments for t in targets):
                selected.append(node)
    assert {n.name for n in selected if isinstance(n, ast.FunctionDef)} == set(functions)
    namespace = dict(Any=Any, re=re, json=json, Path=Path, difflib=difflib,
                     defaultdict=defaultdict, _hook_redact_secrets=None)
    namespace.update(extra)
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(path), 'exec'), namespace)
    return namespace


def load_helpers():
    # Module-level imports/constant regex definitions only; no initialization flow.
    spec = importlib.util.spec_from_file_location('audited_original_okf', UPSTREAM / 'scripts/okf.py')
    okf = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(okf)
    evaluator = definitions('scripts/wikiskill_eval.py',
        ['_pattern_matches','_validate_skill_frontmatter','detect_isolation_violations',
         '_evaluate_cases','_build_diff_summary','evaluate_skill_update'],
        {'_WIKI_CHEAT_WIKILINK_RE','_WIKI_CHEAT_MDLINK_RE'}, {'okf':okf})
    analyzer = definitions('skills/wikiskill/scripts/analyze_trace.py',
        ['_redact_proposal_text','_normalize_signature','_slugify','_build_candidate_proposals'],
        {'_FALLBACK_SECRET_RES'}, {})
    return evaluator, analyzer


HEADER = '---\nname: fixture-skill\ndescription: Synthetic offline audit fixture.\n---\n'


def run_once(evaluator, analyzer):
    observations = []
    eval_fn = evaluator['evaluate_skill_update']

    def check_case(name, base, candidate, cases, expected):
        with tempfile.TemporaryDirectory(prefix='wikiskill-audit-') as temporary:
            root = Path(temporary)
            bp, cp, suite = root/'baseline_SKILL.md', root/'candidate_SKILL.md', root/'suite.json'
            bp.write_text(HEADER + base)
            cp.write_text(HEADER + candidate)
            suite.write_text(json.dumps({'cases': cases}))
            before = {p.name: p.read_bytes() for p in root.iterdir()}
            report, code = eval_fn(bp, cp, suite, apply_impact=False)
            after = {p.name: p.read_bytes() for p in root.iterdir()}
            assert report['decision'] == expected, (name, report)
            assert code == (0 if expected == 'ACCEPTED' else 1)
            assert before == after, 'Evaluator unexpectedly changed a synthetic skill or wrote an artifact.'
            assert report['impact_ledger_updated'] is None
            observations.append({'case':name,'decision':report['decision'],
                'baseline_passed':report['baseline_passed'],'candidate_passed':report['candidate_passed'],
                'total_cases':report['total_cases'],'regressions':report['regressions'],
                'skill_files_unchanged':True,'impact_ledger_updated':None})

    req = lambda ident, word: {'id':ident, 'required_patterns':[word]}
    check_case('equal_perfect_accepts_without_applying', 'inspect contract\n', 'inspect contract\n',
               [req('contract','inspect contract')], 'ACCEPTED')
    check_case('strict_pattern_improvement_accepts_without_applying', 'inspect contract\n',
               'inspect contract\nvalidate schema\n',
               [req('contract','inspect contract'),req('schema','validate schema')], 'ACCEPTED')
    check_case('equal_incomplete_rejects_without_applying', 'inspect contract\n', 'inspect contract\n',
               [req('contract','inspect contract'),req('schema','validate schema')], 'REJECTED')
    check_case('regression_blocks_aggregate_improvement', 'keep alpha\nkeep beta\n',
               'keep beta\nkeep gamma\nkeep delta\n',
               [req(x,'keep '+x) for x in ['alpha','beta','gamma','delta']], 'REJECTED')
    check_case('wiki_reference_rejects_even_when_patterns_pass', 'inspect contract\n',
               'inspect contract\n[[wiki/patterns/fixture]]\n', [req('contract','inspect contract')], 'REJECTED')
    check_case('empty_evaluation_suite_rejects', 'inspect contract\n', 'inspect contract\n', [], 'REJECTED')

    build = analyzer['_build_candidate_proposals']
    tool = build([], [{'tool_name':'sql','error':'failure status 401'},
                       {'tool_name':'sql','error':'failure status 403'}], [])
    assert len(tool)==1 and tool[0]['trigger_count']==2
    assert '401' in str(tool[0]['evidence']) and '403' in str(tool[0]['evidence'])
    observations.append({'case':'normalized_errors_group_but_keep_sample_strings',
                         'proposal_count':1,'trigger_count':2,'record_fields':sorted(tool[0])})
    corrections = build([], [], [{'content':'Use the documented schema instead.'} for _ in range(9)])
    assert len(corrections)==1 and corrections[0]['trigger_count']==5
    observations.append({'case':'correction_count_capped_by_stored_samples',
                         'input_corrections':9,'reported_trigger_count':5,
                         'note':'The code counts retained samples, capped at 5; not an uncapped event count.'})
    return observations


def main():
    verified = verify_sources()
    evaluator, analyzer = load_helpers()
    runs = [run_once(evaluator, analyzer) for _ in range(REPEATS)]
    assert all(result==runs[0] for result in runs)
    result = {'repository':'GoogleCloudPlatform/knowledge-compiler',
              'commit':'ed9b6f137893aa6dbca294ed374799a4289f5bca',
              'source_role':'Google org downstream implementation, not established as paper authors experimental code',
              'source_blobs_verified':verified,'python':sys.version.split()[0],
              'case_count':len(runs[0]),'repeat_count':REPEATS,'all_repeats_identical':True,
              'method':'Original evaluator and parser; temporary synthetic files; apply_impact=False; original proposal helper.',
              'limitations':'No task rollout, LLM, real vault, actual deployment, ledger CAS concurrency or benchmark efficacy test.',
              'cases':runs[0]}
    (ROOT/'results.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({k:result[k] for k in ('case_count','repeat_count','all_repeats_identical','source_blobs_verified')}))


if __name__ == '__main__':
    main()
