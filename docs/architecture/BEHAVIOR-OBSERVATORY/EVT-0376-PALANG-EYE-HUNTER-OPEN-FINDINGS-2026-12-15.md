# EVT-0376 — Sanitized Palang Eye/Hunter Audit Findings — 2026-12-15

- Event: `EVT-0376`
- Parent: `EVT-0375`
- Finding set: `PALANG-EYE-HUNTER-INTEGRITY-FINDING-20261215-001`
- Time binding: [TIME-BINDING-EVT-0376](../../architecture/BEHAVIOR-TRACE/TIME-BINDING-EVT-0376-PALANG-EYE-HUNTER-OPEN-FINDINGS-2026-12-15.md)
- Private source ledger: RAHM PR #3 VerbatimCustody. LAB holds no raw source text.
- Scan scope: 563 comments; 16 immutable references; 6 INPUT and 10 OUTPUT; 16 unique event IDs.
- Audit capture: `2026-12-15T10:24:29Z` / `2026-12-15T13:54:29+03:30`.
- Private finding receipt: [PR #3 comment 7731609267](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint/pull/3#issuecomment-7731609267).

## Open findings

1. `PALANG-EYE-OPEN-IN-OWNER-POINT0-FOUR-REPO-20261206-001` — one historical owner INPUT has no linked immutable OUTPUT in the scanned set. Exact source payload SHA-256: `f3badd91cf8200d41cec29a867837a76061bfe35f35389b8332c1dc32bdc7375`. Status OPEN; no raw message is copied here.
2. `PALANG-EYE-OUTPUT-PAYLOAD-SHA-MISMATCH-20261206-001` — one historical OUTPUT has a stored SHA-256 different from the recomputed digest. Stored `ce28aa0cb89552415a83278b0c560bb941f67a56617a84e6c6f5cbc14217a6f1`; recomputed `9edcf6d733c83862003f9d45c158e67a58950d019f2f4b8434b27e66580d58a5`; 1004 UTF-8 bytes. Status OPEN; the original event is unchanged.

Other structural checks: no malformed records, duplicate event IDs, missing/non-INPUT references, cross-scope references or sequence errors in the 16-record set.

This is an on-demand scan record, not proof of a continuous daemon or universal message-capture hook. A/B/C invocations must inspect OPEN findings and resume only evidence-supported missing deltas. Public LAB does not contain the raw owner input or assistant output.
