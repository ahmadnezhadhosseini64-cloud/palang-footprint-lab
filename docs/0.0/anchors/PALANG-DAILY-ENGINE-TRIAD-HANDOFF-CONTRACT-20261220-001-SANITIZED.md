# Sanitized public model — daily phase handoff

This file is a public synthetic-only companion to the private A/B/C handoff contract. It intentionally excludes private repository identifiers, automation IDs, owner payloads, private ledger rows, credentials, and production authority.

## Model
- A target: 00:01 Asia/Tehran; produces same-day OUTPUT + RECEIPT after recovering prior C and open obligations.
- B target: 06:00; consumes only same-day A OUTPUT + RECEIPT; otherwise HOLD / STALE.
- C target: 22:59; consumes only same-day B OUTPUT + RECEIPT; otherwise HOLD / STALE and hands the unresolved item to next-day A.
- Recurring order: C → A → B → C. Times are target windows, not execution guarantees.
- A configured automation or scheduled invocation is not proof of execution, output, receipt, ledger append, delivery, or ACK.
- Duplicate/replayed runs must be idempotent and must not invent compensation identifiers.
- Public CI can validate this synthetic state machine only; it cannot establish private execution, private Runner/CI, delivery, receiver ACK, owner ACK, or GPR.

## Acceptance properties to test
1. B rejects missing, stale, malformed, or prior-date A artifacts.
2. C rejects missing, stale, malformed, or prior-date B artifacts.
3. HOLD propagates to the next A without losing the open obligation.
4. A/B/C preserve a single obligation identity and never create a parallel queue.
5. A phase is not accepted until both OUTPUT and RECEIPT are present and read back.
6. Replayed phases are idempotent.

Status: sanitized contract mirror only; no production activation is implied.


## Sanitized P0 projection-gate contract update — 2026-12-20

Independent date pointer: [PALANG-DATE-ANCHOR-20261220-ASIA-TEHRAN-SANITIZED](PALANG-DATE-ANCHOR-20261220-ASIA-TEHRAN-SANITIZED.md). Capture: 2026-12-20T07:20:42.080Z / 10:50:42.080+03:30.

The synthetic contract now requires:
1. Preserve duplicate JSONL event-ID rows and physical line numbers.
2. Preserve malformed/non-object row diagnostics; any such diagnostic blocks projection.
3. Centralize identity conflicts, unhashable data, digest integrity, sequence gaps and ambiguous parentage in one fail-closed gate.
4. Evaluate the shared gate before all projections and pass the same result to every consumer.
5. Keep exact duplicate payload identities idempotent; require explicit lineage for distinct receipt hashes.

Private implementation and runner outcomes are not copied into this public repository. Public synthetic tests can validate only this model, not private RAHM execution or production delivery. This is a sanitized contract update; it does not imply a private test PASS, merge, live activation, delivery, ACK or GPR enablement.


## Sanitized regression-contract expansion — 2026-12-20

See [the sanitized independent date anchor](PALANG-DATE-ANCHOR-20261220-ASIA-TEHRAN-SANITIZED.md). Synthetic acceptance now requires exact duplicate rows to be idempotent only when the entire envelope matches; divergent duplicate envelopes to block; A/B/C parent links to be exact and correctly ordered; malformed JSONL lines to retain raw-line diagnostics; blocked input to return HOLD/BLOCKED without invoking any projection; and canonical UTF-8 byte counts to be checked.

This remains a public synthetic contract only. It does not expose private code, owner payloads, private ledger rows, internal run IDs, credentials or production authority. It does not prove private test execution, delivery, ACK or GPR.
