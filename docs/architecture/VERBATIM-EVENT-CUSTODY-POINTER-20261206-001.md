# Copy3 Lab — Public-Safe Verbatim Event Custody Policy

- Policy ID: `PALANG-VERBATIM-CUSTODY-20261206-001`
- Governing root label: `POINT-0/GOLDEN`
- State: public-safe policy pointer only; not a runtime or promotion grant

## Contribution boundary

Any approved lab contribution must preserve the following design:

- Each IN and OUT is an independent event; no required one-to-one pairing.
- One IN may be related to multiple future OUT events.
- One OUT may be related to multiple earlier IN events.
- An IN without an OUT remains open and recoverable.
- Each event has complete text in its authorized private custody lane, its own event ID and SHA-256, and an independent capture timestamp.
- The capture timestamp is the recorder's own UTC time; a Tehran display is derived from the same instant. Original source-send time may be `UNKNOWN` and must never be invented.
- Immutable references are never edited. All experiments and corrections use separately versioned working copies.

## Lab privacy and authority

Copy3 is a public, sanitized laboratory. Do not add raw user/assistant conversations, private reference contents, private ledger receipts, access tokens, secrets, or links that expose private evidence paths.

A Lab PR is a proposal only. It cannot change MAIN, RAHM or MASTER, approve a reference replacement, or turn GPR ON. Owner authorization and the existing promotion process remain mandatory.

No new root, queue, ledger or connection is created by this policy pointer.
