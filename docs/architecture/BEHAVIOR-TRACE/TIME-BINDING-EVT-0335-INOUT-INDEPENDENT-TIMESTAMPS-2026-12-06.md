# TIME-BINDING-EVT-0335 — separate independent timestamps for owner IN and assistant OUT

- Event: `EVT-0335`
- Goal ID: `PALANG-GOAL-INTERACTION-TIMESTAMP-20261206-001`
- Interaction ID: `PALANG-INTERACTION-20261206-001`
- USER-IN event ID: `PALANG-USER-IN-20261206-001`
- ASSISTANT-OUT event ID: `PALANG-ASSISTANT-OUT-20261206-001`
- Existing Connection ID: `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`
- Parent: `POINT-0/GOLDEN → CURRENT-145 → sole NEXT-051 → existing GPR`

## USER-IN

- Original owner/client-send timestamp: UNKNOWN / not exposed by the current chat interface.
- Assistant/PL capture timestamp: `2026-12-06T21:24:39+03:30`.
- UTC: `2026-12-06T17:54:39Z`.
- Source: independent offset-aware current-time service queried during this assistant execution.
- Precision: one second.
- Meaning: assistant-side capture time, not the original client-send time.

## ASSISTANT-OUT

- Assistant generation/capture timestamp: `2026-12-06T21:36:21+03:30`.
- UTC: `2026-12-06T18:06:21Z`.
- Source: independent offset-aware current-time service queried during this assistant execution.
- Precision: one second.
- Delivery/render acknowledgement: UNKNOWN / not returned by the host.

## Private RAHM evidence and read-back

- Complete USER-IN and ASSISTANT-OUT payloads are stored in separate private RAHM files; sanitized mirrors do not expose raw text.
- Both private payload files were independently fetched after write and their event IDs, timestamp values and expected verbatim text markers matched.
- Read-back capture: `2026-12-06T21:37:35+03:30` / `2026-12-06T18:07:35Z`.
- The private ledger contains the exact commit and blob SHA receipts. This public/reference binding omits raw text and private payload contents.

## Time separation rule

Original message time, assistant capture/generation time, repository receive time, Git commit time, read-back time and delivery/render ACK are independent fields. Never reuse or relabel one as another. Every IN and every OUT must have a non-empty capture/generation time; missing original source time remains UNKNOWN.
