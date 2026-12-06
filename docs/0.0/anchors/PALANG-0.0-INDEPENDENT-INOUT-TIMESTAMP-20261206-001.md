# PALANG-0.0-INDEPENDENT-INOUT-TIMESTAMP-20261206-001 — independent timestamp point for every interaction IN and OUT

- Point ID: `PALANG-0.0-INDEPENDENT-INOUT-TIMESTAMP-20261206-001`
- Parent root: `POINT-0/GOLDEN`
- Current checkpoint: `CURRENT-145`
- Sole queue: `NEXT-051`
- Parent working anchor: `PALANG-0.0-ARCHITECTURE-MATURITY-20261206-001`
- Owner: Ahmad Nezhad Hosseini
- Goal ID: `PALANG-GOAL-INTERACTION-TIMESTAMP-20261206-001`
- Interaction ID: `PALANG-INTERACTION-20261206-001`
- Event: [EVT-0335](../../architecture/BEHAVIOR-TRACE/EVT-0335-OWNER-CRITICAL-INDEPENDENT-INOUT-TIMESTAMPS-2026-12-06.md)
- Independent time binding: [TIME-BINDING-EVT-0335](../../architecture/BEHAVIOR-TRACE/TIME-BINDING-EVT-0335-INOUT-INDEPENDENT-TIMESTAMPS-2026-12-06.md)
- Existing Connection ID: `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`
- State: ACTIVE CHILD POINT / IMPLEMENTATION AND RUNTIME ACCEPTANCE OPEN

## Permanent invariant

1. Every USER-IN is its own event, with a distinct event ID and independent assistant/PL capture timestamp.
2. Every ASSISTANT-OUT is its own event, with a distinct event ID and independent assistant-generation/capture timestamp.
3. Both are linked to one interaction_id, the stable goal_id, previous-event link, existing Connection ID and current NEXT-051 lineage.
4. The original source-message timestamp is separate from the capture timestamp. When unavailable, it is UNKNOWN, while the assistant/PL capture timestamp is still required.
5. UTC is canonical. A local timezone display is derived from the same instant and carries its declared offset/zone.
6. Repository receive, commit, read-back and actual delivery ACK each retain separate event timestamps.
7. No event is silently dropped because a source time is unavailable, the owner is offline, a response is interrupted, or a destination is unavailable.
8. No record is marked complete without durable write, exact SHA/blob receipt, independent read-back and content match for the declared destination.
9. Private raw owner input/output stays in RAHM/Copy2. MAIN, MASTER and Copy3/Lab carry sanitized event IDs, policy rules and evidence pointers only.

## Failure-safe execution

If the platform does not expose the original user-side time, PL must immediately use its own offset-aware current-time source and explicitly label the value as assistant/PL capture time. If that source is unavailable, use the assistant runtime clock with source and precision. If no clock can be accessed, mark the event BLOCKED and do not leave it appearing registered. A missing durable write remains OPEN / DURABLE-WRITE-PENDING with an exact next action.

## Runtime proof gates

- Actual ChatGPT producer/connector reaches the authorized capture endpoint.
- USER-IN and ASSISTANT-OUT each produce independent IDs and timestamps.
- Exact payloads or private references and separate digests are durably stored.
- A receiver ACK is returned for each event.
- Idempotent retry, duplicate conflict, interruption, restart and cold-start recovery pass.
- Exact-SHA/blob read-back and content match independently pass.
- Separate destination status exists for private RAHM and each approved sanitized mirror.

## Current evidence

- USER-IN source time is UNKNOWN; assistant-side capture time is recorded in TIME-BINDING-EVT-0335.
- The final ASSISTANT-OUT timestamp and exact output payload must be appended independently before this interaction can be called a complete pair.
- The live ChatGPT producer is not connected/proven; this document is a proposal/working point, not proof of always-on automatic capture.
- Current PL intake: [Issue #218 / task](https://github.com/ahmadnezhadhosseini64-cloud/future-ai-palang-footprint/issues/218#issuecomment-7462051560).

## Canonical position

This point is an additive child of the existing POINT-0/GOLDEN → CURRENT-145 → sole NEXT-051 → existing GPR lineage. It creates no root, parallel queue, goal family or Connection ID.
