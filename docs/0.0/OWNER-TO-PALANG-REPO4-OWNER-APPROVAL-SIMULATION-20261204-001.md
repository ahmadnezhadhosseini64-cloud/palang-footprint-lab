# Copy3 → Palang → MASTER → MAIN — Owner Approval Route Simulation

- Stable ID: `COPY3-OWNER-APPROVAL-ROUTE-SIM-20261204-001`
- Parent: `POINT-0/GOLDEN → CURRENT-145 → sole NEXT-051 → existing GPR`
- Existing queue: `PALANG-SHARED-MISSION`
- Existing Connection ID: `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`
- Lane: public Copy3 proposal and test harness
- Owner / final authority: احمد نژادحسینی
- Status: executable simulation candidate; cross-repository automation is not claimed.

## 1. Why this simulation exists

The owner needs a controlled way to steer or correct work already in progress without losing the parent task, splitting the queue, creating parallel roots, or allowing a public contributor or AI host to self-promote a proposal.

The intended route is:

`COPY3 proposal → Palang-first review → private RAHM/Copy2 evidence and implementation → sanitized MASTER mirror → MAIN owner-review package → explicit owner decision`

Copy3 never receives private PL/RAHM write access. Raw owner messages, private receipts, and private implementation payloads stay in RAHM. Only a sanitized summary, exact public source reference, and integrity digest may cross the public lanes.

## 2. Simulation components

- `tools/owner_approval_route_simulator.py`: side-effect-free state model.
- `tests/test_owner_approval_route_simulator.py`: regression tests for happy path, correction continuity, privacy, exact-head binding, read-back holds, and owner-only decision.
- `.github/workflows/copy3-host-readiness.yml`: exact-HEAD candidate workflow now runs both the existing Copy3 readiness suite and this route simulator suite.

The simulator models a correction as an append-only event on the same task. For `CORRECTION` or `SUPERSEDES`, the parent task ID must equal the target task ID and a parent receipt digest must exist. Missing parent evidence fails closed; the simulator does not create a replacement task.

## 3. Route gates and meanings

| Stage | Required evidence | Failure state |
|---|---|---|
| Copy3 intake | exact source PR and full 40-character source head | `BLOCKED_INVALID_EXACT_HEAD` |
| Palang / private RAHM | private ledger append and independent read-back | `HOLD_PRIVATE_LEDGER_READBACK` |
| MASTER | sanitized mirror and independent read-back | `HOLD_MASTER_SANITIZED_READBACK` |
| Privacy boundary | no raw private payload in public package | `BLOCKED_PRIVATE_DATA_LEAK` |
| Existing task continuity | correction points to the same parent task and receipt | `BLOCKED_CORRECTION_WITHOUT_PARENT` |
| MAIN | exact MAIN PR and full 40-character candidate head | `OWNER_APPROVAL_PENDING` |
| Owner decision | exact owner identity and reviewed MAIN head | `BLOCKED_NOT_OWNER` / `BLOCKED_HEAD_MISMATCH` |

A simulated owner approval yields `OWNER_APPROVED_CANDIDATE_ONLY`; it does not merge, promote, or turn production ON. A request for changes returns the candidate for revision while preserving the same task and append-only history.

## 4. Invariants enforced by the model

- The existing POINT-0/GOLDEN root, shared queue, and Connection ID are reused.
- No parallel root, queue, connection, or correction task is created.
- Raw owner payload and private receipts are not emitted into Copy3 or public MAIN output.
- Every route binds to exact full source and MAIN head SHAs.
- Failed private or MASTER read-back prevents forward movement.
- Owner approval is a separate, exact-head decision.
- `MERGE=OFF`, `PROMOTION=OFF`, and `PRODUCTION=OFF` remain true in every simulated outcome.

## 5. What this proves — and what it does not

When the exact-head GitHub Actions run succeeds, it proves only that this deterministic scenario model and the existing Copy3 readiness checks pass at that exact Copy3 PR head.

It does **not** prove:
- an automatic webhook from every Copy3 PR into private RAHM;
- direct interception of every message typed by the owner in ChatGPT;
- a live Copy3 → RAHM → MASTER → MAIN data-plane transfer;
- owner-device delivery or ACK;
- live GPR/CL transport or independent HOST-002 recovery;
- MAIN merge, promotion, or production activation.

The owner-directed correction path was previously exercised in the private RAHM lane and recorded with append-only revision/read-back evidence. This public simulation now tests the complete approval sequence and its failure boundaries without exporting that private payload or claiming that the current public Copy3 branch performed a new live dispatch.

## 6. Required hand-off

1. Palang-Yaar audits the exact Copy3 PR head and the changed files.
2. The private RAHM/Copy2 lane retains the raw owner input, task revision, and private receipts.
3. MASTER receives only the sanitized architecture mirror.
4. MAIN receives a package tied to an exact candidate PR head.
5. The owner reviews that exact MAIN head and explicitly approves or requests changes.

No workflow or host may skip a stage, manufacture an ACK, or treat a green simulation as owner approval.

## 7. Current gate posture

- Simulation source: added to Copy3 proposal branch.
- Regression tests: added; final exact-head result must be read from GitHub Actions.
- Automatic Copy3-to-RAHM webhook: **NOT VERIFIED**.
- Native owner-message capture: **NOT VERIFIED**.
- Live cross-repository transfer: **NOT VERIFIED**.
- Owner approval on MAIN: **PENDING OWNER REVIEW**.
- Merge / promotion / production: **OFF**.

This record is a proposal and test artifact under the existing 0.0 root. It does not alter protected default branches or grant access.

## 8A. HOST-002 pre-arrival simulation — Palang Yaar performs the Host-1 duty

The owner's instruction to "be Host-1" means Palang Yaar must exercise the HOST-002 path before a real second host arrives. This is not a new identity and does not impersonate an external host.

- HOST-002 receives only public, sanitized Copy3 read access.
- Any contribution must come from the host's own GitHub fork as a PR; it is not added as a collaborator.
- The only accepted host output path is `workspace/host-inbox/HOST-002/`, and only Markdown, JSON, or text evidence reports are permitted there.
- No credentials, secrets, private RAHM/Copy2 access, MASTER write, MAIN access, Copy1 write, direct Copy3 write, live GPR or merge authority are given.
- Palang Yaar inspects the exact fork diff before any execution, classifies it, performs bounded isolated tests, retains private evidence in RAHM, and prepares sanitized mirrors and the MAIN owner package.
- Every HOST-002 proposal HEAD change requires a fresh audit. A host label is not authentication.
- The deterministic model is `simulate_host2_intake()`; its regression tests are included in the existing route simulator suite.

The current candidate is a pre-arrival simulation. Real HOST-002 fork submission, independent identity verification, negative access probes and cold-start recovery remain NOT VERIFIED.

## 8B. One mother repository — one owner-facing surface

MAIN is the only canonical project-growth and owner-decision surface. Copy3 is the public proposal inbox; RAHM/Copy2 is the private PL execution and evidence lane; MASTER is a sanitized reference/rescue mirror. They are not independent mother projects and must not grow competing roots, queues or decision surfaces.

The owner's normal interaction is simple: ask for the state of MAIN. Palang Yaar reads the lower lanes, audits exact SHAs and returns one consolidated owner package with blockers, evidence and the next required decision. The owner does not have to navigate PRs across four repositories or coordinate a host manually.

HOST-002's only useful contribution is a bounded observation/report from its own fork. Palang Yaar handles all triage, tests, privacy review, PL work, RAHM evidence, MASTER sanitization and MAIN candidate preparation. The host cannot perform or approve those transitions.

Independent time binding: [TIME-BINDING-HOST-002-PREARRIVAL-SIM-20261205-001](../architecture/BEHAVIOR-TRACE/TIME-BINDING-HOST-002-PREARRIVAL-SIM-20261205-001.md). The bound run validates the simulator at its recorded exact source SHA only; it is not a real HOST-002 admission event.

## 8C. Passive HOST-002 use — no contribution required

Ordinary HOST-002 use means reading and using the public, sanitized Copy3 architecture. No account permission beyond public reading, no PR, no report, no code, no implementation and no credentials are required. The host may do nothing except use the published architecture. The owner and Palang Yaar retain all work and decision responsibilities.

Only when the host voluntarily reports a reproducible defect or observation does the optional fork-only text-report path apply. Palang Yaar owns all subsequent PL triage, testing, private evidence handling, sanitization and MAIN candidate preparation.
