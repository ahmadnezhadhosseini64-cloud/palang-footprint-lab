# 0.0 — GPR bidirectional transfer protocol and shared ON/OFF gate

**Parent lineage:** `POINT-0/GOLDEN → CURRENT-145 → sole NEXT-051 → existing GPR`  
**This artifact:** a child execution specification under the existing 0.0 / POINT-STAR movement; it is not a new root, queue, bridge, owner, or Connection ID.  
**Owner and final authority:** احمد نژادحسینی  
**Technical operator:** Palang Yaar — analysis, design, bounded implementation, testing, follow-up, evidence and recovery within the owner's delegation.  
**Shared Connection ID:** `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`  
**Model state:** `OFF` until the live two-direction acceptance gates are independently passed. Production state: `NOT VERIFIED`.

## 1. Canonical direction convention

Direction names are defined from the **PL / isolated execution-lane endpoint**. This convention matches the existing Copy2 PR #20 adapter's current endpoint allowlist:

| Direction | Source → destination | Meaning | Required return |
|---|---|---|---|
| `OUT` | PL / isolated lane → MAIN | Publish a bounded result, candidate, evidence, test report and recovery receipt from the execution lane toward the mother repository. | MAIN-side PR/receipt identity and exact destination read-back. |
| `IN` | MAIN → PL / isolated lane | Receive a bounded task, source references, immutable input SHA and permitted scope from the mother repository into the execution lane. | PL-side receipt, exact source/destination SHA read-back and task acknowledgement. |

**Important reconciliation:** an earlier root summary described OUT/IN from the MAIN viewpoint, which reverses these labels. For consistency with the existing executable adapter, this 0.0 artifact establishes the PL-endpoint convention above. Update older descriptions to this convention before enabling any live transfer. No payload may be reinterpreted or transferred merely because its direction label was renamed.

## 2. One connection, two directions, one shared switch

There is exactly one GPR connection and one shared state machine. OUT and IN have separate directional preflight/acceptance gates, but they do not have separate switches or independent authority.

- `OFF`: block both OUT and IN, task dispatch and PR→PL acceptance. Permit read-only inspection, local tests and preparation of proposals. Preserve all receipts.
- `ON`: permit only a single scoped operation whose source repository/ref/SHA, destination repository/base/SHA, allowlisted paths, task ID, expiry/nonce, and owner-authorized approval all match the immutable transfer plan.
- `ERROR_OFF`: latch both directions OFF on any stale SHA/ref, unauthorized endpoint, scope/path violation, missing/invalid/expired/replayed approval, failed test, missing acknowledgement, content mismatch, failed read-back, or ambiguous transfer outcome. Do not auto-retry or auto-enable.
- Recovery from `ERROR_OFF`: preserve the failure receipt; diagnose without rewriting history; repair the exact cause; rerun positive and negative tests; independently read back source, destination and receipts; then require fresh authorization for a new operation.

A direction-specific failure therefore disables the entire shared connection. No independent OUT=ON / IN=OFF or OUT=OFF / IN=ON production modes exist.

## 3. Mandatory gates for both directions

Every transfer plan is immutable and bound to:
1. One task ID and this single Connection ID.
2. Exact source repository, immutable source commit SHA and source ref.
3. Exact destination repository, destination base ref and base commit SHA.
4. Explicit allowlisted file paths and byte/size limits.
5. Direction, operation, nonce, issued-at and expiry.
6. Owner-authorized approval bound cryptographically to the complete plan (never a free-text approval or a chat identity claim).
7. Append-only STARTED, per-item READBACK, ACKNOWLEDGED / ABORTED / VERIFIED receipts.

Before any write, perform complete path/content preflight. Reject secrets, credential files, private keys, path traversal, duplicate paths and out-of-scope content without echoing sensitive values. Pin exact SHAs; never rely on a moving branch name alone.

After transfer, verify the destination commit, PR head/base, each destination Git blob and content read-back against the source. Require an acknowledgement tied to the same task ID, direction and SHA. A timeout or ambiguous result is not success; reconcile by read-only lookup before any retry.

## 4. Direction-specific acceptance tests

### OUT — PL → MAIN
- [ ] Source task and source commit SHA are authorized and immutable.
- [ ] Destination is the allowlisted MAIN repository and a fresh candidate branch; never a protected base-branch write.
- [ ] Full path/content preflight passes before branch creation.
- [ ] Candidate PR is created only after exact destination base-SHA check.
- [ ] Destination blobs and contents match the exact source SHA/content.
- [ ] PR head/base and returned receipt are independently read back.
- [ ] No merge, approval, promotion or protected-branch write is performed by the adapter.
- [ ] Repeating the same task/nonce cannot create a duplicate or replay a transfer.

### IN — MAIN → PL
- [ ] Parent task, input SHA and source MAIN commit are authorized and immutable.
- [ ] Destination is the allowlisted isolated PL/Copy2 integration lane, never MAIN/MASTER/Copy1 or another protected base.
- [ ] Full path/content preflight and destination base-SHA check pass before branch creation.
- [ ] Destination blobs and contents match the exact MAIN source SHA/content.
- [ ] PL receipt and acknowledgement are independently read back and linked to the task.
- [ ] Returned data cannot grant authority, approve its own result, merge, or promote.
- [ ] Repeating the same task/nonce cannot create a duplicate or replay a transfer.

One-direction PASS is not a bidirectional PASS. The shared connection is eligible for production ON only after **both** direction suites, shared-switch negative tests, failure-latch tests, ACK/reconciliation tests, independent read-back and recovery/cold-start tests all PASS on exact pinned commits.

## 5. Existing implementation alignment and known gaps

- Copy2 PR #20 is the existing executable GPR adapter / gate prototype. Its current direction allowlist is PL/Copy2 → MAIN for OUT and MAIN → PL/Copy2 for IN, matching this convention.
- PR #20 exact-head prototype CI has 47/47 tests PASS and a clean Git-archive rerun 47/47 PASS on HEAD `7f096defdee4c107c1945a4f1207461a3c4b9f5f` (run `47036154683`). The tests use a Fake GitHub API and unit-only HMAC key material.
- No live token or production HMAC key is provisioned in the prototype. Therefore no real OUT/IN transfer or production authentication is proven.
- The prototype's durable JSONL ledger is single-writer and tamper-evident, not signed/authenticated or remotely replicated. A hash chain alone does not prevent a privileged actor from rewriting the full ledger.
- The current adapter allowlists MAIN and Copy2 only. MASTER and Copy3 are reference/observation roles, not silently added as transfer endpoints. Any additional endpoint requires an explicit owner-approved allowlist change, tests and a versioned root update.
- PR #13's last recorded exact-head CI reported 165/165 tests plus clean-workspace 165/165, but live CL was blocked by the missing read-only MAIN token. No live CL or ACK round-trip is claimed.
- This document is a proposal mirrored across four candidate branches. It does not mean the PRs are merged, the four default branches are synchronized, or the runtime switch is active.

## 6. 0.0 execution sequence under NEXT-051

These are ordered child steps of the existing NEXT-051 queue, not a new queue:

1. **0.0.1 — Direction contract reconciliation:** update every root/contract/adapter description to the PL-endpoint OUT/IN convention; audit tests for contradictory labels.
2. **0.0.2 — Shared switch proof:** test OFF blocks both directions; ON accepts only an authorized exact plan; every injected failure latches ERROR_OFF for both; no automatic recovery.
3. **0.0.3 — OUT isolated acceptance:** run exact-SHA, path-scope, idempotency, destination read-back, ACK and forbidden-write tests.
4. **0.0.4 — IN isolated acceptance:** run exact-SHA, path-scope, idempotency, destination read-back, ACK and forbidden-promotion tests.
5. **0.0.5 — Live credential boundary:** owner provisions least-privilege tokens and HMAC key only through repository secret management; never paste secrets into chat or source. Validate permission scope without exposing secret values.
6. **0.0.6 — Live two-way rehearsal:** execute one bounded OUT and one bounded IN on isolated branches, capture exact receipts and independently read back both sides. Any failure sets ERROR_OFF.
7. **0.0.7 — Recovery/cold-start:** recover from receipts in a clean independent process/workspace; prove replay protection, idempotency, recovery pointer and no duplicate side effects.
8. **0.0.8 — Owner decision packet:** return exact PR/head/base SHAs, changed paths, test/CI receipts, both direction results, shared-switch result, risks, reversibility and recovery evidence in the owner's APPROVE / HOLD / REJECT format.

Until 0.0.1–0.0.7 are independently proven, the live switch remains OFF. Completion of tests does not merge or promote a PR; repository protection and the owner's explicit final decision remain in force.

## 7. Owner decision record

- Technical preparation and ordinary bounded work: delegated to Palang Yaar within authorized branches and scopes.
- Ownership, final approval, merge/promotion and any expansion of endpoint/credential scope: remain with احمد نژادحسینی.
- Decision: `PENDING` until the owner records `APPROVE`, `HOLD` or `REJECT` against the exact candidate SHA.
- No second owner, root, queue, bridge, Connection ID or host is created.
