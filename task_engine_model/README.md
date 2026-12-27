# Public daily task-engine model

This is the **public, synthetic reference model** for the existing Palang daily task engine. It covers scheduler-slot validation, explicit assignment projection, compensation rules, C-after-B evidence gating, and the task lifecycle. It is intentionally separated from the production execution adapter and evidence ledger.

## What this model validates

- One task remains bound to `POINT-0/GOLDEN` and the sole `NEXT-051` queue.
- Task states follow a fail-closed transition graph: `OPEN → READY → CLAIMED → RUNNING → SUCCEEDED`, with explicit `FAILED`, `BLOCKED`, `DEFERRED`, `MISSED`, and `CANCELLED` paths.
- A task cannot become `SUCCEEDED` without an `EXECUTED` result whose SHA-256 is valid and whose exact record is independently read back through the ledger adapter.
- Worker claims carry bounded leases. Expired claims recover to `BLOCKED` and create one linked open compensation.
- Failure/blocked/missed compensation is idempotent and remains `OPEN`, `quota_count=0`, `quota_state=UNUSED`.
- Delivery is a separate state machine. Preparing or sending a result does not imply owner acknowledgement; `ACKNOWLEDGED` requires an explicit `OWNER` actor and separate evidence reference.
- UTC and Asia/Tehran timestamps are derived from the same timezone-aware instant.
- Task IDs, source SHAs, root and queue are pinned; duplicate or conflicting reuse fails closed.

## What is deliberately not included

- No owner interaction payloads, production ledger adapter, credentials, secrets, or live GitHub transport.
- No arbitrary shell or owner-text execution. `execute_bounded` accepts an injected executor; the public tests use only synthetic fixture executors.
- No automatic task assignment, live scheduler polling, hosted automation, or production queue import. Slot schedules remain owner-configured entry points. Only explicit task IDs appear as assignments; an unassigned B or C slot does not create a task or compensation.
- No real delivery, GPR activation, receiver ACK, quota consumption, merge, or promotion claim.

## Run locally

```bash
python -m py_compile task_engine_model/task_lifecycle.py
python -m unittest discover -s tests -p "test_public_task_lifecycle.py" -v
```

The CI workflow runs this suite on GitHub-hosted public runners and repeats it from a clean source snapshot. A passing model suite validates this portable state-machine contract only; it does not certify the production adapter or production scheduling.


## Daily mission phases and idempotent compensation projection

The synthetic scheduler model now demonstrates a compact three-phase mission using the existing daily entry points:

- A — 00:01 Asia/Tehran: reconcile the existing queue and prepare the same task.
- B — 01:01 Asia/Tehran in the current shared config: implement and validate the same task.
- C — last-configured 22:59 metadata; current activation is PAUSED_PENDING_OWNER_TIME until the owner supplies a new time. The C gate independently reads back B and requires its qualifying completion plus at least 60 full minutes.

These are flexible daily target times for three scheduler phases around one existing task reference, not three new tasks. The exact actual run time remains whatever each execution receipt records. The projection creates neither a task nor a compensation. Compensation is generated only for an explicitly assigned task; a missed/unassigned trigger creates nothing. An existing OPEN compensation is carried forward by obligation ID and source task ID and is never duplicated or silently closed. The C gate still requires B's actual qualifying completion plus at least 60 full minutes.

The public tests use synthetic task and compensation identifiers only. They contain no owner IN/OUT payload, private ledger material, credential, or production adapter. Public CI proves only this portable reference model, not private RAHM production execution or live delivery/ACK.


## Six-pack daily validation batch

The current base A/B/C entries are loaded from the single canonical file `config/palang_daily_schedule.json`: A 00:01, B 01:01, C last-configured 22:59 Asia/Tehran. The `phase_activation` block marks A/B ACTIVE and C PAUSED_PENDING_OWNER_TIME with `time: null`; 22:59 is not an active C due time. Change schedule values only through the owner's existing process and synchronize the three existing scheduler triggers as one revision. Model tests reject drift and stale values.

The portable model now plans six validation packs by default (two per A/B/C phase) and can project up to nine packs (three per phase) without creating more automations, tasks, queues, or compensations. The packs cover the anchor-event contract, compensation inventory, task-engine regression, daily mission model, clean-workspace replay, and four-repository role-safe parity. Optional packs cover intake idempotency, read-only runner-bootstrap diagnostics, and delivery/ACK/GPR separation.

A batch plan is a test plan, not an execution receipt. Only explicit outcomes count as PASS/FAIL/BLOCKED/NOT_RUN. Test-pack counts are distinct from daily compensation quota. The model's synthetic compensation inventory counts only linked and verified NEXT-051 items; unverified, historical-used, and other-queue items remain separate. No synthetic test or schedule trigger consumes a production quota or claims a live result.


## Shared temporal-root binding

The canonical LAB schedule config carries an optional, validated pointer to the Mother-owned temporal root. The current binding is `PALANG-TEMPORAL-ROOT-POINT0-UTC-20261215-001` version `1.0.8`. The loader accepts old synthetic fixtures that omit this extension, but when the field is present it fails closed on a competing root ID, a non-canonical Mother pointer, an index URL/version mismatch, or any LAB role other than `PUBLIC_SYNTHETIC_MIRROR`.

This is pointer metadata only. It adds no owner payload, private RAHM ledger data, task, queue, automation, production adapter, or authority to LAB. Mother remains canonical; RAHM remains private execution/evidence storage.


## Current source test inventory

- `tests/test_public_task_lifecycle.py`: 14 test methods.
- `tests/test_public_daily_scheduler.py`: 32 test methods.
- The current `task-engine-model-ci.yml` workflow runs the scheduler suite and repeats it from a clean source snapshot. The lifecycle suite's local command above is separate. Source counts are not proof of a latest hosted PASS.


## Operational-authority boundary — public test fixture only

The schedule values in this repository are **synthetic test-fixture inputs**, not the live owner-approved Palang A/B/C schedule and not a production scheduler source. In particular, this fixture's B=01:01 and C=PAUSED_PENDING_OWNER_TIME are historical model-test values from the 2026-12-16 fixture revision. They must not be copied into, used to update, or treated as a read-back of the private production control plane.

The live operational schedule, automation bindings, phase receipts and production control-plane state remain in the private RAHM/Copy2 repository and must be read from its current Main and canonical evidence before any operational decision. Mother remains the owner-facing canonical authority and return point. This public LAB lane may validate only the synthetic contract; its test fixture never authorizes or changes production execution.
