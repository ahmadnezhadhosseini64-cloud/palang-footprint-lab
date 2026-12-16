# Palang Durable Interruption Recovery
Contract ID: `PALANG-DURABLE-INTERRUPTION-RECOVERY-20261216-001`
Version: 1.0.0
Parent: existing POINT-0/GOLDEN → CURRENT-145 → NEXT-051 → POINT-ESKAN → 0.0 chain
Mission: `INTAKE-OWNER-DAILY-ENGINE-AUDIT-20261205-001`
Sole queue: `NEXT-051`
Connection: `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`
Return dock: `PALANG-GOLDEN-BLOOM-RETURN-DOCK-20261216-001`

## Purpose and governing invariant

A task that is interrupted must remain recoverable from the last independently verified durable checkpoint. Missing work is never silently treated as completed, and completed work is never needlessly replayed when a verified checkpoint proves it has already completed.

This contract extends the existing private interaction-custody and task-execution mechanisms. It does not create another project root, task, queue, scheduler, event stream, or ledger.

## Lifecycle

1. **INTAKE** — the exact owner message is captured as an immutable IN in the existing private interaction-custody route before substantive processing. Its exact text, UTF-8 digest, received/captured time, and goal/interaction identity are preserved. The existing interaction worker and immutable-reference custody contract remain authoritative; this document does not create a second inbox.
2. **EXECUTION START** — the existing executor CLAIM is the durable execution-start marker. It binds task, phase, intake parent, predecessor receipt, source commit, action digest, existing queue, and Connection ID. UTC is primary; Tehran is derived from the same instant.
3. **CHECKPOINT** — after each allowlisted action step is successfully verified, an immutable CHECKPOINT is appended to the same private execution ledger and independently read back. It records step order, exact observation, source/action identity, parent checkpoint, UTC/Tehran times, and SHA-256 integrity digest.
4. **INTERRUPTION** — when a CLAIM exists without a terminal RESULT, a later live process may infer that the prior execution ended before durable completion. It records the detection time, but the actual interruption time and cause remain UNKNOWN unless independently observed. It does not invent an exact failure time.
5. **RESUME** — the same task, phase, idempotency key and CLAIM are reused. The complete checkpoint chain is validated. Only steps after the last verified checkpoint are run. A conflicting identity, broken sequence, missing read-back, or digest mismatch fails closed.
6. **RESULT / READBACK** — a terminal RESULT and its independent READBACK are required to settle the attempt. BLOCKED, FAILED, incomplete, or unverifiable attempts remain visible and are not promoted to PASS.

## Retry safety

The initial integrated adapter applies to the current fixed, read-only four-repository anchor-verification action. Repeating an uncheckpointed read is safe; previously checkpointed reads are not repeated.

This policy must not be generalized to non-idempotent actions such as sending a message, changing permissions, billing, merging, deleting, or mutating external state. Such actions require an independently enforced external idempotency key and a verifiable receipt. Without those properties the state is HOLD / BLOCKED and must not auto-replay.

A tool failure after an external side effect but before its checkpoint leaves that step uncertain. The recovery layer must not claim the side effect did not happen. The current read-only action avoids that ambiguity; any future side-effecting action needs its own explicit recovery contract.

## Integrity and retention

- All records are append-only and use immutable IDs; corrections are new linked records.
- Every checkpoint must be in the exact allowlisted step order, link to the previous checkpoint, match the task/source/action lineage, and pass an independent exact read-back.
- UTC and Asia/Tehran values represent one captured instant. A missing capture time is not fabricated.
- An orphaned CLAIM is resumed only when its immutable identity exactly matches the current task and action.
- Historical anomalies are preserved and disclosed; no historical ledger row is rewritten to make the new mechanism appear cleaner.
- Raw owner IN/OUT content stays in private custody. Public mirrors contain this sanitized architecture only.

## Recovery limitations

This architecture cannot capture a message that never reached the ChatGPT/runtime service. There is also a narrow exposure interval between message receipt and the first successful durable write. The system is not an always-on daemon and does not checkpoint hidden model reasoning. It can durably checkpoint explicit, completed external actions and structured work stages only while a live runtime and repository/ledger connection are available.

If connection or permission is unavailable, the operation stays OPEN / PARTIAL / BLOCKED. No background execution is implied while the owner is disconnected.

## Implementation and verification state — 2026-12-16

- A first adapter implementation is staged in a private safe-test lane, integrated into the existing task executor, and uses the existing append-only execution ledger.
- The adapter adds per-repository CHECKPOINT, inferred INTERRUPTION, and RESUME records; it does not create a new ledger.
- A deterministic task-execution interruption/restart regression test and dedicated recovery integrity/time tests have been added to the existing validation suite.
- Standalone recovery prototype tests: 5/5 PASS; this is not the integrated exact-branch regression suite.
- Integrated exact-branch regression suite: NOT RUN in this session.
- Hosted private Runner / Worker / CI and exact-SHA validation: NOT VERIFIED. No paid Actions run was triggered.
- The implementation is not promoted to production/main until the exact branch diff and integrated test results are independently verified.
- Existing GPR remains OFF; no send, transport, receiver ACK, or owner ACK is inferred.

## Resume procedure

On return, first load the fixed Return Dock and latest EVT-0398 terminal receipt. Then read the canonical private interaction and execution ledgers. For each task phase:
1. locate its latest immutable CLAIM;
2. locate the matching RESULT, if present;
3. when RESULT is absent, validate the CLAIM and all ordered CHECKPOINT records;
4. append the interruption-detection and resume records;
5. run only the remaining safe/idempotent steps;
6. append RESULT and independent READBACK;
7. refresh the existing fixed pointers only after independent fetch-back succeeds.

The same mission, same NEXT-051 queue, and same Connection ID remain in force.
