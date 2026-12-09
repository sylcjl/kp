# Runtime boundary concurrency: observed failure and bounded repair

Date: 2026-12-09. The failure was found during the implementation owner's final
read-only review, after the previous 600-line core had been frozen. Root requested
a bounded repair and independent regression coverage, rather than only adding a
new usage assumption to the report.

## Finding

The original service used its existing `RLock` for each individual SQLite
transaction. A runtime operation intentionally committed a slot clear before
doing further work, so an error could not roll back to stale context. However,
the lock was released between that clear transaction and the work transaction.

Two calls on the same service instance and the same consumer run could therefore
interleave:

1. A `tool_action` clears an initially empty slot and pauses before its work.
2. A concurrent `refresh` enters, resolves the approved lesson, and commits a
   nonempty slot and exposure receipt.
3. The first tool call resumes using the empty pre-clear state it captured. Its
   observation has `injection_id = null`, while a concurrent context injection
   occurred inside that call's intended boundary.

The failure is the second call entering and completing while the first boundary
is paused. A nonempty slot after both operations have returned is not, by itself,
a failure: a correctly serialized refresh can legitimately run after the tool.

## Preserved evidence

The exact old source was copied **before editing**:

```text
history/service_600_lines.py
SHA-256: 32a1025ede1eed241ad1e077cfda9e5dd3bb8935e4473b9e90a1cc7c519475cc
600 physical lines
```

`reproduce_runtime_concurrency.py` instruments the existing clear/work scheduling
boundary in memory and uses an isolated temporary SQLite database. It does not
modify either implementation or the original baseline. The historical source is
executed with its original logical file location so bundled schema lookup still
works; its stored bytes remain unchanged.

From the validation kit directory:

```bash
python minimal/reproduce_runtime_concurrency.py --historical --output minimal/runtime_concurrency_before.json
python minimal/reproduce_runtime_concurrency.py --output minimal/runtime_concurrency_after.json
```

The saved before result observes all three conditions: concurrent refresh entered
before the paused tool resumed, refresh completed before resume, and the slot was
already nonempty while the tool was paused. The after result observes none of
those conditions. Both threads complete successfully after the barrier releases.

This fixture includes a 0.5-second observation window. It is a focused local
regression with controlled ordering, not a stress test or distributed scheduling
proof. The independent auditor adds separate regression coverage.

## Repair

The repair holds the existing service-instance `RLock` around each complete
runtime method: `refresh`, `consume_cached`, `tool_action`, `advance`, and
`set_context`. The lock now spans the clear commit through the subsequent work
commit or failure. The inner transaction lock remains reentrant, and clearing
still commits independently before later failure.

The added wrapper serializes all runtime calls on one instance, including calls
for different runs. That conservative throughput tradeoff keeps the bounded
implementation small. No new database, lock file, lease service, schema, public
API or dependency was added.

```text
service.py
SHA-256: 17d92f828c75972d47f5604e92ea52097af068845d3bcb697e6a595e9b0dab66
618 physical lines
```

`runtime_serialization_fix.diff` is an actual unified diff between the preserved
old source and the repaired source. The entire source delta is 18 added lines,
including the explicit deployment limitation in the header.

## Remaining scope

Use **one active runtime service instance/process per database**. This repair does
not coordinate runtime calls across two service objects or processes and does
not implement distributed leases or multi-replica runtime ownership. Multiple
SQLite connections remain valid for the separately tested adoption CAS scenario;
that guarantee must not be generalized to runtime ownership.

The repair does not add a model call, native source capture, portable packet
support, enterprise identity, retention policy or evidence of model efficacy.
