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
