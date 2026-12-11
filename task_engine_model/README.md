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
