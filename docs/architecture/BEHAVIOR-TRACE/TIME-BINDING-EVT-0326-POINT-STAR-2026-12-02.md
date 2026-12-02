# TIME-BINDING-EVT-0326 — POINT-STAR reversible-step intake

- Event: [EVT-0326](EVT-0326-OWNER-POINT-STAR-REVERSIBLE-STEP-2026-12-02.md)
- Point ID: `PALANG-POINT-STAR-20261202-001`
- Parent: `POINT-0/GOLDEN → CURRENT-145 → NEXT-051 → existing GPR`
- Shared Connection ID: `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`
- Time source: current-time service read during this execution
- Assistant-side capture (Tehran offset): `2026-12-02T10:31:49+03:30`
- Same instant in canonical UTC: `2026-12-02T07:01:49Z`
- Exact client-send timestamp: NOT EXPOSED; do not infer it from capture time.
- Precision: seconds as returned by the time source.

## Existing 24-hour observation cycle

- Active cycle origin, as corrected by owner in EVT-0322: `2026-12-02T03:24:43+03:30` = `2026-12-01T23:54:43Z`.
- Elapsed from cycle origin to this capture: `07:07:06`.
- Remaining to next boundary at capture: `16:52:54`.
- Next boundary: `2026-12-03T03:24:43+03:30` = `2026-12-02T23:54:43Z`.
- The historical architecture birth anchor and EVT-0322 cycle-zero correction remain distinct. This binding does not reset or replace either.
- Time is metadata and an event-ordering aid on the existing root/connection; it never creates another root, point family, queue, or bridge.

## Temporal validity rule

UTC is canonical. Asia/Tehran is derived from the exact same instant. Any timestamp without a known source, offset, or exact event is marked UNKNOWN/NOT_CAPTURED, not guessed. A time anchor proves the capture observation, not the exact client-send time or that an automated scheduler ran.
