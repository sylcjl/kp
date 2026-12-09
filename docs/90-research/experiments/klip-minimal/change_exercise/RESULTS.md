# Adapter extension: observed result and limits

Status: **Executed, bounded synthetic adapter compatibility check. G16 is partial:
native source identity and raw snapshot capture remain unsupported.**

## What actually changed

The accepted initial execution used only source A (flat ordered tool events) and
runtime A (flat host observations). After recording that passing snapshot, two
Python source files were added:

| Added source file | Actual added lines |
| --- | ---: |
| `source_b.py`: nested diagnostic bundle → canonical three observations | 38 |
| `runtime_b.py`: nested host state → fixed structured-query context | 30 |
| Total | 68 |

The complete added-file diff is preserved in `added_adapters.patch`, as actual
unified diffs from `/dev/null`. These counts include fixtures, comments and blank
lines. They describe the observed change and are not a complexity or maintenance
cost measure. No elapsed engineering work time or maintenance cost was measured.

No existing exercise source file or core source file changed between the accepted
initial execution and the first expanded execution. `expanded_attempt_01.json`
records their SHA-256 values and the exact change list. Documentation and generated
JSON are identified separately from Python source changes.

The service was subsequently corrected during the parent task's separate audit.
The expanded exercise was rerun on three later snapshots, including the final frozen
core. Those runs pass and honestly record `core_unchanged_since_initial=false`.
They do not overwrite the historical first expanded attempt or establish a
zero-core-change claim for the entire implementation and audit process.

## Executed coverage and preserved history

| Execution record | Completed positive source/runtime pairs | Missing-status pipeline cases | Test methods | Result |
| --- | ---: | ---: | ---: | --- |
| `initial_attempt_01.json` | 0 | 1 | 6 | FAIL: runner assertion shape |
| `initial_attempt_02.json` / `initial_results.json` | 1 | 1 | 6 | PASS |
| `expanded_attempt_01.json` | 4 | 2 | 6 | PASS: historical extension delta |
| `expanded_attempt_02.json` | 4 | 2 | 6 | PASS: intermediate audit snapshot |
| `expanded_attempt_03.json` | 4 | 2 | 6 | PASS: pre-concurrency-fix snapshot |
| `expanded_attempt_04.json` / `expanded_results.json` | 4 | 2 | 6 | PASS: final frozen core after concurrency fix |

The source/runtime combinations are subcases of parameterized tests, not
independent measures of agent effectiveness. The first failed run's
`positive_pipeline_pairs` field is the intended matrix size; its failed assertion
means that positive pair did not complete. The raw failed attempt is retained.
The short durations in unittest output measure the automated test execution,
not engineering effort or expected maintenance work.

Each completed positive pair traversed the actual local SQLite service:
trusted-host canonical trace capture → template producer submission → durable
canonical revision → host context observation mapping → preapproval empty result
→ separate demo reviewer adoption → runtime input slot → injection receipt →
separately authorized scripted tool observation. Checks assert that source and
consumer run IDs differ, the admitted revision is the one in the injection
receipt, and the receipt digest matches the actual slot text.

The scripted query uses the successful field from the normalized fixture. No
model derives that action from the injected lesson. Its success demonstrates the
tool/input plumbing in this bounded example, not an improvement caused by lesson
consumption.

The negative cases cover missing context without defaults, malformed source
shapes, unsupported required artifact-provenance fields, forged runtime target or
approval fields, and unauthorized capture/context updates. Unauthorized actions
reach the service's demo authorization and must fail with the appropriate
permission denial; structural adapter errors are rejected before capture.
Missing status reaches the resolver and leaves the runtime slot empty.

## Exact core snapshots

| Execution | SHA-256 of `minimal/service.py` | Core unchanged during this run? | Core unchanged since accepted initial run? |
| --- | --- | --- | --- |
| Accepted initial | `8ddad1e02e2fe42e244e61955ae3fac87f4a4b0d91693df5046972e4fed43de5` | Yes | Initial snapshot |
| First expanded | `8ddad1e02e2fe42e244e61955ae3fac87f4a4b0d91693df5046972e4fed43de5` | Yes | Yes |
| Intermediate audited-core replay | `ab673da3538bb562ead169159d7f1daf2d8eedc80ef29766e116c8f744926ac4` | Yes | No |
| Pre-concurrency-fix replay | `32a1025ede1eed241ad1e077cfda9e5dd3bb8935e4473b9e90a1cc7c519475cc` | Yes | No |
| Final frozen-core replay | `17d92f828c75972d47f5604e92ea52097af068845d3bcb697e6a595e9b0dab66` | Yes | No |

The runner also hashes all Python files under `minimal/`, the copied baseline
validator, and the shared JSON schema. Complete hash maps are in the attempt
records. Among those tracked core files, only `minimal/service.py` differs between
the historical extension run and the final replay. Existing exercise Python files
are unchanged across these passing runs; the initial-to-expanded exercise source
change remains exactly the addition of `source_b.py` and `runtime_b.py`.

`expanded_results.json` is the latest passing phase report, currently attempt 04.
Use `expanded_attempt_01.json` to assess the original bounded extension delta;
use `expanded_attempt_04.json` to assess compatibility with the final frozen core.
Future reruns produce further numbered attempt files and may advance the latest
phase report. They must not be presented as the historical before/after exercise.

The last replay followed the separate audit's same-service concurrency fix. The
adapter suite verifies compatibility with that revised core; it does not exercise
the race or replace the audit's targeted before/after concurrency reproduction.
It makes no distributed-lock or multi-process coordination claim.

## Source identity review: G16 is partial

The following boundary was checked directly in `minimal/service.py` and the
exercise runner. No native raw-capture API was added:

| Required distinction | What exists | Conclusion |
| --- | --- | --- |
| Two input data shapes | `source_a.py` and `source_b.py` normalize distinct synthetic fixtures | Exercised |
| Distinct source and consumer runs | Service allocates separate run IDs; test checks them | Exercised |
| Adapter identity | Exercise report labels the source adapter; fixture code is preserved | Report metadata only |
| Independent A/B source identity in the service | Both call `produce(trace=normalized_trace)` and use `urn:demo:source:tiny-query` | Unsupported / not implemented |
| Per-run original raw source snapshot | Service persists normalized trace and `capture=host_fixture`; raw fixture objects are not captured as separate records | Unsupported / not implemented |
| Binding original raw source to canonical producer input | No per-run raw snapshot ID/digest is bound into the producer input manifest | Unsupported / not implemented |
| Real native producer connector and provenance verification | No Agent Lake, Harness² or WikiSkill platform is called | Not tested |

Raw fixture literals remain in the adapter source files, and normalized
observations are present in the execution reports. Neither establishes the
missing durable, per-run native source identity/snapshot binding. This exercise
must not be cited as passing a full native-source-provenance gate.

If that boundary is required for a future pilot, the next bounded change needs an
explicit trusted-host capture contract for source identity, an original immutable
snapshot, normalized input and their binding. Adding it would be a real
service/API change that must be recorded and tested; the historical zero-core
adapter delta is not a reason to omit it. It is outside this exercise's scope.

## Preserved first-attempt failure

`initial_attempt_01.json` records a runner integration error: it expected the old
demo's flat `result="success"` response, while the new service returns
`result={"status":"success","value":100}`. The runner was corrected before the
accepted initial snapshot (`initial_attempt_02.json`). No service behavior was
changed to make that assertion pass. The unsuccessful attempt is retained.

## What this does not establish

These are synthetic native-shaped fixtures under one fixed semantic profile.
Source B is not a Harness²/WikiSkill connector and runtime B does not execute an
Agent SDK. Model dispatch, real framework hooks, tokenization, checkpoint resume,
provider SDK drift and independent real-source authentication remain untested.
Required artifact semantics remain unsupported and are rejected instead of being
discarded to force a match.

The previous baseline already centralized policy. This exercise demonstrates that
these particular additional mappings worked through the local service; it does
not by itself prove lower maintenance costs, arbitrary interoperability,
production authorization integration, complete native producer provenance or a
simpler long-term architecture.
