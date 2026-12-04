# Palang 0.0 — PIN / FOLLOW / OPEN-GATE simulation

- **Anchor:** `PALANG-0.0-PIN-FOLLOW-OPEN-GATES-20261204-001`
- **Owner / final authority:** احمد نژادحسینی
- **Technical coordinator:** Palang Yaar
- **Source lane:** Repository 4 / Copy3 / public Chaos Room
- **Purpose:** simulate exact-source pinning, append-only follow/correction, owner-package return, and fail-closed handling of project obligations that must remain OPEN.
- **State:** `SIMULATION_ONLY / OWNER_REVIEW_PENDING`

## 1. Canonical attachment — no new root, queue, or connection

This anchor is a child under the existing architecture only:

`POINT-0/GOLDEN → CURRENT-145 → sole NEXT-051 → existing GPR`

- Existing queue: `NEXT-051` / `PALANG-SHARED-MISSION`.
- Existing Connection ID: `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`.
- Existing 0.0 / POINT-STAR remains the parent. This record creates no competing root, queue, ledger, bridge, host identity, or connection.
- Repeated follow-ups append to the existing event/task lineage. They do not overwrite a pinned source or create parallel task history.

## 2. Simulation contract

The Copy3 model exercises four bounded operations:

1. **PIN:** bind one exact repository, ref, full commit SHA, file path, and SHA-256 content digest. The pin is immutable; an updated source requires a separately identified version or supersession, never an in-place edit.
2. **FOLLOW:** append a new event linked to its parent receipt, same queue and same Connection ID. `CORRECTION` and `SUPERSEDES` must name an existing task; the old task and revisions remain intact. `DUPLICATE` links to an existing target rather than creating duplicate work.
3. **REVISE:** append a unique revision ID and digest. The previous revision remains byte-preserved and independently readable.
4. **RETURN:** assemble an owner package with source pin, event/parent, target task, revision digests, exact proposal head, open gates, owner decision, and the next authorized path.

The simulator is deterministic and offline. It does not call GitHub, capture native ChatGPT messages, write private RAHM ledgers, execute tasks, deliver a message, infer ACK, change a branch, or promote/close a project obligation.

## 3. Closure rule — what must stay OPEN

A simulation pass, documentation mirror, CI pass, `SENT`, or a successful write is not a closure receipt. A project gate can be considered closed only when the exact source SHA, test SHA, clean-workspace SHA, independent read-back, live execution proof, and explicit owner `ACCEPT` all agree. Otherwise it remains `OPEN` with its blocker and next proof step attached.

The current carried-open obligations are:

| Gate | State | Why it remains open | Next evidence required |
|---|---|---|---|
| Native owner-message capture | OPEN | A user message can be relayed into the project; always-on native ChatGPT capture is not proven | Authenticated native capture, parent receipt, independent read-back |
| Live GPR/CL OUT-IN | OPEN | Live receiver transfer was skipped; no transfer PASS | Owner-authorized live transfer and independent receiver read-back |
| Historical OUT-07 | OPEN | `SENT / DELIVERY_UNKNOWN` is not ACK | Resolve exact delivery ID and payload digest with receiver proof, or retain UNKNOWN |
| HOST-002 cold-start recovery | OPEN | Independent fresh-host recovery is not proven | Clean independent host recovery using exact refs, SHAs and receipts |
| MAIN Living Architecture Audit artifact | OPEN | Prior audit could not complete artifact upload/read-back due storage quota | Exact-head rerun, artifact publication and read-back |
| Four-repository default-branch reconciliation | OPEN | Proposal-branch copies/read-backs do not prove default-branch integration; role-specific charters require additive reconciliation | Exact ref/blob comparison, additive reconciliation, required decisions |
| Selected Copy3 candidate review | OPEN | The selected Copy3 candidate still requires an independent approving review on its current head | Write-authorized reviewer approval of the current head; re-fetch that SHA |
| Production GPR / shared ON | OPEN | Production remains OFF; simulation and branch tests are not activation | Keep OFF until owner authorization and all exact-scope runtime gates pass |

These are not marked closed by this package. The list is a minimum current known-open set, not a declaration that no other obligations exist. The central living register remains MAIN Issue #218 / NEXT-051.

## 4. Simulated owner-direction path

`COPY3 SIMULATION → OWNER REVIEW PACKAGE → PRIVATE RAHM/COPY2 TRIAGE → SANITIZED MASTER MIRROR → MAIN OWNER APPROVAL`

- Copy3 supplies a public, sanitized simulation proposal only.
- The owner reviews the package and may approve, hold, reject, or correct it.
- RAHM/Copy2 is the private execution and evidence lane. Raw owner input and private receipts stay there.
- MASTER receives a sanitized reference/training mirror only.
- MAIN receives the canonical owner package and root/index pointer for owner review.
- No step in this route authorizes automatic transfer, owner approval, merge, promotion, host admission, or production ON.

## 5. Acceptance tests

The executable test file covers exact-source pin identity, malformed SHA rejection, same-task correction, fail-closed correction without a target, one shared queue/Connection ID, append-only revisions, duplicate revision rejection, simulation-only non-closure, CI without owner acceptance, SHA mismatch, complete live-evidence closure conditions, preserved open obligations, and owner-package state.

The test fixture uses a dummy 40-character SHA to exercise validation; it is not represented as a live repository pin or delivery receipt. The GitHub Actions workflow runs tests from the exact PR head in a read-only workspace. A green run proves this simulator and its tests on that SHA only; it is not proof of live GPR, delivery, independent host recovery, or production state.

## 6. Owner decision

- Proposed disposition: `HOLD_FOR_OWNER_REVIEW`.
- Owner decision: `PENDING`.
- `ON-VALIDATION`: ON only within existing authorized validation scope.
- `PRODUCTION`: OFF.
- `MERGE / PROMOTION`: OFF pending the owner's separate decision and repository review gates.
- No historical receipt is rewritten and no previously open obligation is closed by this simulation.


## 7. Exact owner correction 002 — simulation application receipt

- Sanitized correction ID: `OWNER-DIRECTION-CORRECTION-20261204-002`.
- Existing parent receipt: `PR3-COMMENT-7404076981` (private RAHM; raw owner content is not copied here).
- Existing target task: `INTAKE-OWNER-MISSION-20261204-001`.
- Append-only revision: `TASK-REV-OWNER-DIRECTION-CORRECTION-20261204-002`.
- The dedicated Copy3 test binds the correction to the same parent task, existing `NEXT-051` queue, and unchanged Connection ID; it asserts that no sibling task is created.
- The test also asserts that simulation cannot close the obligation while live proof and owner acceptance are absent.
- Exact simulation candidate commit: `592a06ab6811f12177f8c233037b64794eedebe6`.
- Exact-head workflow: [47332478428](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint-lab/actions/runs/47332478428) — SUCCESS; 14/14 tests passed, including the dedicated correction-002 case.
- **Result:** `COPY3_SIMULATION_APPLICATION = PASS`; `LIVE_PROJECT_APPLICATION = OPEN / NOT PROVEN`; `GPR_TRANSFER = NOT TESTED`; `RECEIVER_ACK = NOT ESTABLISHED`.

This is a real application of correction 002 to the Copy3 simulation model and test suite only. It is not a live Copy2 worker behavior change, a live GPR transfer, or an owner acceptance. The gate remains OPEN for those separate proof layers.


## 8. MAIN artifact quota — fail-closed simulation

The MAIN Living Architecture Audit currently reaches its evidence-upload step but GitHub rejects the upload because repository artifact storage is at quota. The full audit therefore remains NOT PASS even when its structural/test steps 1–20 succeed.

Copy3 now models this exact proof boundary with `evaluate_artifact_publication` and dedicated tests:
- quota/upload failure with no artifact ID → OPEN;
- upload reported successful but no independent download/read-back → OPEN;
- artifact bound to a different audit head → OPEN;
- only exact audit-head match + nonempty artifact + successful upload + matching downloaded SHA-256 → this artifact sub-gate may PASS.

This is an offline simulation only. It does not free GitHub storage, publish a MAIN artifact, or prove MAIN audit PASS. The MAIN workflow must still publish and independently read back a real artifact on its exact current head.


## 8. Seven-switch owner decision surface — connected to the same root

Owner: احمد نژادحسینی. This is a bounded validation decision surface attached to the existing owner decision record, not a new root, task, queue, ledger, or connection.

| Switch | Decision | Scope |
|---|---|---|
| SW-01 — Owner ↔ Palang-Yaar continuity | ON | Continue the same root/task/queue/connection; no parallel lineage |
| SW-02 — Palang Eye | ON | Source-bound observation of exact heads, runs, receipts and OPEN gates; no background-monitoring claim |
| SW-03 — Palang Hunter | ON | Search/excavate existing refs and compare hashes before proposing repair; no duplicate IDs |
| SW-04 — Read-only MAIN audit | ON | Read-only checks, diagnostics and evidence collection |
| SW-05 — Isolated simulation | ON | Copy3/offline simulation and exact-head tests only |
| SW-06 — Live Copy2 correction-002 application / GPR OUT-IN / receiver ACK | OFF | No live dispatch or transfer until exact receipts and independent receiver read-back exist |
| SW-07 — Merge / promotion / production GPR | OFF | No protected merge, promotion, host admission or production activation |

The previously recorded owner authorization `ON-VALIDATION / PRODUCTION-OFF` is the authority for SW-01 through SW-05 within the bounded scope above. It does not turn SW-06 or SW-07 ON. The user's current confirmation authorizes this package registration and isolated simulation; it is not interpreted as production or merge approval.

## 9. MAIN artifact gate — simulated fail-closed contract

The Copy3 simulator now checks that MAIN's artifact gate remains OPEN unless all three are true: upload succeeded, an artifact exists at the destination, and independent read-back succeeded. The current MAIN quota failure maps to all three missing proofs. A passing simulation validates the rule only; it does not create the MAIN artifact.

At the original anchor capture, the MAIN workflow requested 90-day retention. This historical observation is superseded by section 12: the current proposal workflow now requests 7-day retention and compression level 9. Neither setting frees already-consumed GitHub Actions storage or bypasses a full quota; a successful real upload and independent read-back are still required before MAIN can PASS.


## 9. Owner decision page 007 — shared root and ON/OFF boundary

The owner approved bounded continuation and validation on 2026-12-04 16:08 Asia/Tehran (minute-precision chat-context capture). The shared decision page is [OWNER-DECISION-PAGE-20261204-007](../OWNER-DECISION-PAGE-20261204-007.md). It authorizes proposal-branch propagation, isolated simulation, read-only excavation, exact-head CI and audit evidence packaging only. Live GPR transfer, receiver ACK, merge/promotion, host admission and production ON remain separately gated and are not authorized by the message.

## 10. Palang Eye / Palang Hunter continuity

The permanent Palang-Yaar duties and Eye/Hunter operating contract are defined by the mirrored [birth anchor](PALANG-YAAR-PALANG-INITIAL-OPERATIONAL-BIRTH-20261204-001.md). This Copy3 lane remains a sanitized public simulation surface; private RAHM evidence and owner payloads must not be copied here.


## 11. Exact-head artifact-quota simulation receipt

- Exact Copy3 selected PR #6 head: `8ebc1721047a1643b0aff54f2b1799395243d12a`.
- Workflow [47337079327](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint-lab/actions/runs/47337079327): SUCCESS.
- Exact test output: `Ran 23 tests`, `OK`.
- New artifact-gate cases cover quota/upload failure, missing artifact ID, missing independent read-back, mismatched audit head, and the complete matching evidence case.
- **Classification:** Copy3 offline simulation PASS; MAIN live artifact publication and MAIN full audit remain OPEN / NOT PASS.


## 11. Latest exact-head simulation receipt — owner page 007 and artifact quota

- Owner decision page 007 is present in this selected Copy3 lane and mirrored with the same content blob SHA `fd201e2429736c1a4beceffee422d7f24b806858` across all four proposal lanes.
- Exact Copy3 head: `8ebc1721047a1643b0aff54f2b1799395243d12a`.
- Workflow [47337079327](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint-lab/actions/runs/47337079327): SUCCESS; **23/23 tests**. Test blob SHA: `c39e258768c969a901a6aac4570ff08429e39c3f`.
- The tests exercise seven owner switches, reject unsafe ON for live transfer/production, and keep the artifact gate OPEN when upload, artifact presence or independent read-back is missing. This is an offline simulation; it cannot publish MAIN's artifact.
- The current MAIN audit uploader has since been changed to metadata + SHA256SUMS, fail on missing files, compression level 9 and 7-day retention. The exact MAIN run 47336896588 still failed due quota, so the real audit remains NOT PASS.
- The GitHub artifact inventory query reported 41,103 records; no deletion was performed. The current connection does not expose an artifact-delete operation.

Correction 002 remains simulation PASS / live Copy2 application OPEN. GPR OUT/IN, receiver ACK, HOST-002, default-branch reconciliation, merge/promotion and production remain OPEN/OFF.


## 12. Latest exact-head run after owner decision page 007

- Exact Copy3 head: `7444bc62e76d2bb38aac570a8859a969caa531c7`.
- Workflow [47337620678](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint-lab/actions/runs/47337620678): SUCCESS; 23/23 tests.
- The 23 tests include exact-source pinning, append-only corrections, simulation-only non-closure, seven owner switches, rejection of unsafe live/production ON, and artifact publication/read-back fail-closed cases.
- This remains an offline simulation; no MAIN artifact was uploaded by this run.

The MAIN workflow now records metadata and SHA256SUMS, fails if no files exist, uses compression level 9 and 7-day retention. The latest exact MAIN run 47337666734 still failed due storage quota with no artifact. The current GitHub connector cannot delete old artifacts; no deletion was performed. MAIN audit remains NOT PASS.


## 10. Owner Merge authorization — bounded and fail-closed

The owner has now explicitly requested Merge for the existing Copy3 → RAHM/Copy2 → MASTER → MAIN proposal route. The simulator models this as SW-07 ON for MERGE ONLY, gated by an exact open PR, non-draft status, clean GitHub merge state, exact approved HEAD, passing required checks and any required independent review. SW-06 live transfer remains OFF. Promotion, host admission and production remain OFF. Owner approval never substitutes for GitHub review or checks.
