# Owner ↔ Project Execution — dual simulation and shared-root connection

**Record:** OWNER-MESSAGE-EXECUTION-SIMULATION-CONNECTION-20261204-001  
**Recorded at:** 2026-12-04T10:05:16Z = 2026-12-04T13:35:16+03:30 (Asia/Tehran)  
**Owner / final authority:** احمد نژادحسینی  
**Lane:** COPY3

## Canonical connection — preserve, do not duplicate

- Sole root: `POINT-0/GOLDEN`
- Continuity: `POINT-0/GOLDEN → CURRENT-145 → sole NEXT-051 → existing GPR`
- Existing queue: `PALANG-SHARED-MISSION`
- Existing Connection ID: `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`
- 0.0 is the owner-input, correction, receipt and return anchor beneath the same root. It is not a second root, queue, ledger or connection.
- One logical connection has bidirectional semantics and one ON/OFF state. Repeated inputs append events to the same connection; they do not create parallel lines.

## Owner's actual objective

The owner must be able to send a message that changes the direction or corrects work already underway. The message must enter the project as an actionable, parent-linked input; it must not remain a chat-only instruction or a detached report.

The intended loop is:

`OWNER MESSAGE → 0.0 INTAKE → CLASSIFY → NEXT-051 → AUTHORIZED PROJECT WORK → VALIDATE → OWNER DELIVERY PACKAGE → OWNER CORRECTION / ACCEPTANCE → SAME 0.0 LINEAGE`

Every new owner message must bind to the same goal/root and a verifiable parent receipt. The project must return a compact package the owner can inspect, correct and use to direct the next step.

## Simulation 1 — scheduler capacity and compensation routing

Model the connected scheduler with exactly three registered recurring entry points: A, B and C. A missed daily activation or compensation does not require a fourth/fifth automation. It remains an OPEN logical task under the existing NEXT-051 queue and can be selected by an existing A/B/C activation.

Compensation serials are allocated independently by stage, for example `A.000001`, `B.000001`, `C.000001`. Those labels identify linked stages in one compensation mission; they do not create three quotas. The mission declares its underlying missed quota count explicitly and may consume no more than that count.

C checkpoint `2026-12-04 13:30 Asia/Tehran` is a simulation target only, not a new automation schedule and not evidence that C executed. A C quota decision remains fail-closed: B must have a durable DONE WITH EVIDENCE receipt, matching source/test/clean-workspace SHA, exact-head successful CI, independent read-back and actual completion time; C must start at least 60 full minutes after B's actual `completed_at`. In this interaction, the 13:30 simulation checkpoint is DEFERRED for execution because the actual B completion was 13:15:28 Tehran; the 60-minute threshold is 14:15:28 Tehran.

## Simulation 2 — owner message → project correction → owner package

The input classifier has four explicit outcomes:

- `NEW`: append one 0.0 event and one task to the existing NEXT-051 queue.
- `CORRECTION`: append a revision linked to a named existing task; do not overwrite the old record and do not create a parallel task.
- `SUPERSEDES`: append a superseding revision linked to the earlier owner instruction; preserve the earlier record and its receipt.
- `DUPLICATE`: link to the exact prior fingerprint; do not create another task. Similarity alone is not enough to call an input duplicate.

The simulation produces a return package containing the owner input ID, parent receipt, classification, target task, proposed project action, content digest, read-back state, blockers, recovery/rollback route, next action, production state and owner-decision state. A correction can point at the same task and change its direction without losing the previous version.

**Simulation boundary:** the in-memory simulation proves the designed routing behavior only. It does not prove live ChatGPT message capture, durable GitHub persistence, owner-device delivery or ACK. Live persistence must pass through the existing private PL adapter and existing RAHM ledger with an independent read-back.

## Two stages of capability

1. **Simulated now:** exercise capacity, input classification, append-only correction, parent continuity, C's hard gate and owner return-package structure with deterministic tests.
2. **Next executable stage:** connect the same tested contract to the existing private PL intake adapter and the actual project worker; read the event, task/revision and resulting project state back from the existing private ledger; then prove that a later owner message can correct that same task and receive a new versioned owner package. No new automation, root, queue, bridge or connection is needed.

## Four-repository responsibility

- **MAIN:** owner governance and canonical reference pointer; read-only to executors.
- **RAHM / Copy2:** private executable candidate, input adapter, task engine, tests and evidence. Private payloads remain here.
- **MASTER:** sanitized reference, training and validation mirror; no private ledger payloads.
- **Copy3:** sanitized, architecture-only proposal and external-contributor boundary; no Copy2 runtime state, credentials or private receipts.

## Public proposal boundary

This document publishes only the sanitized architecture contract. It describes the three-slot scheduler model, append-only owner correction flow, single shared root/queue/connection, receipt requirements and the two simulation layers. It intentionally excludes private RAHM paths, branch names, runtime payloads, exact private receipts, credentials and Copy2 implementation state.

Copy3 can propose and test sanitized interfaces in its own public candidate lane. It cannot receive private project messages, access Copy2/RAHM, write MAIN/MASTER, or promote a candidate.

## Operating safeguards

- `ON-VALIDATION = ON`
- `PRODUCTION = OFF`
- `MERGE / PROMOTION = OFF` pending technical gates and the owner's separate final decision.
- No protected-branch write, merge, production activation, host admission, fabricated ACK or promotion is implied by this record.
- Any test, simulation, proposal or CI pass must be labelled at its actual evidence level. A passing simulation is not live end-to-end execution.


## Validation boundary — sanitized status

The dual-simulation contract has an executable private candidate and an exact-head test receipt in its isolated implementation lane. This public Copy3 reference intentionally omits private branch names, code SHAs, run IDs and private receipt details. The tests do not imply live owner-message capture, private workspace access, production execution, owner delivery/ACK or promotion. Copy3 remains architecture-only.


## Sanitized implementation maturity note

The owner-correction model now has a tested private implementation candidate with append-only task revisions, parent/task existence checks, exact read-back and clean-workspace coverage. The public proposal records only the architecture shape and evidence boundary. No private branch, owner message, task ID, revision ID, source SHA, run ID, receipt or runtime data is published here. Live public-host execution, owner-device delivery, owner ACK and promotion remain unproven.


## Owner-directed correction — validation status (sanitized)

The owner correction path now has a durable append-only correction record linked to the existing owner mission and same task in the private RAHM ledger. The original task is preserved; no parallel task/queue was created. Its implementation and tests passed in the isolated private Copy2 proposal lane, including exact-head and clean-workspace verification. This public architecture mirror omits the private owner payload, IDs, comments, receipts, branch names and hashes. The candidate is not merged/promoted and production remains OFF; owner-device delivery/ACK and independent HOST-002 recovery remain separate open gates.


## Latest private-candidate validation (sanitized)

The owner correction IN and same-task append-only revision have durable private-ledger read-backs. The private Copy2 proposal's latest exact HEAD passed 190 primary and 190 clean-workspace tests on the same SHA, including the owner-correction and owner-package test coverage. Private task/receipt identifiers, branch details and payloads are intentionally omitted from this public Copy3 reference. No default-branch merge, promotion, production activation, owner-device delivery/ACK or independent HOST-002 recovery is claimed.


## Final candidate validation status (sanitized)

The private owner-correction record, same-task append-only revision and candidate-application record have durable read-backs in the isolated RAHM ledger. The latest exact private Copy2 candidate passed 190 primary and 190 clean-workspace tests on one matching SHA. The public proposal remains architecture-only and contains no private owner payloads or ledger IDs. No default-branch merge, promotion, production activation, owner-device delivery/ACK or independent HOST-002 recovery is claimed.


## Consolidated owner-deliverable maturity — sanitized

The owner correction IN, same-task append-only revision and candidate application have now completed private RAHM workflow persistence and exact read-back. The private implementation candidate passed exact-head and clean-workspace tests. The live external CL transport/receiver ACK substep was skipped, so no external delivery or ACK is claimed. This public architecture lane contains no private owner payload, ledger IDs, receipt IDs, branch names or source hashes. No merge, promotion, production activation or independent-host recovery is claimed.


## 10. Repo4 → owner → MAIN approval route — 2026-12-04

- This remains a child of the same `POINT-0/GOLDEN` and 0.0 connection; no second root, queue, task family, or Connection ID is introduced.
- Copy3 is the public proposal source. The new deterministic scenario is documented at [OWNER-TO-PALANG-REPO4-OWNER-APPROVAL-SIMULATION-20261204-001](../OWNER-TO-PALANG-REPO4-OWNER-APPROVAL-SIMULATION-20261204-001.md) and implemented in `tools/owner_approval_route_simulator.py` with regression tests.
- Route under test: `COPY3 → Palang-first review → private RAHM/Copy2 → sanitized MASTER mirror → MAIN owner-review package`.
- A correction must append to the existing task with its parent receipt. Missing parent evidence, private payload leakage, failed read-back, a changed Connection ID, or an exact-head mismatch stops the route.
- The scenario stops at `OWNER_APPROVAL_PENDING`. A simulated approval never merges, promotes, or activates production. Raw owner content and private ledger receipts remain in RAHM.
- The owner-review destination is MAIN PR #234, package path `docs/0.0/OWNER-PACKAGE-20261204-004.md`. This is a proposal hand-off, not proof of automatic cross-repository transport.
- Current gates: automatic Copy3 webhook, direct ChatGPT message capture, live GPR/CL, owner-device ACK, independent HOST-002 recovery, MAIN merge, promotion, and production remain NOT VERIFIED / OFF.
