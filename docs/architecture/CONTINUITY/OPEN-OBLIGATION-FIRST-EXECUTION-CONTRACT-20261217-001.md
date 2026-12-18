# Open-Obligation-First Continuity Control — v0.1.0
Date: 2026-12-17
Parent: POINT-0/GOLDEN → CURRENT-145 → NEXT-051 → POINT-ESKAN → 0.0
Status: SANITIZED ARCHITECTURE MIRROR; NOT RUNTIME PROOF

## Purpose
Prevent unfinished obligations and incomplete outputs from disappearing between interactions. This is an additive child contract. It creates no new root, queue, task, mission, scheduler, ledger, or connection.

## Mandatory turn order
1. Recover the live fixed pointer and canonical ledger.
2. Reconcile OPEN, PARTIAL, HOLD, RECOVERY-REQUIRED and incomplete-output records against exact source IDs and receipts.
3. Select the oldest dependency-ready obligation using stable priority and creation sequence.
4. Execute one bounded unit before lower-priority new work.
5. Preserve blocked work with exact blocker, dependency, last verified evidence and resume location.
6. Capture INPUT and OUTPUT independently; event registration is not task completion.
7. Close only after acceptance evidence and independent read-back.

## Separate state dimensions
- Event custody: INPUT_CAPTURED / OUTPUT_CAPTURED / TIME_BOUND / RECEIPTED.
- Work lifecycle: OPEN / READY / RUNNING / PARTIAL / BLOCKED / DONE_WITH_EVIDENCE.
- Delivery: PREPARED / SENT / RECEIVED / ACKNOWLEDGED.
- Validation: NOT_RUN / RUNNING / PASS / FAIL / UNVERIFIED.
A receipted output may still describe partial work. Local tests do not prove hosted CI, deployment, transport or ACK.

## Single-queue reducer
Every obligation has stable ID, parent, creation sequence, priority, dependencies, state, evidence references, blocker and resume reference. Order eligible work by P0/P1/P2, then oldest creation sequence; dependencies must be satisfied. Blocked work remains visible. New defects and follow-ups become child obligations in the existing queue. Duplicate replay links to the existing item. No automatic DONE transition.

## Incomplete-output recovery
Retain original output unchanged; create a linked recovery obligation; fetch exact source by ID/path/SHA; resume at first missing stage; independently read back recovered artifact; close only the recovery child.

## Interruption and acceptance
At the first subsequent active invocation, run recovery before new work. No background execution is claimed during total disconnection without a verified external executor. Acceptance requires schema, reducer/order, dependency, replay, recovery, interruption, clean-workspace and exact-head validation plus deployment/read-back evidence.

## Proof boundary
This document is a sanitized architecture mirror only. It does not claim a deployed runtime, automatic capture, private Runner, live GPR, delivery or ACK.


## Golden Flourishing Point adoption — 2026-12-17

This sanitized public mirror adopts the open-obligation-first continuity rule as a permanent foundational invariant under the existing architecture chain. Its four requirements are: owner is not the reminder/queue manager; pending work is recovered before lower-priority new work; event capture, lifecycle, delivery, validation and acknowledgement remain separate; material discoveries and incomplete outputs become tracked follow-up obligations in the sole existing queue.

This creates no new root, queue, mission, scheduler or connection. It is an architecture adoption record, not proof of deployed runtime. Automated capture, reducer execution, recovery worker, hosted runner and end-to-end acknowledgements remain subject to separate tests and read-back.
