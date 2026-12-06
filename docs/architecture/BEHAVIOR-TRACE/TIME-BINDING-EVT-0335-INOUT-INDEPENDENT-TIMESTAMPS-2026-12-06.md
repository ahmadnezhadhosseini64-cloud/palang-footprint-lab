# TIME-BINDING-EVT-0335 — separate independent timestamps for owner IN and assistant OUT

- Event: `EVT-0335`
- Goal ID: `PALANG-GOAL-INTERACTION-TIMESTAMP-20261206-001`
- Interaction ID: `PALANG-INTERACTION-20261206-001`
- USER-IN event ID: `PALANG-USER-IN-20261206-001`
- ASSISTANT-OUT event ID: `PALANG-ASSISTANT-OUT-20261206-001`
- Parent: `POINT-0/GOLDEN → CURRENT-145 → sole NEXT-051 → existing GPR → PALANG-0.0-ARCHITECTURE-MATURITY-20261206-001`
- Existing Connection ID: `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`

## USER-IN time binding

- Original owner/client-send timestamp: UNKNOWN / not exposed by the current chat interface to the assistant.
- Assistant/PL capture timestamp: `2026-12-06T21:24:39+03:30`.
- UTC equivalent: `2026-12-06T17:54:39Z`.
- Source: independent offset-aware current-time service queried during this assistant execution.
- Precision: one second.
- Meaning: assistant-side capture/processing time for the owner IN; not an asserted client-send timestamp.

## ASSISTANT-OUT time binding

- Assistant generation/capture timestamp: PENDING — must be queried independently after repository write/read-back and before final response delivery.
- UTC equivalent: PENDING.
- Source: independent offset-aware current-time service at the time of output generation.
- Delivery/render acknowledgement timestamp: UNKNOWN / not returned by the host.
- The OUT timestamp must be independent from the IN timestamp; never copy or reuse the IN value.

## Repository time bindings

- MAIN PL Issue #218 comment ID: `7462051560`; exact connector read-back succeeded. Its normalized comment payload did not expose `created_at`; do not infer it from the capture time.
- Mother, MASTER, RAHM/Copy2 and Copy3 commit timestamps and per-file read-back timestamps are separate fields; use only returned provider metadata or independently queried times.
- GitHub registration time is not the original user message time and does not replace the assistant/PL capture/generation time.

## Standing rule

Every IN and every OUT must have a distinct event ID and a non-empty event capture/generation timestamp. If the original message timestamp cannot be read, use the assistant/PL clock as the fallback capture time, declare the source and precision, and preserve the original source-time field as UNKNOWN. Never leave time blank and never fabricate an original message time.
