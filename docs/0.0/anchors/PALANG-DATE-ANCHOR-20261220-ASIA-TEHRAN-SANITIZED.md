# Public Synthetic Date Anchor — 2026-12-20 / Asia-Tehran

- Sanitized date-anchor ID: PALANG-DATE-ANCHOR-20261220-ASIA-TEHRAN
- Parent return point: PALANG-GOLDEN-BLOOM-RETURN-DOCK-20261216-001
- Existing chain: POINT-0/GOLDEN → CURRENT-145 → NEXT-051 → POINT-ESKAN → 0.0
- Stable event stream identity remains EVT-0398.
- Capture UTC: 2026-12-20T07:20:42.080Z
- Capture Asia/Tehran: 2026-12-20T10:50:42.080+03:30
- This runtime capture is not an owner-device send timestamp and is not an event-ledger TIME_BINDING record.

## Synthetic-only architecture findings

- Preserve duplicate JSONL event-ID rows and physical source-line numbers; do not make parser-level duplicate decisions.
- Retain parse diagnostics for malformed/non-object rows and fail closed before any projection.
- The common gate must include identity conflict, unhashable data, digest mismatch, sequence gaps, ambiguous parentage and parse errors.
- Exact duplicate payload identities may be idempotent; distinct receipt hashes require explicit lineage.
- Run one shared gate before all projections and pass its result to every consumer.
- Tests must prove that blocked inputs stop all downstream consumers.

This is a public synthetic contract only. No private code, owner payloads, private ledger rows, repository credentials, private runner evidence or production authority are included.

Status: synthetic architecture mirror; private P0 execution remains unverified; this file does not imply live activation.


## Sanitized private-runner boundary note — 2026-12-20

- Independent capture UTC: 2026-12-20T07:22:41.571Z / Asia-Tehran 10:52:41.571+03:30.
- Private CI jobs produced no executable-step evidence; logs/artifacts were unavailable. This is intentionally not exposed with private run IDs.
- This public synthetic repository does not diagnose private runner allocation, billing, account limits, or private code-test outcomes.
- The private cause remains UNKNOWN; public synthetic runner evidence is not private execution evidence.


## Public follow-up custody

The synthetic model update is noted in this PR's discussion. PR #118 remains the sole LAB review path for this child mirror; no separate public queue or root is created.


## Sanitized synthetic handoff test expansion — 2026-12-20

Independent capture: 2026-12-20T07:29:45.283Z / Asia-Tehran 2026-12-20T10:59:45.283+03:30.

The public synthetic A/B/C contract is expanded to cover:
- exact duplicate rows are idempotent only when the complete envelope matches;
- same event ID with divergent envelope metadata blocks;
- A/B/C INPUT → OUTPUT → RECEIPT parent links must be exact and prior;
- malformed/non-object JSONL lines retain physical line, reason and raw-line diagnostics;
- the shared gate returns explicit HOLD/BLOCKED reasons and invokes no projection consumer when denied;
- canonical UTF-8 byte count uses `payload_utf8_bytes`, with only a consistent legacy alias accepted.

The private implementation is not copied into LAB. Private CI failures are not reproduced here and public synthetic CI does not prove private execution. This remains a sanitized model contract, not production activation or a private test PASS.
