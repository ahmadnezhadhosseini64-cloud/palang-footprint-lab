# ثبت‌شده‌هایی که باید در Main ادغام یا اصلاح شوند
# Registered Pending Main Reconciliation

- **Fixed path:** `docs/0.0/REGISTERED-PENDING-MAIN-RECONCILIATION/README.md`
- **Repository role:** `PUBLIC_LAB`
- **State:** `OPEN_END = TRUE` — append-only and continuously updatable.
- **Independent observer time:** `2026-12-27T12:11:08+03:30` (Tehran) / `2026-12-27T08:41:08Z` (UTC) / `2026-12-27T09:41:08+01:00` (Europe/Berlin).
- **Time source:** independent application-time observation; not a cryptographic TSA.
- **Main at snapshot:** `20a765efbff8e05526e07931a9d59cd83dcff2b4`
- **GitHub source commit time:** `2026-12-27T08:14:54Z` (separate from observer time).

## Purpose

This is the fixed register for changes already recorded in this repository that still need Main reconciliation but have not reached Main for any reason (stale branch, checks/runner, review, permissions, external dependency, conflict, or supersession).

It remains under the existing POINT-0/GOLDEN → CURRENT-145 → NEXT-051 → POINT-ESKAN → 0.0 chain. It is not a new root, queue, mission, task family, event stream, ledger or connection.

## Mandatory interpretation rules

1. An OPEN PR is only a candidate, never an automatic merge instruction.
2. Before action, re-read live PR state, changed files, exact head/base SHAs, current Main, reviews, checks and source receipts.
3. Classify each item as `READY_FOR_EXACT_HEAD_VALIDATION`, `REBASE_OR_REBUILD_REQUIRED`, `OWNER_DECISION_REQUIRED`, `EXTERNAL_BLOCKED`, `ALREADY_PRESENT_ON_MAIN`, `SUPERSEDED` or `NOT_REQUIRED`.
4. Never merge stale or diverged branches as-is. Reapply only the still-needed change to a fresh branch based on latest Main; preserve the old branch/PR as history.
5. A failed workflow with zero executed steps is an infrastructure/startup failure, not an application test result. It cannot be recorded as PASS.
6. For code, require exact-head tests and applicable safety gates before promotion. Documentation-only changes must be labeled as such.
7. Public mirrors contain sanitized metadata only; no private owner payloads, private ledger rows/hashes, private logs, credentials or secrets.
8. When a blocker is removed, update the item here and append merge timestamp, merge SHA, Main read-back SHA, file blob SHA(s), tests and independent observer time. Never delete earlier blocked history.
9. This file remains open. A resolved item is marked `RESOLVED_WITH_EVIDENCE`, not erased.

## Open PR inventory at this observation

The PRs below were returned by GitHub's live `state=open` search. They are **untriaged Main candidates**; some may already be represented on Main or be superseded. No automatic merge is authorized by listing them.

- [PR #208](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint-lab/pull/208) — **docs: append Main repair-register readback receipt** — last update `2026-12-27T08:41:47Z` — `OPEN / TRIAGE_REQUIRED`


### Current LAB disposition
- The Golden open-ended point was merged by PR #206. The current Main baseline at this snapshot is `20a765efbff8e05526e07931a9d59cd83dcff2b4`.
- Zero open PRs were returned by GitHub at this observation. No currently open LAB PR integration candidate was found.
- Historical closed PRs stay closed; branches and commits remain available for traceability. Reopening requires explicit owner direction.
- This is public LAB only. No private repository access is granted to Host-002 by this folder.


## Per-item continuation format

For detailed evidence, create `PR-<number>.md` in this same folder and link it here. Record:
- PR/issue ID and workstream;
- exact current Main SHA and PR head/base SHA;
- changed paths and compare result;
- review/check result and whether job steps actually executed;
- external/owner dependency and current disposition;
- after completion: merge timestamp, merge SHA, Main read-back SHA, file blob SHA(s), test evidence and independent observer time.

## Latest-valid selector

Choose the last append-only record with the latest independent observer time **and** a matching source SHA plus direct read-back. Timestamp alone cannot override newer Main or conflicting evidence. Mark conflicts `UNRESOLVED` until reconciled.
