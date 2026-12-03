# POINT-0/0.0 — Paired GPR OUT/IN and one shared ON/OFF execution contract

**Parent:** `POINT-0/GOLDEN → CURRENT-145 → sole NEXT-051 → existing GPR ↔ V`  
**Child identity:** `0.0 / EVT-0330` — not a new root, queue, checkpoint family, connection, or authority source  
**Owner / final authority:** احمد نژادحسینی  
**Technical partner:** Palang Yaar — analysis, bounded implementation, testing, follow-up, recovery, and return of evidence  
**Connection ID:** `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`  
**Repository roles:** MAIN/Copy1 (mother), MASTER (reference mirror), Copy2/RAHM (isolated implementation and recovery), Copy3 (Chaos Room / adversarial proposal)  
**Status:** architecture and transfer packet prepared on four existing proposal branches; live production transfer and switch enforcement remain NOT VERIFIED.

## 1. Non-negotiable authority invariant

Authority originates only from the owner, احمد نژادحسینی. Palang Yaar may independently sequence and perform ordinary technical work within the owner's delegated scope and authorized repository branches. This does not transfer ownership, final decision authority, GitHub review identity, provider permissions, or permission to bypass protections.

No second owner, root, queue, bridge, Connection ID, or host is created. No system, host, PR, workflow, or returned IN payload may approve itself, expand scope, merge itself, or promote its own output. A PR is a reversible proposal, not acceptance.

## 2. One connection, two directions, one switch

OUT and IN are two directions of one GPR connection. They share the exact Connection ID above and one state machine. There are not two independent switches.

| State | OUT | IN | PL dispatch / PR→PL acceptance | Required behavior |
|---|---|---|---|---|
| `OFF` | Blocked | Blocked | Blocked | Safe default; preserve receipts and read-only inspection |
| `ON` | Allowed only for fresh, scoped, validated task | Allowed only for scoped evidence/result return | Allowed only after exact gates | No blanket access; no bypass of owner or repo gates |
| `ERROR_OFF` | Blocked | Blocked | Blocked | Sticky fail-closed state after mismatch, stale SHA, missing receipt, failed test, scope violation, endpoint/auth failure, or failed read-back |

**Default:** `OFF`. Missing or ambiguous state resolves to OFF. Any integrity/security/continuity failure moves the shared connection to `ERROR_OFF`; one direction failing stops both directions. No automatic restart or automatic return to ON is allowed.

Only the owner can authorize restoration to ON after the failure is diagnosed, corrected, tested in both directions, independently read back, and presented with exact evidence. An ON decision is time- and scope-bounded and does not create credentials or blanket write access. Owner-authorized technical work in a proposal branch does not itself switch the production connection ON.

## 3. OUT contract — mother/root to execution lane

OUT sends a bounded instruction and immutable source receipt from the mother/root toward an authorized execution lane.

Mandatory gates, in order:
1. Read the one canonical owner instruction and task identity from MAIN / NEXT-051.
2. Confirm current shared state is ON for this exact task; otherwise stop without dispatch.
3. Bind source repository, source commit SHA, allowed paths, task scope, destination role, expiry, nonce/idempotency key, and expected destination base SHA.
4. Reject stale/missing SHA, unknown endpoint, out-of-scope paths, secret-bearing payloads, duplicate/replayed nonce, or destination base drift before creating a candidate branch.
5. Transfer only to an isolated proposal branch; never write directly to protected MAIN/MASTER/GOLDEN or a canonical default branch.
6. Read destination commit, tree/blob SHAs, file contents, and resulting PR head/base back independently.
7. Return an OUT receipt with source SHA, destination SHA, manifest digest, exact paths, connection state, UTC time, test evidence, and recovery pointer.

OUT PASS requires exact source-to-destination equality for every authorized file, forbidden-write negative tests, idempotency/replay tests, and independent destination read-back. A dispatch attempt or PR creation alone is not OUT PASS.

## 4. IN contract — execution lane to mother/root

IN returns results from an execution lane to MAIN as evidence and a reversible proposal. IN never returns authority.

Mandatory gates, in order:
1. Confirm the same shared connection is ON for this exact return task.
2. Bind the execution receipt to the original owner task, root, NEXT-051, Connection ID, source/base SHA, candidate SHA, exact changed paths, and execution identity.
3. Verify tests/CI against the exact candidate SHA; separate unit/mock evidence from live provider evidence.
4. Verify result integrity, evidence digest, scope, no secret leakage, no unauthorized path, no hidden deletion, and no direct protected-branch write.
5. Independently read the candidate PR head/base and all returned files from GitHub.
6. Return to MAIN as a PR/receipt with PASS/FAIL/BLOCKED labels and a recovery pointer; never auto-merge or auto-promote.
7. Require the owner's explicit decision at the applicable approval gate. Independent reviewer requirements remain in force.

IN PASS requires complete exact-SHA evidence, integrity and scope validation, independent read-back, positive and negative tests, and proof that no returned payload can change owner authority or merge state. A green mock test alone is not live IN PASS.

## 5. Paired acceptance — both directions are required

The GPR connection is not accepted as operationally bidirectional unless OUT and IN each pass independently on the same connection identity and shared state machine. Test both directions under:
- normal operation and exact SHA;
- OFF and missing/ambiguous state;
- ERROR_OFF latch and no automatic restart;
- stale source SHA and destination-base drift;
- duplicate/replayed nonce and duplicate delivery;
- partial transfer, interruption, process restart, and resume;
- wrong endpoint, forbidden path, unexpected file, and secret-like payload;
- malformed/missing receipt, hash mismatch, corrupted evidence, and failed read-back;
- reviewer/owner approval missing, stale, or bound to a different candidate SHA;
- attempted direct write, self-approval, self-merge, or authority escalation.

Any negative case that should block but does not block is a paired connection failure: both directions remain OFF/ERROR_OFF until repaired and re-tested. Preserve all receipts; never silently rewrite or erase a failed attempt.

## 6. Recovery and continuity

Recovery must identify the last verified source SHA, destination SHA, receipt sequence, manifest digest, task ID, connection state, and resume pointer. Reconcile all four repository endpoints read-only before resuming. Unexpected drift, conflicting roots, missing evidence, or ambiguous state remains ERROR_OFF. Recovery is not a new queue or connection; it resumes the same NEXT-051 task lineage.

## 7. Transfer and synchronization boundary

This contract and its event/time references are being proposed on the existing PR branches in all four repository roles. That is a branch-level mirror transfer only. It is not a merge into any default branch, not proof that all four `main` branches are synchronized, and not a live OUT/IN data-plane transfer.

Each repository remains independently gated. MAIN is the mother reference. MASTER mirrors sanitized invariants. RAHM is the isolated implementation and recovery lane. Copy3 is the adversarial proposal lane. No PR is merged merely because its mirror matches another branch.

## 8. 0.0 execution sequence under the single NEXT-051 queue

1. **0.0-A — Contract/read-back:** verify this contract, event and time binding at the exact HEAD of all four proposal branches; compare file blob SHAs and confirm all point to the same parent root, queue and Connection ID.
2. **0.0-B — OFF negative tests:** demonstrate that OUT, IN and PL dispatch are all blocked when OFF or ERROR_OFF; prove no auto-restart.
3. **0.0-C — OUT simulation:** run positive and negative exact-SHA, path-scope, idempotency, interruption and destination-read-back tests using fixtures/Fake API; label this simulation only.
4. **0.0-D — IN simulation:** run positive and negative evidence-integrity, exact candidate SHA, PR read-back, no-authority-return and no-self-promotion tests using fixtures/Fake API; label this simulation only.
5. **0.0-E — paired integration:** prove that both directions share one state store/connection identity and that a failure in either direction blocks both.
6. **0.0-F — live credential readiness:** document the minimum owner-controlled credentials and read/write scopes; do not request, print, commit, or store secret values in issues or files. If credentials are unavailable, keep live transfer BLOCKED and continue safe simulation work.
7. **0.0-G — live canary proposal:** only after simulation PASS, present a bounded owner decision packet for one non-sensitive, reversible canary; execute only under fresh owner-authorized ON and approved provider permissions.
8. **0.0-H — recovery proof:** interrupt the canary, preserve receipts, recover from exact SHAs, reconcile all four endpoints, and prove no duplicate or unauthorized side effect.
9. **0.0-I — owner decision:** return exact evidence and an unfilled APPROVE / HOLD / REJECT field. Merge, promotion, host admission and production ON remain distinct owner/repository gates.

The steps are ordered children of the existing NEXT-051 work, not new parallel tasks or queues. Reuse existing Copy2 PRs #20/#21/#13 for runtime, Publisher Effect and durable intake; do not create duplicate implementation PRs.

## 9. Truth boundary

At this point, only the architecture packet and branch-level mirror updates are being transferred. Existing Copy2 PR #20 has exact-head prototype CI evidence (47/47 plus clean-workspace 47/47) on its recorded tested SHA, but uses Fake API. Existing PR #13 has 165/165 plus clean-workspace 165/165 on its recorded tested SHA, while its live CL path is explicitly blocked by missing read-only MAIN token. Neither proves live two-way transfer or production switch enforcement.

**Current state:** model default OFF; production ON/OFF enforcement NOT VERIFIED; live OUT NOT VERIFIED; live IN NOT VERIFIED; paired GPR operational acceptance OPEN; four default branches not claimed merged/synchronized; no new host admitted.
