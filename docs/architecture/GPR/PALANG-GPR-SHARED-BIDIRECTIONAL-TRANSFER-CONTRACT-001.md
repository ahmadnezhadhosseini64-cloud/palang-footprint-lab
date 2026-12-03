# GPR — Shared Bidirectional Transfer Contract (POINT-0/GOLDEN)

- Contract ID: PALANG-GPR-SHARED-BIDIRECTIONAL-TRANSFER-001
- Parent: POINT-0/GOLDEN — initial Palang architecture model
- State: FOUNDATIONAL MODEL CLOSED / SPECIFICATION ACTIVE / RUNTIME OPEN — owner-directed baseline; no production transfer is claimed
- Scope: establish one shared GPR protocol for all verified endpoints; do not create endpoint-specific bridges or a new root/queue.

## 1. Architecture and endpoint identity

The single-root repository map is:
- MAIN (`future-ai-palang-footprint`) — mother/operational canonical GPR location.
- MASTER (`future-ai-palang-footprint-master`) — foundational reference mirror.
- Copy2 (`palang-footprint`) — private owner-controlled implementation, test, stress, and recovery lane.
- Copy3 (`palang-footprint-lab`) — thought room and bounded experiment/proposal lane; PR-only return.
These four repositories are roles on one POINT-0/GOLDEN root, not a hierarchy of independent architectures. The owner may later change role assignments without creating another root. An admitted external host is a separate, owner-selected identity/workspace, not a fifth canonical repository.

Endpoint mapping is not inferred from a label. Before any route is enabled, record and independently verify endpoint ID, repository full name, owner, visibility, branch/ref, protection/permission state, current commit SHA, operator identity, direction, scope, expiry, and owner authorization receipt.

No secrets, credentials, owner tokens, private keys, or privileged control data may be put in public Copy 3 or host-visible packages.

## 2. Two directions, same protocol

**OUT / forward transfer:** source snapshot → manifest → immutable package → SHA-256 → owner authorization → destination write via least-privilege mechanism → destination independent fetch/read-back → exact content/SHA validation → authenticated receipt → source-side receipt and resume point.

**IN / return/recovery:** destination ref → independent fetch → manifest/package verification → owner authorization for intake → PL intake (quarantine first) → validation/tests → durable receipt → verified resume point. Intake never auto-promotes.

Both directions use the same receipt format and gate rules. They are two operations, not automatic reciprocal permissions.

## 3. Owner command gate

A transfer is permitted only after an explicit, fresh owner command identifies all of: GPR, direction (OUT or IN), source endpoint/ref/SHA, destination endpoint, exact scope/path set, transfer ID, and authorization expiry.

A vague request (“sync”, “connect”, “finish”, “make ready”), a prior authorization, host instruction, bot event, PR approval, or simulation is NOT a transfer command. Missing/ambiguous fields fail closed. The command author must be verified as the repository owner by the protected owner-side mechanism; conversation text alone is not authentication.

No host may authorize, issue, expand, renew, or impersonate the owner command. No auto-merge, promotion, or write to MASTER/MAIN/Copy 1.

## 4. Immutable transfer manifest

Each operation records protocol PALANG-GPR-001; unique transfer_id (never reused); direction; source endpoint/ref/commit SHA; destination endpoint/ref; explicit scope; package SHA-256 and per-file hashes/sizes; owner authorization receipt and expiry/scope; pre-write destination SHA (or EMPTY); post-write destination commit/ref/SHA and independent read-back result; validation; receipt sequence/hash; resume-point identity; and status (PREPARED, AUTHORIZED, TRANSFERRED, READBACK_VERIFIED, VALIDATED, REJECTED, or OPEN/UNVERIFIED).

No transfer is VALIDATED without independent read-back. Missing evidence remains OPEN/UNVERIFIED.

## 5. Fail-closed and recovery

Reject on endpoint mismatch, changed source SHA, expired/reused authorization, unexpected destination state, scope expansion, hash mismatch, failed tests, or absent independent read-back. Never overwrite unexpected destination state. On interruption, resume only by re-reading both endpoints and matching the transfer ID/manifest; otherwise abort and issue a new transfer ID. Receipts are append-only and tamper-evident; authentication/signing and multi-writer protection must be provided by the owner-controlled implementation before production use.

## 6. Readiness gates for Stage 2

Stage 2 (two-way transfer-ready) requires evidence for ALL gates:
1. exact endpoint registry read-back for each intended route;
2. owner-only authorization mechanism independently tested, including unauthorized-host negative test;
3. real OUT transfer in a disposable permitted destination, independent fetch/read-back, exact SHA, receipt;
4. real IN/return transfer from destination, quarantine/intake, exact SHA, receipt and resume point;
5. interruption/restart and tamper/mismatch negative tests;
6. CI/test evidence tied to exact candidate commit SHA;
7. route protections, least privilege, revocation, and no protected-root write test;
8. owner review of receipts and explicit acceptance.

**Current evidence:** none of the cross-environment production transfer gates are established by this contract. Copy2 runtime/ledger is a prototype; the five ledger tests, recovery, exact-SHA CI, endpoint identity and live two-way transfer gates remain open unless fresh evidence is attached. This file is a specification, not a transfer implementation or owner authorization.

## 7. Stage 2 owner command template (not executable as authorization until mechanism exists)

GPR AUTHORIZE <OUT|IN> transfer_id=<unique> source=<endpoint@ref#sha> destination=<endpoint@ref> scope=<explicit-paths-or-package> expires=<timestamp>

Owner must separately verify and submit through the protected authorization mechanism. The text template alone never authorizes a transfer.

## 8. Close boundary

POINT-0 foundational model is closed as a model anchor. GPR protocol specification is proposed and read-back can be verified; operational Stage 2 remains OPEN until all readiness gates pass. No merge, endpoint write, transfer, promotion, or production-ready claim is made here.


## Shared one-line ON/OFF connection — owner instruction 2026-12-02

Canonical anchor: [PALANG-GPR-ONOFF-SHARED-CONNECTION-20261202-001](../../0.0/anchors/PALANG-0.0-GPR-ONOFF-SHARED-CONNECTION-20261202-001.md).

Connection ID: `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`.

One logical connection links `POINT-0/GOLDEN ↔ MAIN ↔ TIME ↔ PR-PL ↔ GPR ↔ TASK ENGINE`. It is bidirectional, with one shared ON/OFF state: ON enables both directions; OFF disables both. Repeated events append to the same connection ID and never create duplicate lines, points, roots, or queues. Time is an event/anchor dimension only. UTC remains canonical and Asia/Tehran is derived from the same instant. ON/OFF does not bypass endpoint verification, per-transfer owner authorization, exact-SHA validation, independent read-back, or the no-host-write boundary. Existing PR #209 is not modified. The complete GPR model remains in this canonical repository; Copy2 is only a candidate/test lane.

This proposal does not claim production activation. Both directions, ON/OFF behavior, deduplication, extraction, restart recovery, and exact-head validation remain proof gates until independently tested.


## 9. One Publisher Effect — the only bridge

There is exactly one logical bridge, named **Publisher Effect**, identified by the existing Connection ID `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`. It carries both OUT and IN under one shared ON/OFF state. No endpoint-specific bridge, direct side-channel sync, or parallel architecture is permitted. The publisher is the only route by which an owner-accepted effect is carried between roles.

## 10. Error, OFF, repair, and ON

Any source mismatch, interpretation drift, incorrect search/retrieval, endpoint/ref/SHA mismatch, invalid or missing output, failed test, missing receipt, or failed independent read-back is an ERROR. ERROR forces the shared connection OFF in the operating model; both directions stop while evidence and history remain intact. Repair requires cause classification, a minimal correction in the permitted work lane, relevant positive and negative tests, exact-SHA read-back, and recovery verification. ON may be restored only on the same Connection ID after those checks pass. An explanation or a green-looking status without evidence cannot close an error.

## 11. Owner-selected host boundary

Copy3 is the thought/proposal room in this four-repository map. The first external host is admitted only when the owner selects it. Its provider, AI-account username, and owner-assigned host code are recorded as a host identity receipt before any execution scope is granted. No mass admission, shared identity, or default write permission is implied. Host output is a proposal; only the owner may approve PR → PL.

**Clarification status:** this text is proposed, not merged. It does not activate a live publisher, monitor, or cross-repository transfer.


## 12. Owner-designated Chaos Room — EVT-0324

Owner event: [EVT-0324](../BEHAVIOR-TRACE/EVT-0324-OWNER-CHAOS-ROOM-COPY3-GPR-2026-12-02.md) and its independent [TIME-BINDING-EVT-0324](../BEHAVIOR-TRACE/TIME-BINDING-EVT-0324-CHAOS-ROOM-2026-12-02.md).

Copy3 and Palang Thought Room are one and the same role: the existing `palang-footprint-lab` repository. The owner designates it as the Chaos Room for broad reasoning, adversarial design review, fault-model generation, PR hunting, controlled stress tests, and extraction of safer simplified models. This does not create another repository, root, queue, connection, or bridge.

All destructive/fault-injection/security tests are confined to disposable fixtures or explicitly owner-authorized isolated sandboxes. No production attack, real credential use, protected-branch write, or third-party test is authorized by this designation.

Any mismatch, wrong source/search, invalid output, endpoint/ref/SHA error, failed test, missing receipt, or failed read-back is ERROR and trips the existing shared connection OFF. OFF blocks both directions and preserves evidence. Repair does not auto-enable: only the owner may restore ON on the same Connection ID, with an explicit scope and after relevant tests, exact-SHA read-back, and recovery proof. ON never grants blanket access.

Copy3 outputs remain PR proposals. PR → PL, cross-repository promotion, host admission, and MAIN changes remain owner-controlled. This event is a role/test-protocol designation, not proof that tests, monitoring, or live Publisher Effect are operational.


## 13. POINT-0 Palang Chaos Theory foundation
- Common foundation: [POINT0-PALANG-CHAOS-FOUNDATION-001](../CHAOS-THEORY/POINT0-PALANG-CHAOS-FOUNDATION-001.md).
- This foundation connects MAIN, MASTER, Copy2/RAHM, and Copy3/Chaos Room to the same POINT-0/GOLDEN root and this existing GPR connection. It does not create another bridge, root, queue, or connection identifier.
- The Chaos Room task families are living and extensible after the first owner-selected host. All task outputs return through this GPR path with evidence and owner-controlled promotion.
- The shared OUT/IN ON/OFF semantics and owner/host authority model in the foundation are part of this GPR contract.

- Living Thought Room task register: [MAIN Issue #218](https://github.com/ahmadnezhadhosseini64-cloud/future-ai-palang-footprint/issues/218), attached to this existing GPR/NEXT-051 path.


## 14. Common-root authority and GPR reciprocity

POINT-0/GOLDEN is the only common source of truth. Authority and commands flow one-way from the owner/architect through the root to MAIN, MASTER, Copy2/RAHM, Copy3/Chaos Room, and any later owner-selected host. The return direction carries information, evidence, defects, test results, and proposals only; it cannot grant authority or permission.

GPR is the sole information/workflow bridge and remains two-way: OUT carries scoped instructions and work packages; IN returns validated results, evidence, defects, and recovery receipts. Both directions share the one Connection ID and one ON/OFF state. Two-way data flow does not mean two-way authority, automatic write access, or automatic promotion.

PL is the execution/return engine bound to the existing NEXT-051 queue. Each owner instruction is converted into one traceable task identity, mapped to an authorized environment and path scope, executed, tested, and returned as a PR/evidence package. Repeated instructions update/resume the same task when task identity and scope match; they do not create duplicate queues or parallel connections. PL cannot self-approve, self-merge, change scope, admit a host, or restore ON.

The foundational model is closed as a baseline, not frozen: future owner-directed upgrades are versioned, linked to this root, and independently read back. Issue #218 remains the living Thought Room task register under NEXT-051.

## 15. Daily PL task-engine operating cycle

OWNER INSTRUCTION → INTAKE → ROOT/TASK BIND → SCOPE CHECK → EXECUTE → TEST → EVIDENCE → PR RETURN → INTAKE/READ-BACK → OWNER DECISION

Every cycle records task ID, parent POINT-0/GOLDEN, NEXT-051 linkage, Issue #218 linkage where relevant, source/destination repository and refs, exact SHA, owner scope, Connection ID, shared ON/OFF state, UTC timestamp, Tehran display, test outcome, evidence digest, PR URL, and recovery/resume pointer. Missing scope, mismatched source, failed tests, missing evidence, or failed read-back leaves the task OPEN and requires the shared route OFF where the connection is implicated. A successful PR is not a merge; only owner direction can authorize promotion.

This section defines the required operating model. It does not claim that a scheduler, automatic daily runner, runtime ON/OFF switch, or live Publisher Effect has already been implemented or tested.


## 16. POINT-STAR — one-step backward / one-step forward PR↔PL movement

- Point: [PALANG-POINT-STAR-20261202-001](../../0.0/anchors/PALANG-0.0-POINT-STAR-20261202-001.md)
- Input and time: [EVT-0326](../BEHAVIOR-TRACE/EVT-0326-OWNER-POINT-STAR-REVERSIBLE-STEP-2026-12-02.md) / [TIME-BINDING-EVT-0326](../BEHAVIOR-TRACE/TIME-BINDING-EVT-0326-POINT-STAR-2026-12-02.md)
- Full model: [POINT-STAR reversible-step engine](../POINT-MOVEMENT/POINT-STAR-REVERSIBLE-STEP-ENGINE-001.md)

Every new interaction attaches to POINT-0/GOLDEN and the sole NEXT-051 queue. The backward move is a read-only trace to the last accepted predecessor and its exact SHA/time evidence; it never resets or rewrites history. The forward move is exactly one bounded child step and one PR proposal; no step skipping, duplicate queue or parallel bridge is permitted. `0.0` is the first child-step label of POINT-STAR, not a new root.

## 17. PR ↔ PL owner-selection lifecycle

- Every bounded forward step may produce one open PR proposal with a stable task ID, parent point, exact base/head SHA, UTC/Tehran time pair, tests, evidence digest and resume pointer.
- PR creation remains available as proposal preparation while the Publisher Effect is OFF; it is not a GPR transfer, PL acceptance, merge or canonical promotion.
- PR → PL acceptance is blocked while OFF. While ON, it still requires the owner's explicit selection of that exact PR/head SHA, fresh per-task owner authorization, validated tests and independent read-back. No automatic PR selection or conversion is allowed.
- PL → PR returns the bounded result as an evidence-backed PR proposal linked to the source PL task and original PR. It never self-merges. If the shared route is OFF, the return may be prepared/parked as a proposal but cannot be treated as a completed GPR transfer.
- The owner alone selects which PR becomes the next PL task and separately decides any canonical merge. All PRs remain candidates until that decision.

## 18. Shared switch semantics for point movement

The initial model default is `OFF`; the production endpoint's live state remains NOT VERIFIED until read back from an authenticated control plane.

- `OFF`: both GPR transfer directions and all PR→PL execution/acceptance effects are blocked. Read-only tracing, evidence preservation, local fixtures and proposal preparation may continue.
- `ON`: only the exact owner-authorized single operation may proceed. ON is not blanket permission and does not replace endpoint, ref, SHA, path, expiry, nonce, receipt or read-back checks.
- `ERROR_OFF`: any ambiguity or mismatch disables both directions together and preserves receipts/history. Only the owner may restore ON on the same Connection ID after repair, relevant positive/negative tests, exact-SHA read-back and recovery proof.

The pure Copy2 switch evaluator/tests merged in Copy2 PRs #24/#25 are not a persistent production control plane and do not by themselves prove that this contract is live.


## 19. Copy2 POINT-STAR policy evaluator — exact-head CI evidence

- Implementation and tests: [Copy2 POINT-STAR implementation](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint/blob/main/palang_gpr/point_movement.py) and [tests](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint/blob/main/tests/test_point_movement.py).
- Candidate PR: [Copy2 PR #26](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint/pull/26), merged as `0bbc3f210fbab0bc359744b317131bf6ec058f60`.
- Exact tested PR head: `7c667983abac129040d28ceeef1f74f116b828e6`.
- Hosted CI receipt: [PALANG-POINT-STAR-CI-COPY2-PR26-20261202-001](../POINT-MOVEMENT/POINT-STAR-COPY2-CI-RECEIPT-20261202-001.md).
- Workflow run `46831149895`, job `143288245994`: **34/34 tests PASS** (8 switch + 7 event envelope + 19 reversible movement); PR event identity check PASS. Exact-head job log independently read back.
- The pure model enforces one-step backward read-only tracing, one-step forward proposal preparation, owner-selected PR→PL only with ON and proof, PL→PR proposal return, and same-task/source/scope idempotency. OFF permits proposal preparation only; it blocks GPR transfer and PR→PL acceptance.
- This is a tested decision-policy model in Copy2, not a production Publisher Effect or persistent authenticated owner switch. No live transfer, automatic ON, or live PR→PL dispatch is claimed.


## 20. Network interruption and independent endpoint states

See [POINT-STAR outage/reconnect + external-agent boundary](../POINT-MOVEMENT/POINT-STAR-OUTAGE-AGENT-BOUNDARY-001.md).

The following are distinct:
- client/host internet;
- each of MAIN, MASTER, Copy2 and Copy3 repository/API links;
- the one shared Publisher Effect switch.

A client internet outage may coexist with four connected repository endpoints. That state permits read-only repository metadata inspection only; it does not permit GPR OUT/IN, PL execution, intake, sync, promotion or ON restoration. The shared route is logically ERROR_OFF in both directions. If one or more repository links are also lost, record the degraded endpoint(s) separately. Unknown state fails closed.

## 21. Reconnect and recovery

Reconnect requires the same POINT-0/GOLDEN, CURRENT-145, sole NEXT-051, shared Connection ID, exact four-repository refs/SHAs, checkpoint identity, append-only receipt chain, monotonic event sequence and recovery pointer. Any unexpected remote head, missing receipt, root/queue/connection mismatch or sequence regression is ERROR_OFF. A remote advance is acceptable only with a fresh owner authorization and an exact matching receipt; reconciliation still remains OFF. A clean reconnect also remains OFF. Only the owner may restore ON after positive/negative tests, exact-SHA independent read-back and recovery proof.

The Copy2 policy fixture proof is [receipt PALANG-POINT-STAR-OUTAGE-AGENT-COPY2-PR28-20261202-001](../POINT-MOVEMENT/POINT-STAR-OUTAGE-AGENT-CI-RECEIPT-20261202-001.md): 61/61 tests PASS on exact PR #28 head. This is not a real network cut or production transfer.

## 22. External-agent PR-only rule and PL sovereignty

An external agent requires an attributable identity receipt (provider, account username, owner-assigned agent code, session/run ID, verification source/time, owner-admitted proposal lane, Copy3 target role, bounded path scope/expiry, PR URL and exact head SHA). A declaration is not authentication.

A verified and owner-admitted external agent may submit proposal PRs to Copy3/Chaos Room only. It is not a project member with PL privileges. It cannot create or execute PL, choose its own PR, access internal execution lanes, widen scope, approve/merge/promote, or restore ON.

PL remains under only the owner's authority and Palang Yaar's bounded technical execution under a direct bound owner instruction. The owner chooses the exact PR/head SHA to become PL and alone authorizes promotion and ON restoration. Palang Yaar cannot self-authorize. External identity or PR/CI success never implies PL membership.


## 24. POINT-STAR hardening — latched ERROR_OFF and cross-platform proposal paths

Copy2 implementation PR [#30](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint/pull/30) is merged as `beb11599ade5e38a157cf37d9bd95cf4648e9ab5`. Its exact tested PR head `f1eb6840b06dd3c4175b267d76ce28ff71c7eedc` passed **63/63 tests** in GitHub Actions run `46842337112`, job `143325861497`; the event identity guard also passed. See the [exact-head hardening receipt](../POINT-MOVEMENT/POINT-STAR-ERROR-LATCH-PATH-HARDENING-CI-RECEIPT-20261202-001.md).

- `ERROR_OFF` is a latched failure state. Restored connectivity alone cannot downgrade it to ordinary `OFF`; repair, positive/negative tests, exact-SHA read-back, recovery proof and a separate owner decision are still required.
- External-agent proposal scopes reject POSIX traversal, Windows drive/UNC/backslash paths, empty/dot path components and percent-encoded traversal tokens.
- This is proof of the pure policy evaluator and in-memory fixtures, not a persistent production switch, physical network cut, filesystem sandbox or live cross-repository Publisher Effect.

## 25. EVT-0329 — Delegated technical execution, retained owner decision

- Source event: [EVT-0329](../../architecture/BEHAVIOR-TRACE/EVT-0329-OWNER-DELEGATED-EXECUTION-AUTHORITY-2026-12-03.md).
- Time binding: [TIME-BINDING-EVT-0329](../../architecture/BEHAVIOR-TRACE/TIME-BINDING-EVT-0329-DELEGATED-EXECUTION-2026-12-03.md).
- Authority source remains the owner, احمد نژادحسینی. Palang Yaar may choose the technical sequence and execute bounded analysis, design, implementation, tests, evidence collection, read-back, and recovery within the delegated repository scope.
- OUT is the root-directed task/package route. IN is the result/evidence/defect/recovery return route. Both remain on this single GPR contract and the existing Connection ID.
- OUT and IN share exactly one ON/OFF state. OFF blocks both transfer directions and PL dispatch while preserving state and receipts. Read-only inspection and local proposal preparation may continue; they do not count as a transfer.
- ON only enables the shared route. It does not authenticate endpoints, widen path scope, approve a PR, bypass protection, or authorize promotion. Exact endpoint/ref/SHA/scope checks and any required owner gate still apply.
- IN returns information, never owner authority. A returned PR, passing CI, successful read-back, or technical recommendation is not itself owner approval.
- The owner's delegation removes the need for repeated confirmation of ordinary technical steps within the stated scope; it does not authorize Palang Yaar to impersonate the owner or create an approving review on the owner's behalf.
- Decision-ready PR returns use the same owner decision record: recommendation; target PR and exact head SHA; base SHA; scope/files; tests and CI; independent read-back; risks and rollback/recovery; owner decision `APPROVE / HOLD / REJECT`. The decision remains pending until authentically supplied by the owner where required.
- The model default remains OFF. This addendum does not claim production Publisher Effect, persistent ON/OFF enforcement, or live cross-repository transfer.
