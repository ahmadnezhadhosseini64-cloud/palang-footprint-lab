# 0.0 — Immutable media, event ledger, and no-CI verification contract

**Record ID:** `PALANG-0.0-IMMUTABLE-MEDIA-CHAT-LEDGER-20261208-001`  
**Owner:** Ahmad Nezhad Hosseini (احمد نژادحسینی)  
**Recorded at:** 2026-12-08T10:57:00+03:30  
**Parent chain:** POINT-0/GOLDEN → CURRENT-145 → sole NEXT-051 → existing GPR → 0.0  
**Existing connection ID:** `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`  
**Placement:** Copy3 proposal only; requires review and owner-controlled promotion. No MAIN/RAHM write is performed by this record.

## 1. Non-negotiable invariants

1. A user IN and an assistant OUT are separate immutable events. Each gets its own event ID, timestamp, payload digest, actor, direction, conversation/thread reference, goal reference, and version.
2. A later OUT never overwrites an earlier OUT. Corrections, clarifications, retries, and regenerated outputs are new events linked to the prior event(s).
3. Event timestamps are captured at event creation in UTC (RFC 3339); the original offset/local display may also be retained. Never infer a missing historical timestamp. Record timestamp source and clock quality.
4. An event is not considered delivered merely because it was generated. Delivery, user-visible rendering, user ACK, and read-back are distinct states; unknown remains UNKNOWN, never silently promoted to success.
5. No claim of repository connection, synchronization, merge, CI pass, or completion without exact repository/ref/path/SHA and independent read-back evidence.
6. MAIN, MASTER/GOLDEN and RAHM remain protected. Copy3 is proposal/test intake only. A PR or passing local test is not promotion authority.

## 2. Immutable original-image / media rule

**The original image is the source object, not a prompt to recreate.**

- On first receipt, preserve the original bytes as an immutable object. Compute and record SHA-256, byte length, media type, dimensions (when applicable), acquisition event ID, and storage locator.
- Every later display, review, comparison, or retrieval must reference that exact object and verify its SHA-256 before use. A display/thumbnail may be generated only as a clearly labelled derivative; it must never replace or be represented as the original.
- Never call image generation, redraw, enhancement, crop, recompression, format conversion, metadata stripping, or any other transformation during a request to recall, reopen, quote, or show the original.
- If exact original bytes are unavailable, say **ORIGINAL UNAVAILABLE**. Do not synthesize a substitute, even if it looks identical.
- A modified image is a new derivative with its own object ID, parent-original ID, transformation description, tool/version, timestamp, and SHA-256. It is not the reference image.
- Owner lock: the owner's “unchanged / immutable” designation blocks transformations by both assistant and owner-facing workflows. Unlocking requires a separate explicit owner command that identifies the derivative operation; it does not alter the original.

## 3. Chat IN/OUT event envelope

Each event must be independently append-only and include at minimum:

```json
{
  "event_id": "globally-unique-id",
  "event_type": "IN|OUT|DELIVERY|ACK|READBACK|FAILURE|RECOVERY",
  "created_at_utc": "RFC3339 timestamp",
  "source_timezone": "original offset or IANA zone when known",
  "timestamp_source": "platform|connector|user-supplied|estimated",
  "conversation_id": "stable conversation reference",
  "thread_id": "stable thread reference",
  "goal_id": "goal reference or explicit null",
  "parent_event_ids": [],
  "actor": "user|assistant|system|external",
  "payload": "exact text or immutable media object reference",
  "payload_sha256": "digest of exact stored bytes",
  "media_objects": [],
  "version": 1,
  "delivery_state": "unknown|rendered|delivered|failed",
  "ack_state": "not-requested|pending|acknowledged|unavailable",
  "readback_state": "not-run|matched|mismatch|unavailable"
}
```

This envelope is a minimum schema contract, not a claim that the current chat platform exposes every field. Unsupported fields must remain explicitly unavailable/unknown; never fabricate them.

## 4. Correct relationship model

- IN and OUT are independent records; cardinality is many-to-many.
- One IN may produce multiple OUT versions or follow-up outputs.
- One OUT may answer or depend on multiple IN events.
- Use explicit `parent_event_ids`, `goal_id`, `conversation_id`, and `thread_id`; do not force one-IN/one-OUT pairing.
- Store the exact user-visible OUT separately from internal drafts or tool traces. An internal draft is not the delivered OUT.

## 5. No-paid-CI verification path

GitHub Actions is optional acceleration, never the only proof gate. When Actions are unavailable, disabled, quota-blocked, or require payment:

1. Run the same deterministic test command locally or in an available free environment.
2. Capture command, environment/runtime version, start/end timestamps, exit code, test count, stdout/stderr digest, and exact tested commit SHA.
3. Store the result as an evidence artifact/commit or attach it to the PR; do not label it CI.
4. A second independent clean-workspace run must reproduce the result before the gate is marked reproducible.
5. If no execution environment is available, mark **BLOCKED — EXECUTION NOT PERFORMED**. Static inspection or a written plan is not a passing test.
6. A local pass cannot satisfy a GitHub branch-protection check that explicitly requires a named GitHub Actions status. Do not bypass branch protection; either use an allowed free runner/status source or leave the PR blocked and report the exact blocker.

## 6. Required failure-injection simulation (must run without GitHub Actions)

The implementation is not accepted until executable tests cover:

| Case | Injection | Required result |
|---|---|---|
| M01 | Reopen original image | Same bytes and SHA-256; no generation/transformation call |
| M02 | Original bytes missing | ORIGINAL UNAVAILABLE; no substitute generated |
| M03 | Attempt to overwrite immutable object | Rejected; original digest unchanged |
| M04 | Create edited derivative | New ID and digest; original remains unchanged |
| E01 | Same event submitted twice | Idempotent duplicate detection; one canonical event |
| E02 | Two outputs for one input | Both OUT events retained, separately timestamped |
| E03 | One output references multiple inputs | All parent links retained |
| E04 | Clock/timezone unavailable | Explicit unknown/source marker; no invented timestamp |
| D01 | Output generated but not rendered | Delivery remains unknown/not-delivered |
| D02 | Delivery ACK missing | ACK remains pending/unavailable; no success claim |
| R01 | Read-back payload differs | Mismatch; route latches OFF |
| R02 | Interrupted transfer then retry | Resume is idempotent and verifies same task + SHA |
| C01 | GitHub Actions unavailable | Local evidence path used; no CI-pass claim |
| C02 | Required hosted check absent | PR remains blocked; no branch-protection bypass |

## 7. Route and promotion gates

The existing shared GPR route remains **OFF / NOT VERIFIED** until both directions independently pass exact-SHA transfer, destination read-back, same-task ACK, interruption recovery, and failure-latch tests. A partial pass in one direction does not enable the shared route.

Promotion order remains: Copy3 proposal → PL review → RAHM evidence/validation → owner-authorized promotion path → destination read-back. This file alone does not connect or write to Mother, MAIN, MASTER, or RAHM.

## 8. Status at record creation

- **DONE WITH EVIDENCE:** Copy3 branch created for this proposal (branch name is shown in the PR).
- **POSSIBLE / QUEUED:** Implement the event store, media object store, verifier, and failure-injection tests.
- **EXTERNAL / NOT VERIFIED:** Promotion to Mother/MAIN and synchronization across the four repositories; private RAHM/Master access; live bidirectional GPR; actual original-image byte preservation unless the original bytes are present in the implementation store.
- **NOT CLAIMED:** No CI pass, no test pass, no merge, no Mother/RAHM write, and no four-repository synchronization is claimed by this record.

## 9. Acceptance evidence required before closure

- Source branch and exact commit SHA.
- Changed-file list and diff review.
- Executed test log with exit code and tested SHA.
- Independent clean-workspace rerun.
- Original-image fixture SHA before and after all tests.
- Read-back showing byte-for-byte original object equality.
- PR review and owner authorization for any promotion.
- Destination repository/ref/SHA and read-back receipt for each actual hop.

**Failure policy:** if any identity, timestamp, digest, ACK, or read-back check is missing or ambiguous, keep the item open and the route OFF. Never repair missing evidence by inventing it.
