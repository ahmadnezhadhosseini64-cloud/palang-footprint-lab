# PALANG CONTINUITY & RESUME PROTOCOL
## Single-cursor recovery contract for POINT-0/GOLDEN → CURRENT-145 → NEXT-051

- Stable ID: `PALANG-0.0-CONTINUITY-RESUME-PROTOCOL-20261214-001`
- Version: `1.0.0`
- Record type: shared architecture protocol / sanitized mirror.
- Parent: the existing `POINT-0/GOLDEN → CURRENT-145 → sole NEXT-051 → POINT-ESKAN → 0.0` chain.
- Connection ID: `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`.
- Existing task: `INTAKE-OWNER-DAILY-ENGINE-AUDIT-20261205-001`.
- Canonical private execution and event custody: RAHM/Copy2, `ahmadnezhadhosseini64-cloud/palang-footprint`.
- Owner / final authority: Ahmad Nezhad Hosseini. Palang-Yaar is the bounded technical executor and continuity steward, not the owner.
- Status: architecture contract; no new root, queue, task, ledger, scheduler, automation, branch policy, or production authority.

## 1. Problem this protocol closes

A new session or scheduled phase must not reconstruct the project from chat history, repeat completed audits, revive superseded snapshots, or restart work at an earlier milestone. It must resume from the latest independently verified durable state and advance only the unfinished edge.

This protocol is a continuation layer over existing records. It does not replace POINT-0/GOLDEN, CURRENT-145, NEXT-051, the existing RAHM event stream, the A/B/C automations, the TaskExecutor, or GPR.

## 2. Three-layer continuity architecture

### Layer A — stable shared contract

This document is mirrored byte-for-byte in Mother, RAHM, MASTER and LAB. It defines how all future sessions and phases discover, validate and advance the same state.

### Layer B — one live operational cursor

The only live cursor and full-fidelity event ledger remain the existing private RAHM main JSONL:

`04-COPY-LANES/COPY2-SAFE-TEST/05-AI-COGNITION/task-engine-events-2026-12-12.jsonl`

Do not create a second manifest ledger, status database, queue, task, compensation record, or parallel event file. Each new phase appends to this file using the current fetched blob SHA and read-back verification.

The cursor is represented inside the existing INPUT/OUTPUT/RECEIPT payloads as a clearly delimited `PALANG_CONTINUITY_CURSOR_V1` block. The latest valid RECEIPT is the continuation point. A report, PR comment, scheduler completion, branch head, or chat transcript is not a substitute.

### Layer C — discovery and sanitized pointers

Mother remains the canonical index and owner-facing decision point. MASTER carries architecture-only metadata. LAB carries synthetic/sanitized protocol copies only. RAHM alone carries raw owner event text and full-fidelity execution receipts.

Existing Mother Issue #218 and MASTER PR #71 continuity comments are navigation pointers; they must never outrank the live RAHM JSONL or be treated as event custody. Preserve their existing comment identities when updating pointers.

## 3. Mandatory resume algorithm — run this before doing work

1. Read this protocol and the canonical lineage. Confirm the existing task ID, connection ID and sole NEXT-051 queue. Never infer a new root from an older embedded snapshot.
2. Fetch the current RAHM main branch and the complete canonical JSONL. Record the fetched blob SHA and record count. Do not rely on a SHA copied from a prior chat, cached pointer, prompt, or report.
3. Parse events in file order. Locate the latest complete, valid INPUT → OUTPUT → RECEIPT chain and its cursor block. Verify event IDs occur exactly once, kinds, parents, per-record timestamps, payload hashes/byte counts where specified, and the receipt's referenced pre-receipt source SHA.
4. Reconcile any records appended after the previous cursor. If the file advanced, the newest valid receipt wins; do not overwrite or discard concurrent records. If a write conflict occurs, refetch main and reconcile before retrying.
5. Build the working set as: completed actions (do not repeat), unfinished actions (resume at their first incomplete gate), external dependencies (preserve exact blocker and pursue only actions that do not need that external step), and next eligible phase (exact predecessor required).
6. Check idempotency before every action. If an exact RESULT and independent READBACK_VERIFIED already exist, do not replay the action. Record only the required no-op/schedule observation when a scheduled invocation still needs its own audit triple.
7. Perform only the next bounded action allowed by the existing task, source, permissions and evidence gates. A scheduler trigger is not execution; a synthetic LAB pass is not private RAHM validation; an anchor equality read is not general Worker execution.
8. Append separate INPUT, OUTPUT and RECEIPT events to the same RAHM JSONL. Each record gets its own fresh UTC timestamp and the Tehran representation of that same instant. Capture actual automation run ID, scheduled time and start time only when supplied by the platform; otherwise write UNKNOWN. Never backdate or reuse a timestamp.
9. OUTPUT must distinguish completed, blocked, not-run and externally dependent work. It must contain a cursor block with: cursor_version; parent_receipt_event_id; source_stream_path; source_blob_sha_before_append; record_count_before_append; last_verified_event_id; completed_action_ids; incomplete_action_ids; open_gates; next_action; next_phase; exact next_phase_parent_readback_id (or UNKNOWN); replay_protection_key; and destination-specific verification states.
10. After appending, fetch RAHM main again. Verify each new event is present exactly once and in the required order, its parent chain is correct, the RECEIPT is last, and the returned final blob SHA/record count are captured in the read-back evidence. A failed or partial write remains OPEN; never claim it registered.
11. Update only existing sanitized pointers after the RAHM read-back succeeds. Preserve their comment IDs. No raw owner text, secret, token, private ledger body, or certificate sidecar enters MASTER or LAB.
12. Report only the delta since the previous valid cursor, then state the exact next action and its predecessor. Do not re-tell the project history on every run.

## 4. Cursor and state semantics

- The cursor is a recovery index over the existing append-only stream, not a second source of truth.
- A cursor is valid only when its referenced RECEIPT is fetched from current RAHM main and its chain validates.
- If the cursor is missing, malformed, duplicated or mismatched, stop action execution and recover from the last earlier valid RECEIPT. Do not guess.
- If INPUT exists without OUTPUT, resume by reconciling that INPUT and append the missing OUTPUT; do not create a second INPUT for the same interaction.
- If OUTPUT exists without RECEIPT, independently read it back and append the missing RECEIPT only after verification.
- If INPUT/OUTPUT/RECEIPT is complete but a TaskExecutor result is absent, do not label it execution success. Preserve the relevant gate as NOT RUN / NOT VERIFIED.
- If an action is already executed and verified, mark it complete in the cursor and use idempotent no-op for any later duplicate trigger.
- Corrections are append-only and reference the exact records they correct. Never rewrite historical source text or erase failed results.

## 5. Daily A/B/C phase continuity

Existing A/B/C entry points and their configured Asia/Tehran times remain unchanged. Current schedule source remains the existing RAHM `daily_engine_schedule.json`; this document does not redefine it.

- A consumes the exact qualifying predecessor C of the immediately previous local date.
- B consumes the exact same-date A receipt.
- C consumes the exact same-date B receipt and existing minimum elapsed-time gate.
- A HOLD receipt is an auditable handoff but never qualifying engineering execution. Preserve HOLD and perform only separately authorized bounded work.
- ChatGPT A/B/C automations do not imply GitHub Actions dispatch. The assigned-mission workflow must not be described as scheduled unless a real schedule trigger and run evidence exist.
- If an earlier owner-authorized phase already has a verified result/readback, the scheduled invocation must not replay it. It may append its own `SKIPPED_ALREADY_EXECUTED_EARLY / IDEMPOTENT_NOOP` INPUT/OUTPUT/RECEIPT audit.

## 6. Status and safety invariants

Keep these independent and evidence-gated: source registration; repository read-back; tests; hosted CI; Worker execution; TaskExecutor RESULT; TaskExecutor READBACK; quota; compensation; GPR; delivery; transport; receiver ACK; owner ACK; external destinations.

Until exact evidence changes them, preserve current safe values: quota `0 / UNUSED`; GPR `OFF / NOT VERIFIED`; delivery `PREPARED`; transport not sent; receiver/owner ACK absent; NEXT-051 OPEN. Do not add a payment method, enable overage, expose credentials, broaden permissions, or move private content to LAB.

A status may be called complete only for the precise layer that has write, independent fetch/read-back and comparison evidence. Registration is not testing; testing is not production activation; delivery preparation is not transport; transport is not ACK.

## 7. Definition of no-restart continuity

A new session is considered resumed only after it can independently identify:
- the existing root, checkpoint, sole queue, task and connection;
- the current private RAHM stream and latest valid receipt;
- completed actions that must not be replayed;
- unfinished work and external blockers;
- the exact next action and its predecessor/readback ID;
- timestamp and destination verification boundaries.

The session then executes only that next action. Repeating the full excavation without a changed source, invalid cursor or new owner instruction is a continuity defect.

## 8. Change control

This protocol is a versioned child under the existing root and sole NEXT-051. Future revisions append a new version and preserve this source. Promote sanitized copies in the established order LAB → RAHM → MASTER → Mother, using PRs, exact-head/source verification and independent main read-back. The full-fidelity cursor and private records stay exclusively in RAHM. No automatic merge or production activation is implied.

---
End of protocol v1.0.0.
