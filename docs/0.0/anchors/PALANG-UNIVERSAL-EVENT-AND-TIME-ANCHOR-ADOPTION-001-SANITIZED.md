# Sanitized universal event and independent-time contract

- Contract: PALANG-UNIVERSAL-EVENT-AND-TIME-ANCHOR-ADOPTION-001.
- Role: public synthetic conformance documentation only.
- Canonical root remains the Mother-owned POINT-0/GOLDEN lineage.
- LAB does not own private source data, private event ledgers or production authority.

## Stable IDs and versions

Each project keeps its own stable event identity and fixed current pointer. A continuous interaction stream keeps the same event number; every subsequent source, output, independent time binding, receipt, correction, root snapshot or sync record receives an immutable decimal-string revision. The suffix has at least 14 digits and expands without a configured maximum length.

INPUT and OUTPUT are separate source records. Every independent timestamp is a TIME_BINDING record attached to its exact parent version. UTC is authoritative and local time is derived from the same instant. An unknown device timestamp is never guessed.

## Source and receipt rules

Each source artifact is preserved verbatim and independently hashed. Metadata is stored separately. Corrections add a new version and never overwrite their source. A project has one canonical full-fidelity ledger; timestamps and receipts are rows in that ledger, not parallel ledgers.

The stable current pointer never changes identity or path. It advances only after the terminal RECEIPT is independently fetched and verified against source artifacts, their mirrors and the single canonical project ledger. After a disconnect, resume from that pointer and its confirmed receipt, not from chat summaries.

## Cross-project isolation

This is a common record model, not a shared cross-project source pool. Each project keeps its own anchor, ledger and source custody. Raw source material is not copied into LAB. Only synthetic tests and sanitized architecture references are allowed here.

## New-host boundary

A public synthetic model can test code and state transitions. It does not prove a persistent Host-2 service, private Runner/Worker, GPR, delivery, receiver ACK or owner ACK. A new host remains NOT ADMITTED / NOT ACTIVE until its own exact tests and owner authorization are present.
