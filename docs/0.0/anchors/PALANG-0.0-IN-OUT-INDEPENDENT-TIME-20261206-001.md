# PALANG-0.0 — ثبت زمانی مستقل و اجباری هر ورودی و خروجی

- Stable Point ID: `PALANG-0.0-IN-OUT-INDEPENDENT-TIME-20261206-001`
- Event: `EVT-0340` (canonical detail in private MAIN)
- Goal ID: `GOAL-INOUT-INDEPENDENT-TIME-20261206-001`
- Interaction family: `INT-YYYYMMDD-NNN` with independent `IN-YYYYMMDD-NNN` and `OUT-YYYYMMDD-NNN`
- Canonical root: `POINT-0/GOLDEN`
- Existing lineage: `POINT-0/GOLDEN → CURRENT-145 → sole NEXT-051 → existing GPR ↔ V`
- Existing Connection ID: `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`
- PL register: [Issue #218](https://github.com/ahmadnezhadhosseini64-cloud/future-ai-palang-footprint/issues/218)
- Runtime acceptance gate: [Issue #20](https://github.com/ahmadnezhadhosseini64-cloud/future-ai-palang-footprint/issues/20)
- Version: 1.0.0
- Status: OPEN / OWNER-DIRECTED / IMPLEMENTATION CANDIDATE — NOT MERGED OR RUNTIME-ACCEPTED

## 1. Binding rule

Every user input and every assistant output is a separate immutable message event. Each event receives its own message ID and its own runtime capture timestamp. A shared interaction ID, goal ID and existing Connection ID join the IN and OUT records; they do not collapse their timestamps into one pair-level time.

## 2. Timestamp fallback — no silent omission

- UTC is canonical. A local display time is derived from the same UTC instant using the explicitly named IANA timezone.
- Preserve the source message timestamp separately when a trusted platform timestamp is actually exposed.
- When the user's exact message time is unavailable, retain `source_message_time_utc: null` and `source_timestamp_status: NOT_EXPOSED` (or the precise applicable UNKNOWN/UNAVAILABLE state). Capture the assistant/runtime's own observation time in the separate mandatory `runtime_capture_time_utc` field.
- For assistant output, capture the runtime's own egress/handoff time independently. Do not reuse the input timestamp.
- Never rename a runtime capture timestamp as the original send/generation time.
- Git commit time is a separate repository-registration timestamp. It never substitutes for the message timestamp or runtime capture timestamp.

## 3. Required fields on each IN and OUT record

`interaction_id`, direction-specific `message_id`, `goal_id`, existing `connection_id`, exact content or durable content reference, source timestamp (nullable with explicit status/source), mandatory runtime capture timestamp and its source, content digest, write receipt, read-back result and recovery pointer.

## 4. Fail-closed behavior

- Missing source message time is not a reason to omit the runtime capture time.
- If the runtime clock is unavailable, record `CAPTURE_TIME_UNAVAILABLE`, keep the event OPEN/FAILED and do not claim registration success.
- If writing fails, keep the event OPEN/BLOCKED with the failure receipt. Do not turn a conversational note into a repository receipt.
- An exact retry is idempotent. Reusing an ID with different content is a conflict and must be rejected.
- A record is `REGISTERED / READ-BACK VERIFIED` only after a real write, exact digest comparison and independent fetch/read-back.
- The IN event must be captured at the host ingress boundary and the OUT event at the host egress boundary. A repository API or a schema alone does not prove a live host adapter is connected.

## 5. Mandatory processing sequence

`IN_CAPTURE → IN_WRITE → IN_READBACK → PROCESS → OUT_CAPTURE → OUT_WRITE → OUT_READBACK → PAIR_MATCH → PL_RECEIPT`

Any failed step remains visible and resumable under the same point, goal and queue. No new root, queue, checkpoint family or connection is created.

## 6. Four-repository role boundary

This point is a role-bound child of the one common root. MAIN is canonical; MASTER carries the invariant reference; Copy2/RAHM carries implementation and verification; Copy3/Lab carries only the sanitized public contract. Raw owner conversation content remains in private MAIN/RAHM lanes and is not copied into the public Lab mirror.

## 7. Current implementation boundary

The MAIN candidate adds a per-message API that timestamps IN at API ingress and OUT at API egress, stores each event separately, requires `goal_id` and the existing Connection ID, rejects conflicting ID reuse, and verifies read-back hashes. The API is a usable capture boundary only when a permitted host adapter actually calls it for each message. Automatic capture from the live ChatGPT conversation stream is NOT VERIFIED until that adapter is connected and tested.

## 8. Acceptance gates

1. Schema-valid positive and negative fixtures.
2. Separate IN and OUT timestamps with explicit source and fallback behavior.
3. Exact content and digest retention.
4. Idempotent exact replay and fail-closed conflicting replay.
5. IN-by-ID and OUT-by-ID independent read-back, pair lookup and restart recovery.
6. Exact candidate SHA, CI run/job receipt and read-back.
7. Actual host ingress/egress adapter integration and live message acceptance.
8. Owner-controlled promotion of the four role-bound mirrors; PR existence alone is not synchronization.

**Root and queue remain unchanged:** `POINT-0/GOLDEN → CURRENT-145 → NEXT-051`. This point stays OPEN until the applicable evidence gates pass.
