# EVT-0335 — owner-critical independent timestamp for every IN and OUT

- Event ID: `EVT-0335`
- Date: 2026-12-06
- Parent: `POINT-0/GOLDEN → CURRENT-145 → sole NEXT-051 → existing GPR → PALANG-0.0-ARCHITECTURE-MATURITY-20261206-001`
- 0.0 point: `PALANG-0.0-INDEPENDENT-INOUT-TIMESTAMP-20261206-001`
- Goal ID: `PALANG-GOAL-INTERACTION-TIMESTAMP-20261206-001`
- Interaction ID: `PALANG-INTERACTION-20261206-001`
- Existing Connection ID: `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`
- Owner: Ahmad Nezhad Hosseini
- State: OPEN — owner-critical architecture defect under remediation
- MAIN PL receipt: [Issue #218 comment 7462051560](https://github.com/ahmadnezhadhosseini64-cloud/future-ai-palang-footprint/issues/218#issuecomment-7462051560)
- Time binding: [TIME-BINDING-EVT-0335](./TIME-BINDING-EVT-0335-INOUT-INDEPENDENT-TIMESTAMPS-2026-12-06.md)

## Owner requirement

Each input and each output must receive its own event identity and independent timestamp. When the original user-side time is unavailable, it must remain UNKNOWN while the assistant/PL still captures its own time; no interaction may be left untimed.

## Findings

The Mother contract already defines full interaction capture, but live ChatGPT producer wiring is not proven. The checked-in adapter timestamps only events that actually reach it, persists them to SQLite and reads them back; it reports no repository write implementation and no connected live producer. The legacy direct GitHub worker is disabled fail-closed. Therefore policy text is not an operational capture path.

## Mandatory timestamp fields

- Every USER-IN: event_id, goal_id, interaction_id, parent_event_id, source_message_time_utc (or UNKNOWN), assistant_pl_captured_at_utc, timestamp_source, precision, UTC and derived local offset.
- Every ASSISTANT-OUT: distinct event_id, same goal_id and interaction_id, parent IN event, assistant_generated_at_utc, timestamp_source, precision, UTC and derived local offset.
- Separate repository_received_at_utc, commit_at_utc, read_back_at_utc and delivery_ack_at_utc; no timestamp substitutes for another.
- A missing source timestamp is not a missing capture timestamp. No IN/OUT is complete without a non-empty capture/generation time.

## Proof boundary

This repository is a sanitized reference mirror. Raw owner input/output is stored only in private RAHM/Copy2. The current assistant session has not established a universal background producer. Future automatic capture still requires an owner-controlled supported connector, durable event queue, per-event ACK, idempotent retry, interruption/restart recovery and fresh exact read-back. Until those runtime gates pass, do not claim universal live automatic registration.
