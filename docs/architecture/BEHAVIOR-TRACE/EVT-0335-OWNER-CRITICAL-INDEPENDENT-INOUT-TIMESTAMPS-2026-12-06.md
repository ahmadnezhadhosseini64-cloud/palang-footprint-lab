# EVT-0335 — owner-critical independent timestamp for every IN and OUT

- Event ID: `EVT-0335`
- Date: 2026-12-06
- Parent: `POINT-0/GOLDEN → CURRENT-145 → sole NEXT-051 → existing GPR → PALANG-0.0-ARCHITECTURE-MATURITY-20261206-001`
- 0.0 point: `PALANG-0.0-INDEPENDENT-INOUT-TIMESTAMP-20261206-001`
- Goal ID: `PALANG-GOAL-INTERACTION-TIMESTAMP-20261206-001`
- Interaction ID: `PALANG-INTERACTION-20261206-001`
- USER-IN event ID: `PALANG-USER-IN-20261206-001`
- ASSISTANT-OUT event ID: `PALANG-ASSISTANT-OUT-20261206-001`
- Existing Connection ID: `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`
- Owner: Ahmad Nezhad Hosseini
- State: OPEN — owner-critical architecture/runtime defect under remediation
- PL receipt: [MAIN Issue #218 comment 7462051560](https://github.com/ahmadnezhadhosseini64-cloud/future-ai-palang-footprint/issues/218#issuecomment-7462051560)
- Independent time binding: [TIME-BINDING-EVT-0335](./TIME-BINDING-EVT-0335-INOUT-INDEPENDENT-TIMESTAMPS-2026-12-06.md)

## Owner requirement

Each input and each output must receive its own event identity and independent timestamp. When the original user-side time is unavailable, it must remain UNKNOWN while the assistant/PL still captures its own time; no interaction may be left untimed.

## Root-cause finding

The Mother repository already contains an automatic-interaction registration contract and a host-adapter prototype. The contract itself distinguishes policy from runtime capture and says live ChatGPT capture is not proven. The checked-in adapter creates a server-side `received_utc` timestamp for an event that actually reaches it, persists the event in a local SQLite queue and reads the row back; it reports `repository_write=NOT_IMPLEMENTED` and `live_producer_connected=false`. The legacy direct GitHub worker is disabled fail-closed. No evidence currently establishes that this ChatGPT conversation is connected as a live producer to that adapter.

Therefore the failure is the gap between a governing rule, an actual host-side producer, durable per-event persistence and end-to-end read-back. Merely writing another policy or reporting an intention is not a fix.

## Mandatory per-event timestamp contract

Every individual IN and OUT must have distinct event IDs, event type, interaction_id, goal_id, parent-event link and the existing Connection ID; a mandatory captured/generated UTC timestamp with source and precision; original source-message time as a separate field (UNKNOWN if unavailable); separate repository-received, commit, read-back and delivery-ACK times; secure payload custody or reference; content digest; destination status; and read-back result.

For USER-IN, if source/client time is unavailable, preserve UNKNOWN and populate assistant/PL capture time from an offset-aware clock. For ASSISTANT-OUT, sample a separate generation time; never reuse IN time. Capture/generation time is not a substitute for source send time, commit time or delivery ACK.

## Current interaction evidence — manual private RAHM capture

- USER-IN: `PALANG-USER-IN-20261206-001`; original source/client time UNKNOWN; assistant/PL capture `2026-12-06T21:24:39+03:30` / `2026-12-06T17:54:39Z`.
- ASSISTANT-OUT: `PALANG-ASSISTANT-OUT-20261206-001`; independent assistant generation `2026-12-06T21:36:21+03:30` / `2026-12-06T18:06:21Z`.
- Both complete raw payloads were manually committed as separate files in the private RAHM/Copy2 evidence branch and independently fetched back. The sanitized repositories do not contain the raw owner input/output.
- Pair read-back capture: `2026-12-06T21:37:35+03:30` / `2026-12-06T18:07:35Z`.
- Delivery/render ACK: UNKNOWN / not returned by the host.

## Failure-safe behavior

A missing original client time is not a reason to omit the event: use assistant/PL capture time and clearly retain source-time UNKNOWN. A missing durable destination leaves timestamped CAPTURED-IN-SESSION / DURABLE-WRITE-PENDING in the existing NEXT-051 task. A write failure, unavailable connector, missing ACK, missing read-back or mismatch leaves the item OPEN / BLOCKED. Retries reuse the same event/idempotency identity.

## Runtime proof boundary

This repository action manually registers one interaction. It does not attach a live producer to ChatGPT or guarantee that future messages are automatically intercepted. The currently inspected Mother adapter is not connected to this assistant runtime; its GitHub repository write path remains unimplemented; the legacy direct worker is disabled. A genuinely automatic future path requires an owner-controlled supported producer, private RAHM destination, authentication, durable queue, retry/idempotency, exact per-event receipts and fresh-session restart/read-back tests. Until those runtime gates pass, do not claim universal live automatic capture.

No direct write to protected main, no merge, no GPR activation and no host admission are implied by this event.
