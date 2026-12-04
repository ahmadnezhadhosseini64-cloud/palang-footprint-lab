# PL — Daily GPR Task Engine Operating Model

- Model ID: PALANG-PL-GPR-DAILY-TASK-ENGINE-001
- Parent: POINT-0/GOLDEN / PALANG-ROOT-COMMON-OWNER-PL-BIRTH-20261202-001
- Queue: NEXT-051 only
- Living task register: MAIN Issue #218 (Thought Room / Chaos Room tasks)
- Bridge: Publisher Effect / GPR
- Connection ID: PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001
- Authority: owner/architect Ahmad Nezhadhosseini
- State: operating model defined; runtime automation and daily scheduler NOT YET VERIFIED

## 1. Purpose

PL is the single execution and return engine across the four role-bound environments. It converts one direct owner instruction into a bounded, traceable task; selects the correct repository role; executes, tests, and gathers evidence; and returns a PR/evidence package through the one GPR connection. It does not create a new queue or connection.

## 2. Task state machine

RECEIVED → IDENTIFIED → ROOT_BOUND → SCOPE_CHECKED → ASSIGNED → EXECUTING → TESTING → EVIDENCE_READY → PR_RETURNED → INDEPENDENT_READBACK → OWNER_DECISION

Holding states: BLOCKED, ERROR_OFF, OPEN_UNVERIFIED, OWNER_REVIEW, ACCEPTED, REJECTED. A task cannot move to ACCEPTED solely because a document or PR exists.

## 3. Environment routing

- MAIN / Copy1: root index, canonical GPR, mother reference, owner-approved integration.
- MASTER: invariant/foundational mirror; no independent root or authority.
- Copy2 / RAHM: implementation, tests, recovery, bounded candidate code.
- Copy3 / Chaos Room: observation, hypotheses, adversarial analysis, pressure-test design, failure forensics, learning extraction; candidate output only.

No external host receives scope until the owner selects and admits it. Identity declaration is not authentication.

## 4. Command and idempotency rule

A direct owner command identifies or inherits a task only when its target and scope are unambiguous. PL binds it to POINT-0/GOLDEN and NEXT-051. If a matching task ID, scope, and source SHA already exist, PL resumes or updates that task and appends an event receipt; it does not duplicate the task, root, queue, or connection. A materially different scope or source SHA requires a new child task identity under the same queue.

## 5. GPR flow and shared ON/OFF

OUT: owner-approved scoped instruction/package → manifest → endpoint/source SHA check → permitted transfer → independent destination read-back → receipt.

IN: result/evidence/package → source and manifest verification → quarantine/intake → tests → independent read-back → receipt → root/MAIN task update.

Both directions use the same connection ID and one shared ON/OFF state. OFF stops both directions and preserves state/history. ERROR on source, endpoint, scope, hash, output, tests, receipt, or read-back requires OFF. Recovery requires diagnosis, repair in an authorized isolated environment, positive/negative tests, exact-SHA read-back, and owner decision before ON. IN never auto-promotes.

## 6. Evidence receipt

Every task records: task ID; parent root; NEXT-051 and optional Issue #218 link; owner instruction reference; repo/branch/path; host identity and scope if applicable; source/result commit and blob SHA; UTC event timestamp and derived Asia/Tehran display; test commands/results; evidence digest; PR URL; connection ID/state; errors; recovery and resume pointer; owner decision.

## 7. Daily cycle and schedule boundary

The daily task core is persistent and repeatable; the scheduler is a separate implementation concern. A daily run should reconcile the existing queue, identify overdue/open tasks, inspect new evidence and PRs, run only authorized checks, update task receipts, and return a concise owner-facing result. It must be idempotent and must not create another queue. No daily schedule is claimed active by this specification.

## 8. Completion and safety

Complete means reproducible execution, exact source SHA, passing relevant tests, independent read-back, recovery proof when required, and explicit owner acceptance for promotion. Otherwise report the precise blocked/open reason. Branch protections remain intact; do not bypass required review. No host or automation writes/merges/promotes into MAIN or MASTER by itself.

## 9. Growth and extraction

The model is living. New task families, checks, and learning can be added under POINT-0/GOLDEN and NEXT-051. Extraction must include this model, root charter, canonical GPR contract, current connection state, receipts, SHAs, and resume pointer so a fresh host can recover without chat memory.


## 10. POINT-STAR — bounded reversible movement and PR/PL lifecycle

The daily engine follows the same [POINT-STAR reversible-step model](../POINT-MOVEMENT/POINT-STAR-REVERSIBLE-STEP-ENGINE-001.md), attached to EVT-0326 and the existing NEXT-051 queue.

- Step backward: read-only independent lookup of the nearest accepted predecessor, source SHA, prior event/time anchor and receipt. No automatic rollback or mutation of historical refs.
- Step forward: exactly one child task and one PR candidate, each linked to the same parent task/root/queue/Connection ID.
- PR remains a proposal. The owner chooses which PR, if any, is accepted into PL; acceptance requires ON plus a fresh exact-PR/head-SHA authorization and test/read-back evidence.
- PL returns through an evidence-backed PR. No PL task, host, AI model or workflow self-merges or promotes.
- Same task ID + same source SHA + same scope resumes the existing task; conflicts fail closed rather than creating duplicate work.

Model default is OFF. Proposal preparation and read-only search may continue, while GPR transfer and PR→PL acceptance remain blocked until the owner authorizes ON for the exact operation. A live switch remains NOT VERIFIED.


## 11. POINT-STAR Copy2 policy execution evidence

The Copy2 movement policy implementation is merged as PR #26 and has an exact-head hosted CI receipt: [POINT-STAR Copy2 CI receipt](../POINT-MOVEMENT/POINT-STAR-COPY2-CI-RECEIPT-20261202-001.md). The hosted run tested 34 tests on the exact PR head and passed the PR identity guard. This proves the evaluator's local policy behavior, not a running PL service, persistent switch or cross-repository GPR transfer. PL remains owner-directed and only an owner-selected PR may become a PL task after ON plus exact-scope authorization.


## 12. Outage, reconnect and agent-entry controls

Before every new PL operation, the task engine resolves three separate states: client internet, each of the four repository endpoints, and the shared Publisher Effect. If client internet is OFF even while all repository links remain CONNECTED, keep repository inspection read-only and hold both GPR directions plus PL effects at ERROR_OFF.

After reconnect, reconcile root, NEXT-051, Connection ID, all repository refs/SHAs, receipt chain, event sequence and resume pointer. No PL task resumes until that reconciliation passes. Even then the shared state remains OFF until the owner separately authorizes restoration after tests and read-back.

An external agent with a verified identity receipt and owner admission may submit a scoped PR to Copy3 only. It never creates or executes PL. Only the owner and Palang Yaar (under a bound owner instruction) operate PL; the owner alone selects PR→PL and controls promotion/ON. See [the outage/agent model](../POINT-MOVEMENT/POINT-STAR-OUTAGE-AGENT-BOUNDARY-001.md).


## 14. POINT-STAR hardening read-back

Copy2 PR [#30](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint/pull/30) merged with exact tested head `f1eb6840b06dd3c4175b267d76ce28ff71c7eedc`, merge SHA `beb11599ade5e38a157cf37d9bd95cf4648e9ab5`. GitHub Actions run `46842337112` / job `143325861497` passed **63 tests** and the exact PR identity guard.

The daily task engine must preserve `ERROR_OFF` as a latched state after reconnect and reject unsafe external-agent path scope across POSIX, Windows, UNC and percent-encoded forms. The engine may resume observability and read-only reconciliation; it may not clear the error latch, restore ON, accept PR→PL or promote. Only the owner can authorize restoration on the same Connection ID after tests, exact read-back and recovery proof.

Receipt: [POINT-STAR ERROR_OFF/path hardening exact-head CI](../POINT-MOVEMENT/POINT-STAR-ERROR-LATCH-PATH-HARDENING-CI-RECEIPT-20261202-001.md). Runtime and live Publisher Effect remain NOT VERIFIED.

## 15. EVT-0329 — Operational delegation and owner decision return

- Source event: [EVT-0329](../../architecture/BEHAVIOR-TRACE/EVT-0329-OWNER-DELEGATED-EXECUTION-AUTHORITY-2026-12-03.md).
- Time binding: [TIME-BINDING-EVT-0329](../../architecture/BEHAVIOR-TRACE/TIME-BINDING-EVT-0329-DELEGATED-EXECUTION-2026-12-03.md).
- Palang Yaar may independently select the safe technical sequence and complete ordinary in-scope work: inspect, reconcile, implement on authorized branches, test, read back, recover, and update the living MAIN register.
- Do not ask the owner to approve each ordinary technical tool call when it is within the recorded scope. Stop and report a concrete blocker when a real credential, permission, independent review, destructive change, protected-branch promotion, or owner-only authorization is required.
- The role boundary stays fixed: MAIN/Copy1 is the mother and decision register; MASTER is the foundational mirror; Copy2/RAHM is implementation/test/recovery; Copy3 is the observation and candidate lane. No new host is assumed or admitted.
- Every completed task returns a pinned package containing event/time links, parent root and NEXT-051, repository role/ref, exact commit and blob SHAs, tests/CI, independent read-back, known limitations, recovery pointer, and recommended next action.
- When a genuine owner decision is needed, show the preferred decision form with exact target PR/head SHA and the unfilled `APPROVE / HOLD / REJECT` field. Never fill it in as the owner.
- No extra queue, Connection ID, Publisher Effect, or switch is created. Production switch remains NOT VERIFIED; no automatic ON.
