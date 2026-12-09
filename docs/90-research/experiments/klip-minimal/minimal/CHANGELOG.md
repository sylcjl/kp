# Minimal implementation repair history

Date: 2026-12-09. This log records the implementation changes made during the
bounded local validation. A passing later run does not erase an earlier failure.
No model efficacy or production maintenance-cost conclusion follows from these
checks.

## Scope and dependencies

`service.py` implements the lifecycle independently using stdlib SQLite and one
central `LessonsService`. It imports no baseline Python engine. It reuses the
bundled `baseline/schema/klip.schema.json` and
`baseline/schema/producer-submission.schema.json`, validated with the already
installed `jsonschema` package and its `referencing` dependency. Both schemas are
registered locally; validation performs no network schema retrieval.

The implementation supports a fixed structured-query profile, deterministic
trace template, multiple named lesson lineages within that profile, two demo
target fixtures, and `executor_guidance`. Deliveries are internal persisted
receipts. They are not portable LessonContextPackets. `DemoPolicy` and principal
names are trusted local fixtures, not deployed authentication or an enterprise
policy service. Native source payload snapshots and distinct native source
identities are not retained by the adapter exercise. Canonical trace evidence is
retained, with `host_fixture` distinguished from locally executed tool capture.

The serving bound is exactly four whole lessons and 8,192 UTF-8 bytes, in lesson
ID order. The byte cap is not a model token counter or a context-window guarantee.
The database keeps immutable historical records without a retention or compaction
implementation. Required artifact extensions, H²/WikiSkill artifact installation,
arbitrary profiles, learned ranking, and distributed runtime transactions remain
unsupported.

## Actual sequence

### Bootstrap before the first accepted snapshot

The first smoke attempt failed because the submission schema references the core
schema through a URN and the validator had no local resource registry. The fix
registered the bundled schema resources explicitly. The schema path was also
changed from the original reference directory to the bundled baseline, and API
aliases/count fields were aligned with the comparative test driver. A capture
label was corrected to distinguish the locally executed toy tool from a supplied
host fixture. No SHA-256 or complete source copy was retained for that transient
bootstrap version.

### Snapshot A: initial working implementation and adapter exercise

- SHA-256: `8ddad1e02e2fe42e244e61955ae3fac87f4a4b0d91693df5046972e4fed43de5`
- Physical source lines: 550.
- Initial lifecycle smoke passed: actual toy failure → inspect → success,
  ingest, independent adopt, slot injection, observed tool outcome, UsageEvent.
- Further direct smoke covered transaction rollback, committed reply loss and
  connection reopen/replay, empty slot after lookup failure, unknown context,
  evidence revocation, nullable baseline observation, and a second target.
- The separate adapter exercise recorded this hash before and after adding the
  second source/runtime mapping. Its zero-core-change finding applies to those
  two specific executions, not to the complete validation effort.

### Snapshot B: evaluator, authority and capability repairs

- SHA-256: `ab673da3538bb562ead169159d7f1daf2d8eedc80ef29766e116c8f744926ac4`
- Physical source lines: 581.
- Root review found that Assessment reported three template checks without
  actually running them. Adoption now runs the three positive/negative context
  checks and writes immutable inputs, expected values, actual values and pass
  results to a separately referenced assessment-evidence record. Failed checks
  prevent the adoption transaction from committing.
- Added `reviewer_a`/`reviewer_b` target-scoped fixtures; adoption and assessment
  retraction reject cross-target authority. Global source retraction remains
  restricted to the global reviewer fixture.
- Added current validity and derived-use checks for assessment evidence.
- Missing required capability now reports `unknown_required_capability`.
- A non-UsageEvent core record submitted to the usage endpoint now receives an
  explicit protocol error.
- Focused smoke checks for these repairs passed. No public schema changed.

### Snapshot C: independent lineages within the same fixed profile

- SHA-256: `2afb4c4c83857a576371fb04c09e131a881b241ecea67fe480d20cef1e3f1834`
- Physical source lines: 588.
- Root review distinguished multiple task profiles from multiple lesson
  lineages. The latter is required even for a small experience library.
- Added the host-only optional `produce(..., lesson_id=...)` argument, restricted
  to the `urn:demo:lesson:` namespace. Producer head lookup now uses exact target
  and lesson identity, rather than project alone.
- The existing current-pointer table and rendering loop now receive two actual
  independent lineages. Smoke confirmed coexistence, and that revising one
  replaces only its own current slot.
- The independent auditor reported 13/13 tests passing on this specific hash,
  including fresh Python process persistence and two-connection CAS. The final
  independent report, not this implementation log, is the authoritative evidence.

### Snapshot D: fixed serving budget and first freeze

- SHA-256: `32a1025ede1eed241ad1e077cfda9e5dd3bb8935e4473b9e90a1cc7c519475cc`
- Physical source lines: 600.
- Added `MAX_LESSONS = 4` and `MAX_CONTEXT_BYTES = 8192`, deterministic whole-lesson
  selection, and cached-receipt budget revalidation. No required lesson content
  is truncated to fit. These are fixed local limits, without new configuration,
  ranking plugins, schema, service or dependency.
- Direct smoke created six adopted lineages in reverse order, observed exactly
  the first four lesson IDs in the actual slot, checked the byte bound, and
  successfully consumed that bounded internal receipt again.
- Header documentation now makes the byte/token distinction and unbounded
  database record retention explicit.

### Snapshot E: actual same-instance runtime race repair and final freeze

- SHA-256: `17d92f828c75972d47f5604e92ea52097af068845d3bcb697e6a595e9b0dab66`
- Physical source lines: 618, an actual 18-line addition from the retained
  600-line source.
- The final read-only review reproduced a race: while a tool call paused after
  its committed clear, another same-instance refresh could inject context before
  the tool resumed with a null lesson association. Root requested a bounded fix.
- Before editing, the exact 600-line file was preserved at
  `history/service_600_lines.py`. The reproduction script and before/after JSON
  outputs preserve the observed counterexample and the fixed result. The actual
  unified diff is `runtime_serialization_fix.diff`.
- A wrapper now holds the existing `RLock` through each complete `refresh`,
  `consume_cached`, `tool_action`, `advance`, and `set_context` boundary. The clear
  still commits before subsequent work, so failures do not restore stale slots.
- The controlled replay confirms the competing refresh cannot enter while the
  first runtime call is paused. The independent auditor and adapter exercise
  were asked to rerun on this exact new hash.
- One active runtime service instance/process per DB remains required; this is
  not a distributed lease or cross-instance runtime serialization guarantee.
  Independent-connection adoption CAS remains a separate supported scenario.

## Preservation limits

Historical source hashes and the exact applied edits are recorded in the task
transcript and test reports. Complete source files for snapshots A–C were not
retained as independent artifacts. Snapshot D was retained exactly before the
runtime repair, and its actual diff to E is available. No apparently original
source snapshot has been reconstructed after the fact. The adapter exercise also
preserves its actual added adapter files/diff separately. Later test reports must
identify the source hash they actually executed.
