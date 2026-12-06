# TIME-BINDING-EVT-0335 — independent IN and OUT timestamps

- Event: `EVT-0335`
- Goal: `PALANG-GOAL-INTERACTION-TIMESTAMP-20261206-001`
- Interaction: `PALANG-INTERACTION-20261206-001`
- 0.0 point: `PALANG-0.0-INDEPENDENT-INOUT-TIMESTAMP-20261206-001`
- Parent: `POINT-0/GOLDEN → CURRENT-145 → sole NEXT-051 → existing GPR`
- Existing Connection ID: `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`

## USER-IN

- Original client-send timestamp: UNKNOWN / not exposed.
- Assistant/PL capture: `2026-12-06T21:24:39+03:30`.
- UTC: `2026-12-06T17:54:39Z`.
- Source: independent offset-aware current-time service queried during this assistant execution.
- Precision: 1 second.
- Meaning: assistant-side capture time, not the original client-send time.

## ASSISTANT-OUT

- Generation/capture timestamp: PENDING independent time-source query before final delivery.
- Delivery/render ACK: UNKNOWN until a verifiable host ACK is returned.
- OUT timestamp must be sampled independently; never copy the IN timestamp.

## Repository operations

- MAIN PL Issue #218 comment ID `7462051560` was created and fetched back; connector did not expose a created_at timestamp. Its time is therefore not inferred from the capture time.
- Commit and per-file read-back times are separate records and must come from actual provider metadata/read operations.
- Original message time, assistant capture time, repository commit time and read-back time are distinct.
