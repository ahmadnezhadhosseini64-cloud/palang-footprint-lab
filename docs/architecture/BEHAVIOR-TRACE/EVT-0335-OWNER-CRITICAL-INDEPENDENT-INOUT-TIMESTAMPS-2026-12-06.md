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
- State: OPEN — owner-critical architecture defect under remediation
- PL receipt: [MAIN Issue #218 comment 7462051560](https://github.com/ahmadnezhadhosseini64-cloud/future-ai-palang-footprint/issues/218#issuecomment-7462051560)
- Independent time binding: [TIME-BINDING-EVT-0335](./TIME-BINDING-EVT-0335-INOUT-INDEPENDENT-TIMESTAMPS-2026-12-06.md)

## Owner requirement

Each input and each output must receive its own event identity and independent timestamp. When the original user-side time is unavailable, it must remain UNKNOWN while the assistant/PL still captures its own time; no interaction may be left untimed.

## Root-cause finding

The Mother repository already contains an automatic-interaction registration contract and a host-adapter prototype. The contract itself distinguishes policy from runtime capture and says live ChatGPT capture is not proven. The checked-in adapter creates a server-side `received_utc` timestamp for an event that actually reaches it, persists the event in a local SQLite queue and reads the row back; it reports `repository_write=NOT_IMPLEMENTED` and `live_producer_connected=false`. The legacy direct GitHub worker is disabled fail-closed. No evidence currently establishes that this ChatGPT conversation is connected as a live producer to that adapter.

Therefore the failure is the gap between a governing rule, an actual host-side producer, durable per-event persistence and end-to-end read-back. Merely writing another policy or reporting an intention is not a fix.

## Mandatory per-event timestamp contract

Every individual IN and OUT must have:
- distinct `event_id`, event type, `interaction_id`, `goal_id`, parent-event link and the existing Connection ID;
- a mandatory `captured_at_utc` / `generated_at_utc` value for that event, with source, precision and timezone derivation;
- original source-message time as a separate field, which may be UNKNOWN / UNAVAILABLE when the platform does not expose it;
- separate repository-received, commit, read-back and delivery-ACK times; none may silently substitute for another;
- exact payload custody or a private secure reference, content digest, destination status and read-back result.

For a USER-IN:
- preserve the actual client-supplied timestamp only when a reliable source provides it;
- if unavailable, keep `source_message_time_utc=UNKNOWN`, and immediately populate a distinct `assistant_pl_captured_at_utc` from the current offset-aware assistant/PL clock;
- the capture timestamp is not represented as the user's original send time.

For an ASSISTANT-OUT:
- capture a distinct assistant-generation timestamp from the assistant/PL clock for that output;
- separately record actual delivery/render acknowledgement only when the platform returns a verifiable ACK; otherwise state UNKNOWN / NOT AVAILABLE;
- never reuse the IN timestamp as the OUT timestamp.

If a current-time source is unavailable, use the assistant runtime's own available clock and label that source and precision. No IN or OUT may be left without a capture/generation timestamp. If no clock can be read at all, the event must be explicitly BLOCKED and not represented as registered.

## Current interaction evidence

- USER-IN source/client send time: UNKNOWN / not exposed to this assistant.
- USER-IN assistant-side capture time: `2026-12-06T21:24:39+03:30` / `2026-12-06T17:54:39Z`.
- Source: independent offset-aware current-time service queried during this assistant execution; precision one second.
- ASSISTANT-OUT generation time: to be separately captured and appended before final response delivery.
- Raw complete IN and OUT: private RAHM/Copy2 ledger only; public/reference mirrors contain no raw owner text.

## PL execution and acceptance

PL task: `PL-INTAKE-20261206-001-INOUT-TIMESTAMP` — OPEN / RUNNING.

1. Preserve raw USER-IN and ASSISTANT-OUT as distinct private RAHM/Copy2 files.
2. Give each a distinct event ID and independently captured timestamp.
3. Bind both to the same goal_id, interaction_id, parent link and existing Connection ID.
4. Commit the sanitized event/time/policy/0.0 pointer under the Mother proposal branch and synchronize matching sanitized addenda to MASTER, Copy2 and Copy3/Lab.
5. Obtain exact commit SHA and file blob SHA from each destination.
6. Independently fetch each file and compare the read-back content.
7. Record each destination result separately. Do not mark the task complete until the evidence gates pass.

## Failure-safe behavior

- Missing original client time is not a reason to omit the event: use the assistant/PL capture time and clearly retain the original time as UNKNOWN.
- Missing durable storage is not a reason to omit the event: retain a timestamped `CAPTURED-IN-SESSION / DURABLE-WRITE-PENDING` record in the existing PL task and expose the exact missing destination.
- A write failure, unavailable connector, missing ACK, missing read-back or content mismatch leaves the item OPEN / BLOCKED; it cannot be described as complete.
- Retries use the same event and idempotency identity; they may not silently duplicate, overwrite or discard the record.
- Each next user interaction during this task is a separate IN/OUT pair linked to this same goal until the owner closes or changes it.

## Runtime proof boundary

This repository action can register architecture, private evidence and proposal commits. It cannot itself attach a live producer to ChatGPT or guarantee that future messages are automatically intercepted. The currently inspected Mother adapter is not connected to this assistant runtime; its GitHub repository write path remains unimplemented; the direct legacy worker is disabled. A genuinely automatic future path requires an owner-controlled supported integration/host producer, private RAHM destination, authentication, durable queue, retry/idempotency, exact per-event receipts and fresh-session restart/read-back tests. Until those runtime gates pass, do not claim universal live automatic capture.

State: architecture and per-event registration proposal OPEN until all destination read-backs and runtime acceptance are completed. No direct write to protected main, no merge, no GPR activation and no host admission are implied.
