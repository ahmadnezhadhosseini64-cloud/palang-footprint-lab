# ثبت‌شده‌هایی که باید در Main ادغام یا اصلاح شوند
# Registered Pending Main Reconciliation

**Registry path:** `docs/0.0/REGISTERED-PENDING-MAIN-RECONCILIATION/README.md`  
**Repository role:** `PUBLIC_LAB`  
**State:** `OPEN_END = TRUE` — append-only, continuously updatable.  
**Snapshot observer time:** `2026-12-27T12:14:15+03:30` (UTC `2026-12-27T08:44:15Z`; Europe/Berlin `2026-12-27T09:44:15+01:00`).  
**Time basis:** independent application-time observation; not a cryptographic TSA timestamp.  
**Main source commit at snapshot:** `15ae4fd7f919520a281894445ad7e19cf0155bb1`.

## Purpose and fixed location

This is the single public-safe parking/register location for any LAB change that still needs to be merged into, reapplied to, corrected on, or reconciled against `main`, but has not reached Main for any reason (CI/runner failure, drift, review, permission, external dependency, conflict or supersession).

It remains under the existing POINT-0/GOLDEN → CURRENT-145 → NEXT-051 → POINT-ESKAN → 0.0 chain. It is not a new root, queue, mission, task, event stream, ledger or connection.

## Mandatory interpretation rules

1. An OPEN PR is only a candidate, not an instruction to merge.
2. Before action, re-read live PR state, exact head/base SHAs, current Main, changed files, checks and relevant read-backs.
3. Classify each item as `READY_FOR_EXACT_HEAD_VALIDATION`, `REBASE_OR_REBUILD_REQUIRED`, `OWNER_DECISION_REQUIRED`, `EXTERNAL_BLOCKED`, `ALREADY_PRESENT_ON_MAIN`, `SUPERSEDED` or `NOT_REQUIRED`.
4. Do not merge stale/diverged branches as-is. Rebuild still-needed changes from current Main.
5. A failed job with zero executed steps is startup/runner unknown, not a code assertion or PASS.
6. Documentation-only changes must not be described as application/unit-test success.
7. Public LAB must not contain private RAHM rows, private owner payloads, private hashes, credentials or private logs.
8. Resolve items only after intended changes are in Main and exact Main read-back is recorded. Preserve older blocked records and append resolution receipts.
9. This file remains open. Do not erase resolved history.

## Snapshot — 2026-12-27

- Golden return point PR #206 is merged to LAB Main; the existing anchor has `OPEN_END = TRUE`.
- The temporary `MAIN-REPAIR-REGISTER/README.md` path was created by PR #207 and is being retired in favor of this one canonical directory; its history remains in Git.
- PR #208, an interim receipt branch created from the immediately prior Main, was closed as superseded after the canonical folder decision. Its branch/commit remains history.
- The previous LAB PR-history retirement pass closed 22 stale unmerged PRs without merging or deleting their branches.
- Live open-PR search after closing PR #208 returned zero results at the last query.
- No unresolved LAB Main-bound work item was confirmed at this snapshot; future blockers must be appended here as soon as they are found.

## Per-item continuation format

For each item, append the item ID/workstream, source PR and exact head, current Main SHA, changed paths and compare result, checks and executed steps, owner/review/external dependency, decision and next action, then merge timestamp/SHA/Main read-back/test evidence on resolution.

## Current stable selector

The latest valid status is the last append-only entry whose independent observer time, exact source SHA and direct Main read-back are all present. A later timestamp alone cannot override a newer Main commit or conflicting source. When evidence conflicts, mark `UNRESOLVED` and reconcile before promotion.
