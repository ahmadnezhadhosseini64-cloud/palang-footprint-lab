# Copy3 — shared GPR / Publisher Effect

- Parent: POINT-0/GOLDEN → CURRENT-145 → sole active NEXT-051.
- Connection ID: `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`.
- Canonical GPR: MAIN repository `future-ai-palang-footprint`; this repository is a role-bound copy on the same root.
- Status: proposal mirror only; no live cross-repository transfer is claimed.

## Repository role

Copy3 is the thought room and bounded experiment/proposal lane. It may analyze, stress-test, and submit PR proposals; it has no authority to write or promote to MAIN, MASTER, or Copy2.

## One bridge, two directions, one switch

`POINT-0/GOLDEN ↔ MAIN ↔ TIME ↔ PR-PL ↔ GPR ↔ TASK ENGINE`

The only bridge is **Publisher Effect**. OUT and IN share the same Connection ID and one ON/OFF state. No endpoint-specific bridge, direct side-channel sync, second root, or parallel task queue is allowed. Time adds event anchors only; it does not create a new root or connection.

## Error and recovery

Any mismatch with the immutable source, incorrect interpretation/search, wrong endpoint/ref/SHA, missing or invalid output, failed test, missing receipt, or failed independent read-back is ERROR and sets the shared route OFF. OFF stops both directions and preserves evidence. Restore ON on the same connection only after correction, relevant positive/negative tests, exact-SHA read-back, and recovery verification.

## Owner boundary

A PR is a proposal, not acceptance. PR → PL and canonical promotion require explicit owner approval. No AI host, automation, or repository role may self-promote or bypass the owner gate. Any external host is admitted only when selected by the owner and identified by provider, AI-account username, and owner-assigned host code.

## Truth boundary

This document records the same shared architecture role. It does not activate a live Publisher Effect, transfer data between repositories, or prove production recovery.

## Owner-designated Chaos Room — EVT-0324

Copy3 and the Palang Thought Room are the same role and repository: this `palang-footprint-lab` environment. The owner designates this location as the **Chaos Room** attached to the existing POINT-0/GOLDEN root and the existing shared GPR Connection ID. This is not a new root, queue, connection, repository, or bridge.

### Mission
Think broadly and challenge the architecture: adversarial reasoning, threat modelling, failure discovery, stress-test design, PR hunting, learning, extraction, and safer simplification. The room may intentionally take proposed models to the edge in thought and controlled simulation. Its output is evidence-backed candidate PRs, never self-approved PL.

### Safe test boundary
Run destructive/fault-injection scenarios only against disposable fixtures, mocks, or explicitly owner-authorized isolated sandboxes. Never attack production, third-party systems, protected branches, or use real credentials. Do not weaken repository protections to make a test pass.

### Initial pressure-test matrix
- Input/source drift, wrong interpretation, incorrect search, missing or malformed output.
- Wrong endpoint/repository/branch/path, stale or mismatched SHA, changed PR base/head.
- Duplicate/reordered/truncated events; idempotency on the same Connection ID.
- Unauthorized host, identity spoofing, role confusion, permission escalation, attempted direct MAIN/MASTER write.
- Interrupted OUT/IN, partial state, restart, stale recovery pointer, tampered receipt.
- UTC/Tehran mismatch, timestamp-source confusion, chronology gaps.
- OFF enforcement for both directions, evidence preservation, and controlled recovery.

Every run must capture test ID, owner scope, target SHA, fixture, hypothesis, expected/observed result, evidence digest, PASS/FAIL, OFF trigger, repair, exact-SHA read-back, recovery result, and owner decision.

### Fail-closed operation
Any mismatch, wrong result, failed test, missing evidence, or failed read-back is ERROR and requires the shared route to be OFF. OFF stops both directions and preserves evidence. Repair does not automatically restore ON. Only the owner can authorize ON for a named scope after validation and recovery proof.

### Promotion boundary
Copy3 may analyze and prepare PRs. Every PR remains a proposal. PR → PL and any promotion to Copy2, MASTER, or MAIN require the owner's explicit decision. No AI or automation can self-grant access or promote its own work.

### Truth boundary
This is a proposed room mission and test protocol. No chaos test has been executed by this record; no live Publisher Effect, automatic monitor, or host admission is claimed.


## Common foundation binding
The living task families, repository roles, host authority, open discovery model, and shared ON/OFF invariants are defined by [POINT0-PALANG-CHAOS-FOUNDATION-001](../architecture/CHAOS-THEORY/POINT0-PALANG-CHAOS-FOUNDATION-001.md). This Copy3 record is subordinate to that one common POINT-0/GOLDEN foundation and the existing GPR connection.

The single living task register is [MAIN Issue #218](https://github.com/ahmadnezhadhosseini64-cloud/future-ai-palang-footprint/issues/218), attached to NEXT-051/GPR; Copy3 does not create a separate task queue.
