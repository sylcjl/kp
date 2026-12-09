# Bounded adapter change exercise

This experiment adds a second **synthetic source shape** and a second **synthetic
runtime state shape** to the real local SQLite LessonsService. It does not connect
LangSmith/Agent Lake, Harness², WikiSkill, LangGraph or an actual ADK. No LLM call or
natural-language interpretation is performed.

## Method

1. Install only `source_a.py` and `runtime_a.py`, with shared strict readers and
   the parameterized experiment runner. Wait for the service implementation to
   freeze, then run `--phase initial`. Save source hashes before/after the actual
   producer→ingress→review/adopt→resolve→context-slot→scripted-tool sequence.
2. Add only `source_b.py` and `runtime_b.py`, each containing its synthetic native
   fixture and mapping. The service and shared validator are not edited.
3. Run `--phase expanded`. All four source/runtime combinations must traverse
   the service, preserve source/consumer run identities and produce matching
   normalized observations/decisions. Missing context remains missing and cannot
   expose a lesson. Required artifact profiles are rejected, never flattened away.
4. Compare exact source hashes and list added/removed/modified source files. JSON
   reports are generated outputs and are identified separately from source edits.

Malformed shapes, identity/approval injection and unauthorized actors are negative
cases. An unauthorized runtime cannot overwrite another principal's observation.
The fixed trace profile only accepts an observed failed query, successful schema
inspection and successful corrected query, with their original observations.

## Reproduce

From the `klip_minimal_validation` directory after the second adapters are present:

```bash
python -m change_exercise.run_exercise --phase expanded
```

`initial_results.json` preserves the original pre-expansion source snapshot. The
initial command intentionally refuses to run when B adapters are already present;
it must not recreate an apparent before-snapshot after the change. Every execution
also keeps an attempt report; only passing, unchanged-core attempts become the
phase result file.

## Interpretation limits

- This demonstrates a bounded mapping extension with the same fixed semantic
  profile; it does not prove arbitrary framework or task interoperability.
- Source B is a diagnostic bundle fixture, not a Harness² export. The required
  artifact-provenance extension is deliberately unsupported and rejected.
- Both adapters pass normalized observations to the same template producer. The
  service stores that canonical trace under one demo source ID; it does not retain
  a per-run native raw snapshot or independent A/B source identity. The separate
  source and consumer run IDs are not proof of native producer provenance.
- Runtime B is nested state data, not an executed model framework. Hooks, model
  dispatch, tokenizers, checkpoint resume and provider SDK drift remain untested.
- The original baseline already centralizes policy. Adapter file counts alone do
  not prove that the minimal service has reduced total maintenance cost.
- Core hash stability is scoped to the listed implementation and shared contract
  files; it is not a production security or reliability guarantee.

The actual added-file diff is in `added_adapters.patch`: `source_b.py` contains
38 lines and `runtime_b.py` contains 30 lines, including fixtures, comments and
blank lines. No elapsed engineering work time or maintenance cost was measured.
See `RESULTS.md` for the historical and subsequently audited-core executions.
