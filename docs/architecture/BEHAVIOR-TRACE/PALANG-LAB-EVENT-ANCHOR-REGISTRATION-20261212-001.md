# PALANG-LAB-EVENT-ANCHOR-REGISTRATION-20261212-001

- Event ID: `PALANG-LAB-EVENT-ANCHOR-REGISTRATION-20261212-001`
- Record kind: `ANCHOR_REGISTRATION`
- Repository role: LAB
- Repository: `ahmadnezhadhosseini64-cloud/palang-footprint-lab`
- Branch: `pl/verbatim-event-custody-20261206-001`
- Parent root anchor: `PALANG-ROOT-COMMON-OWNER-PL-BIRTH-20261202-001`
- Canonical root: `POINT-0/GOLDEN`
- Current point: `CURRENT-145`
- Sole queue: `NEXT-051`
- Existing Connection ID: `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`
- Independent registration time UTC: `2026-12-12T10:38:54.209Z`
- Independent Tehran time: `2026-12-12T14:08:54.209+03:30`
- Time source: repository-registration execution clock; this is not the original client-send time.
- Status: `REGISTERED_IN_CANDIDATE_BRANCH / PENDING_MERGE_AND_MAIN_READBACK`

## Binding rule registered in this repository

1. Every individual user IN, assistant OUT, receipt, acknowledgement, correction and repository registration is a separate immutable event.
2. Every event has its own globally unique `event_id`, its own event time, explicit record kind, content or durable reference, content SHA-256, parent-event link, repository/branch/source SHA, write receipt and independent read-back result.
3. IN and OUT share their `interaction_id`, `goal_id` and existing Connection ID where they belong to the same interaction, but they never share one timestamp or one event ID.
4. UTC is canonical. The Tehran display is derived from that same instant using `Asia/Tehran`. Every record stores both values and the timezone/source/precision.
5. Original source-message time, runtime ingress capture, assistant egress/generation, repository receive, Git commit, independent read-back, transport send, receiver ACK and owner ACK are distinct fields and timestamps. One must never be relabelled as another.
6. If the original client time is unavailable, record `source_message_time_status=NOT_EXPOSED` and keep the independent runtime capture time mandatory. Never invent a source timestamp.
7. Records are append-only. A correction is a new event linked to the source event; no historical IN/OUT is edited, replaced, combined or silently deleted.
8. An event is not `REGISTERED / READ-BACK VERIFIED` until the durable write is complete, the exact content digest matches, and a separate fetch/read-back succeeds.
9. Per-repository mirrors receive their own local registration event ID and time. They point to the source event but do not copy its timestamp as their own.
10. Private RAHM retains verbatim owner IN/assistant OUT. Mother and MASTER carry governed references/pointers; public LAB carries only sanitized rules and synthetic fixtures.

## Role boundary

LAB/Copy3 is a public synthetic-only lane. It must not store raw owner/assistant text, private event payloads, private comments, credentials, or live owner/task/compensation identifiers. Synthetic fixtures only.

## Truth boundary

This registration records the rule and its repository-local anchor only. It does not claim that a live ChatGPT ingress/egress adapter, automatic capture, external delivery, receiver ACK, owner ACK, or GPR is operational. Those require separate runtime evidence and read-back.
