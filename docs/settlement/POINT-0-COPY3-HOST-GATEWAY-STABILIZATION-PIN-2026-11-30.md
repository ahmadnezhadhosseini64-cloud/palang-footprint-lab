# POINT-0/GOLDEN — Stabilization Pin: Copy3 Host Gateway

**Status snapshot:** 2026-11-30  
**Continuity:** POINT-0/GOLDEN → CURRENT-145 → NEXT-051 → this stabilization pin  
**Purpose:** Freeze the current verified state as a recovery/settlement point. This is not completion, a new root, or a new queue. Further work may continue from this state or branch into other tasks while preserving this reference.

## Verified / achievable to date
- PR #3 remains isolated in Copy3 LAB, Draft/Open/Unmerged.
- Exact-SHA CI on PR head `2e330dd6d15b1385bbc4d187117359d0cb480d8a`: workflow run `46364247397`, job `exact-sha-tests`, success.
- Receipt/artifact `15350729970` was downloaded and independently read back. Artifact digest: `sha256:0bd38fc9f1fd7d11a71583b79c0dd4d9821aab21aa213a85266c959bab7e945d`.
- Receipt reports Python 3.12, exit 0. Log reports 15 tests, 0 failures.
- Existing prototype covers fail-closed two-message entry, bounded path allowlist, identity declaration is not authentication, wrong-root/repository/path rejection, mission close/revocation ordering, recovery and event tamper checks.
- Fork-only external-host workflow exists and is read back: external hosts use their own fork and PR; CI permissions are read-only; checkout exact head SHA; credentials are not persisted; no secrets or write token granted.
- Evidence/comment readback has been recorded in PR #3 and master PR #194.

## OPEN — progressing / not yet complete
- Intake SHA `610ca6e34606a94ff728986a581b102b5e629438` has **zero workflow runs and zero status contexts**; no CI claim for this SHA.
- Exact intake branch `ci/host-gateway-base-20261130` is currently `protected=false`.
- The fork-only workflow has not yet been exercised by a genuine independent external host/account.
- A→C and C→A transfer/reconciliation contract is connected conceptually: parent receipt, exact SHA/digest, ACK, duplicate/correction/supersession handling, stale-parent and mismatch rejection, recovery readback. Actual two-way transfer runtime is not proven.
- Four independent forbidden-path probes and their correct rejection reasons remain unverified; likewise allowed-path acceptance from a real external fork.

## Requires actual owner action
1. Create/read back an independent Ruleset targeting **exactly** `ci/host-gateway-base-20261130`: PR required, deletion and force-push blocked, no host bypass; enforce owner approval as intended.
2. Owner supplies/approves the independent-host test actor and completes the external fork flow. Do not impersonate a second host or grant Copy3/Copy2/RAHM write access.
3. Review any passing evidence before owner-controlled merge decision. Merge is never automatic.

## Settlement / merge gates
- Gate A: intake protection configured and live read-back.
- Gate B: real independent-fork runtime; allowed-path pass + four separate forbidden-path rejection proofs; logs, SHA, receipt, artifact and independent readback.
- Gate C: bidirectional A↔C reconciliation and cold recovery demonstrated with real receipts and exact digests.
- Final: owner review only. **No merge, promotion, or canonical changes are authorized by this pin.**

## Directional continuation
A→C: parent receipt + event ID + source SHA/digest → validate → ACK → readback.  
C→A: result receipt + destination SHA/digest + evidence → reconcile → ACK → recovery readback.  
Duplicates must be idempotent; corrections supersede by explicit linkage; stale parent or digest mismatch must fail closed.

## Classification
- **Achievable / evidenced:** prototype and same-repo exact-SHA CI/artifact proof.
- **Open / progressing:** intake-SHA CI, external fork execution, negative-path runtime, bidirectional runtime/recovery.
- **Owner/real-world required:** branch ruleset and independent host/account approval/participation.

This pin records a truthful stopping/settlement point and remains attached to POINT-0/GOLDEN → CURRENT-145 → NEXT-051.
