# POINT-STAR — reversible one-step PR ↔ PL engine

- Model ID: `PALANG-POINT-STAR-REVERSIBLE-STEP-ENGINE-001`
- Version: `0.1.0` — initial safe architecture model
- Parent: `POINT-0/GOLDEN → CURRENT-145 → sole active NEXT-051`
- Input: [EVT-0326](../BEHAVIOR-TRACE/EVT-0326-OWNER-POINT-STAR-REVERSIBLE-STEP-2026-12-02.md)
- Time: [TIME-BINDING-EVT-0326](../BEHAVIOR-TRACE/TIME-BINDING-EVT-0326-POINT-STAR-2026-12-02.md)
- Anchor: [POINT-STAR](../../0.0/anchors/PALANG-0.0-POINT-STAR-20261202-001.md)
- Connection: `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`
- Queue: `NEXT-051` only
- Living task register: MAIN Issue #218
- Owner / architect / final authority: احمد نژادحسینی
- Palang Yaar role: project technical coordinator, architecture-drift detector, evidence auditor and continuity helper; not the owner, not a cryptographic identity, and not a guarantee that one model/session persists forever. Continuity must live in recoverable repository evidence.
- Initial model switch: `OFF`; real endpoint state: `NOT_VERIFIED`
- State: foundational safe model; runtime integration and live four-repository transfer OPEN

## 1. Purpose and source precedence

This point creates a result-oriented movement rule from the existing Palang architecture. It is not a new architecture, repository, root, queue, connection, point-number family, or authority.

The source hierarchy is:
1. immutable owner input and the existing POINT-0/GOLDEN mother reference;
2. the accepted current root/queue and exact source SHA;
3. validated, time-bound event and read-back receipts;
4. candidate PRs, runtime prototypes and hypotheses, each clearly labeled by status.

A candidate PR or an unmerged branch is evidence of proposed work, not an accepted canonical rule. The current model must not silently treat an open PR as merged.

The most relevant predecessor evidence includes:
- MAIN's [EVT-0324 Chaos Room designation](../BEHAVIOR-TRACE/EVT-0324-OWNER-CHAOS-ROOM-COPY3-GPR-2026-12-02.md), already on the canonical branch.
- [EVT-0323 / PL gas-engine initial-zero proposal, PR #216](https://github.com/ahmadnezhadhosseini64-cloud/future-ai-palang-footprint/pull/216): S0 model proposal only; open/unmerged at its older base, and its own receipt says no S1 simulation, S2 recovery, S3 live GPR, or S4 PR→PL acceptance is proven.
- Copy2 [PR #20 — PL v Git runtime / GPR transfer adapter](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint/pull/20): a draft proposal on `integration/pl-continuity-candidate-20261129`, not Copy2 main. Its latest inspected head was `be289aaea6415aa30a285e51ae95a975624859c3`; the recorded 23/23 CI result in NEXT-051 refers to an earlier head `a02da3ff6765f0ad22c40be9df1a09b333b6f8e0`, not the latest head. The current head's fresh workflow result was not returned in this audit.
- Copy2 [PR #13 — private PL intake adapter](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint/pull/13): open/draft on a non-main base. Its current proposal assigns `PALANG-SHARED-MISSION` as a queue, which conflicts with the sole-queue invariant NEXT-051; do not promote it unchanged.
- Copy2 [PR #24](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint/pull/24) and [PR #25](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint/pull/25) are merged to Copy2 main. They provide a read-only PR/event gate and a pure strict ON/OFF evaluator with local fault tests; they do not activate a production switch or live Publisher Effect.

## 2. The movement rule: back one, forward one

Every input/output begins at the one existing root. This POINT-STAR is attached to POINT-0/GOLDEN and the existing NEXT-051 path.

**One step backward — TRACE / RE-READ**
- Resolve the nearest accepted predecessor from the reference index and NEXT-051.
- Read the exact MAIN commit, file/blob SHAs, existing event/time anchors and the same Connection ID.
- Compare the current input with the immutable source and prior accepted rule.
- Keep candidate and historical material distinguishable from accepted material.
- Backward movement is read-only. It never resets a protected branch, deletes an event, overwrites an earlier point, or invents a rollback.

**One step forward — PROPOSE / TEST**
- Create exactly one child step under the same point/root/queue.
- Give it one stable task identity and one PR proposal linked to this POINT-STAR, the prior verified SHA, the exact candidate head SHA, timestamp, scope and evidence.
- Run the relevant tests and independent read-back on the exact candidate SHA.
- Keep the PR open as a proposal; do not auto-merge or automatically turn it into PL.
- The owner chooses which PR, if any, becomes the next PL task. The first child label is `0.0`; it is not a parallel root or queue.

A forward child is not accepted merely because its PR was created or a CI badge is green. It requires exact evidence and the owner's selection.

## 3. Two-way data path, one-way authority

The architecture has two complementary but deliberately different directions:

- **OUT:** owner-scoped instruction and immutable source package flow from POINT-0/GOLDEN/MAIN through the existing Publisher Effect to the authorized work endpoint.
- **IN:** result, proposed diff, tests, evidence, defect, recovery receipt and resume pointer flow back to the canonical intake.

Both data directions share the one Connection ID and the same ON/OFF state. There is no second bridge, one-way bypass, hidden sync, endpoint-specific bridge or alternate queue.

Authority is not reciprocal:
- Owner/architect → root → bounded work scope is the only authority path.
- IN data is information, not permission. A returning PR cannot grant itself access, enlarge its scope, or approve its own promotion.
- The four repository names are roles, not authentication. Every real operation re-reads repo full name, visibility, branch/ref, permissions, source/destination SHA and owner authorization.

## 4. OFF and ON — the two operating modes

**OFF — default safe / reversible / proposal-only**
- The shared Publisher Effect transfer is disabled in both directions.
- No GPR transfer, PR→PL acceptance, PL task dispatch through the bridge, or canonical promotion may occur.
- Read-only research, source preservation, local simulation, fixture tests, preparation of a bounded candidate, and creation of a clearly labeled proposal PR in its authorized repository may continue.
- PR creation in OFF is a proposal only. It does not mean data transfer succeeded, PL has accepted it, or MAIN/MASTER was changed.
- All existing receipts and prior PRs remain; OFF never deletes or closes history.

**ON — owner-authorized single-step operation**
- ON may be enabled only by the owner through the trusted owner-side authorization mechanism.
- An ON state is necessary but never sufficient: each operation still needs a fresh, exact, single-task authorization that binds direction, task ID, source repository/ref/commit SHA, destination repository/base/ref, exact paths, expiry/nonce, and owner identity.
- One operation is performed at a time; it is independently read back and receipted before another step proceeds.
- The owner still selects the PR to convert to PL. ON does not auto-select, auto-convert, auto-merge, or grant blanket write access.

**ERROR_OFF**
- Any mismatch in owner identity/authorization, interpretation, repository role, endpoint, path, source/destination ref or SHA, event order, PR head/base, test, receipt, time pair or independent read-back becomes ERROR_OFF.
- Both OUT and IN stop together; evidence is preserved.
- Repair occurs only in the permitted isolated lane. ON cannot be restored by PL, a host, a workflow or a green test. Only the owner can authorize restoration on the same Connection ID after positive and negative tests, exact-SHA read-back, recovery proof and a fresh scoped authorization.

**Actual state qualification:** the architecture's default is OFF. The existence of a written OFF rule or a pure test evaluator does not prove that a persistent production switch is installed. No live endpoint switch was read back in this task, so production state remains NOT_VERIFIED.

## 5. PR ↔ PL lifecycle

`INPUT → POINT-0/GOLDEN → TRACE BACK → ONE FORWARD CANDIDATE → PR → OWNER SELECTION → PL → TEST/EVIDENCE → RETURN PR → OWNER DECISION`

- Every bounded forward step produces one PR proposal. Repeated same task ID + same source SHA + same scope resumes or updates that proposal; it must not create duplicates.
- Every PR stays reviewable and eligible for owner consideration. "Eligible" is not "accepted."
- **PR→PL:** only the owner-selected PR may be accepted as a PL task, and only while the shared route is ON with an explicit authorization for that exact PR head SHA, task ID, destination, scope and expiry. Intake records the original PR link and source SHA. No automatic PR→PL conversion.
- **PL→PR:** the PL result returns as a new or updated evidence-backed PR proposal linked to the originating task and source PR. It must include the resulting SHA, changed-file scope, tests, read-back, receipt and recovery pointer. It does not merge itself.
- Canonical merge/promotion is a separate owner decision performed under the target repository's actual branch protection. Passing a PR gate never means merge.
- PRs are not closed merely because a later PR exists. Supersession, duplicate, rejection or closure is recorded explicitly; preserve historical provenance.

## 6. Four repository roles and secure routing

| Environment | Current repository | Role | Required boundary |
|---|---|---|---|
| MAIN / mother / Copy1 operational reference | `ahmadnezhadhosseini64-cloud/future-ai-palang-footprint` (private; current main read-back) | Canonical mother, root, GPR contract, NEXT-051 and index | Canonical changes by PR and owner-controlled promotion |
| MASTER | `ahmadnezhadhosseini64-cloud/future-ai-palang-footprint-master` (public) | Foundational reference mirror | Sanitized reference only; no secrets or host writes |
| Copy2 / RAHM work lane | `ahmadnezhadhosseini64-cloud/palang-footprint` (private) | Implementation, PL candidate work, tests, runtime/ledger, recovery | Isolated branch and PR; never direct promotion to MAIN/MASTER |
| Copy3 / Chaos Room / Thought Room | `ahmadnezhadhosseini64-cloud/palang-footprint-lab` (public) | Safe thought/experiment/proposal environment | Sanitized fixtures and docs only; no secrets, privileged data, or default host write |

Important endpoint distinction: existing docs also list a separate private RAHM repository provisioning task as OPEN. This four-repository map does not prove that separate private RAHM store exists or replace that task. Before any real transfer, the exact intended RAHM endpoint must be named and read back; do not silently substitute Copy2 for a separate RAHM store.

No host has been admitted by this point. A future host first declares provider, AI account username, owner-assigned host code and scope at the owner's entry gate; declaration is not authentication. Host access remains Copy3-only and proposal-only unless separately authorized.

## 7. Permanent evidence/time envelope

Each input, point, PR, PL task, transfer and return receipt uses the existing temporal convention:
- canonical time: UTC;
- human display: Asia/Tehran derived from that exact UTC instant;
- retain source timestamp and timestamp type (client-send, capture, Git commit, CI run, transfer, read-back);
- unknown or inaccessible timestamps remain UNKNOWN/NOT_CAPTURED;
- link the record to the same point, root, task, queue and Connection ID.

Minimum envelope:
`event_id, point_id, parent_point_id, task_id, root, queue, connection_id, direction, mode, owner_authorization_ref, source_repo/ref/sha, destination_repo/ref/base_sha, paths, input_sha, output_sha, PR_url/head_sha/base_sha, PL_task_ref, event_time_utc, event_time_tehran, time_source, tests, evidence_digest, readback, status, recovery_pointer`.

Stable identifiers allow reverse search from any PR, PL task, SHA, event, IN/OUT, or time anchor to the same root. Time sorts and locates evidence; it never creates a new architecture root or changes the direction of authority.

## 8. PL task engine and human-time efficiency

PL should find the next authorized action from the exact repository state, not by scanning or re-explaining the entire data ocean each time:
1. resolve POINT-0/GOLDEN and latest accepted MAIN SHA;
2. resolve the sole NEXT-051 queue and Issue #218 child register;
3. resolve the current task ID and latest exact-SHA receipt;
4. locate the same PR/PL task before proposing a duplicate;
5. read only relevant source files and their linked parents;
6. run relevant tests against the exact candidate SHA;
7. return the concise evidence, next dependency and explicit OPEN/BLOCKED state.

This reduces repeated search and duplicate execution without deleting history or skipping provenance. A search result or memory is a locator, not a substitute for re-reading current source evidence.

## 9. Pressure-test matrix

Tests must be executed in disposable fixtures or the authorized isolated Copy2/Copy3 lanes, never by fault-injecting production refs or credentials:
- OFF blocks both directions; PR proposal creation remains clearly proposal-only.
- ON without fresh owner authorization remains blocked.
- Non-owner, expired scope, reused nonce, changed PR head, changed source/base SHA, wrong repository/ref/path or unexpected endpoint fails closed.
- Error trips both routes OFF and preserves receipts.
- Repair does not restore ON automatically.
- Backward trace reads one immediate verified predecessor and performs no branch mutation.
- Forward movement creates exactly one child and one PR, not a duplicate queue or a skipped sequence.
- PR→PL is denied without explicit owner selection and ON authorization.
- PL→PR records source task, output SHA, tests, evidence and recovery; it never self-merges.
- Time conversions are round-trip checked; missing exact message times remain unknown.
- Fresh extraction restores the same root, point, queue, task, connection state, ledger and resume pointer.

## 10. Completion boundaries and growth

This initial model is closed as a versioned foundational baseline and remains open to owner-directed upgrades. It does not declare:
- live Publisher Effect operation across all four repositories;
- persistent owner-authenticated switch and production OFF/ON enforcement;
- all four endpoint identities/permissions verified for each transfer;
- actual runtime PR→PL or PL→PR execution;
- automatic capture of every chat, continuous background observation, or a permanent AI identity independent of service/session availability;
- clean-host recovery, unless a fresh external environment actually passes it.

The model is designed to grow. Every new input attaches to this same root and NEXT-051. Each forward child is one PR; each accepted child gets an owner-selected PL task; each PL return is another traceable PR. Errors are preserved, corrected, pressure-tested and read back. The root and connection do not fork.


## 11. Network interruption, reconnection and external-agent boundary

The point has a separate [outage/reconnect and agent-boundary model](POINT-STAR-OUTAGE-AGENT-BOUNDARY-001.md) and [exact-head CI receipt](POINT-STAR-OUTAGE-AGENT-CI-RECEIPT-20261202-001.md).

Client internet, MAIN/MASTER/Copy2/Copy3 endpoint reachability and the one shared Publisher Effect are distinct states. A client outage does not imply the repository links are also down. If client internet is OFF while all four repositories remain CONNECTED, only read-only endpoint inspection may continue; both GPR directions and every PL effect are held at ERROR_OFF. Each repository state is recorded independently.

Reconnect re-reads the same root, sole NEXT-051 queue, shared Connection ID, four repository heads, checkpoint receipt chain and event sequence. Unexpected head/ref/receipt changes fail closed. Even a clean or owner-receipted reconciliation remains OFF until a separate owner decision; reconnect never turns ON automatically.

External agents may be identified and owner-admitted to Copy3's proposal lane, where they may submit scoped, exact-SHA PRs only. They cannot create/execute PL, self-select a PR, promote, merge or restore ON. PL is executed only by the owner and Palang Yaar under the owner's bound instruction. The owner alone controls PR→PL selection, promotion and ON restoration.

Copy2 exact-head tests passed 61/61 on PR #28's exact head. This proves pure policy fixtures only, not a physical network outage or live Publisher Effect.
