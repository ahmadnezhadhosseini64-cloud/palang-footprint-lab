# Durable Interruption Recovery — Sanitized Architecture Reference

- Contract: `PALANG-DURABLE-INTERRUPTION-RECOVERY-20261216-001`
- Version: 1.0.0
- Classification: sanitized architecture reference; synthetic/public-safe only.

## Governing invariant

An interrupted task must remain recoverable from its last independently verified durable checkpoint. Missing work is never silently treated as completed. Verified completed steps are not needlessly replayed.

## Lifecycle

`INTAKE_ACCEPTED → CLAIMED → CHECKPOINT_VERIFIED[n] → INTERRUPTION_DETECTED → RESUME_STARTED[n] → RESULT → READBACK`

1. Capture the received task in the existing private intake/custody path before substantive work.
2. Persist an execution CLAIM and verify it before starting the allowlisted operation.
3. After each successful safe step, append a CHECKPOINT with its sequence, source/action identity, observation digest, predecessor link and independent timestamp.
4. Read the checkpoint back exactly before proceeding to the next step.
5. On a later invocation, an orphaned CLAIM without a terminal RESULT may be treated as an interrupted attempt. Record detection time; never invent the actual interruption time or cause.
6. Validate the entire checkpoint prefix before appending a sequenced RESUME event.
7. Continue only at the first uncheckpointed safe step. Append a terminal RESULT and independent READBACK.

## Safety and idempotency

- Historical records are append-only; corrections are new linked records.
- A broken sequence, identity mismatch, missing read-back or digest mismatch fails closed.
- The initial reference implementation is restricted to read-only, repeat-safe observations.
- Do not automatically replay messaging, permission changes, billing, merge, deletion, or other non-idempotent side effects.
- A side-effecting extension requires an external idempotency key and verifiable receipt before it can be safely resumed.
- No new project root, task, queue, scheduler, automation, event stream or ledger is introduced.
- No background execution is implied while no runtime is active.

## Recovery limits

A message that never reaches the runtime cannot be captured. There is a narrow interval before the first successful durable write. The system checkpoints explicit completed external actions and structured work stages; it does not checkpoint hidden model reasoning. If repository access or persistence is unavailable, the attempt remains OPEN / PARTIAL / BLOCKED.

## Public Lab boundary

This document is architecture-only. It contains no owner text, credentials, private ledger rows, repository tokens, production adapters, or private execution evidence. LAB examples and tests must use synthetic fixtures only.

## Verification status

This is a sanitized architecture reference, not evidence that private runtime execution or hosted CI passed. Integrated private tests, production activation and any external delivery remain separate verification gates.
