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