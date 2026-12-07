# Palang OUT Delivery State Machine — Public Sanitized Contract

- Contract ID: PALANG-OUT-DELIVERY-STATE-MACHINE-20261207-001
- Version: 1
- Existing root: POINT-0/GOLDEN
- Existing queue: NEXT-051 (sole queue)
- Existing Connection ID: PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001
- Status: foundational architecture contract; public Lab has no private payload or promotion authority

## Required sequence

IN independent capture + exact read-back
→ goal resolution
→ processing and action
→ complete OUT composition
→ independent OUT capture
→ exact payload hash verification
→ immutable-reference read-back
→ SEALED / awaiting transport
→ real transport receipt
→ later user ACK when observable.

This sequence separates producing an answer, storing the exact answer, handing it to a transport, and proving that the user acknowledged receipt. No state implies a later state.

## Execution and custody

- Every IN and every OUT is an independent immutable event with a unique ID, exact text, SHA-256, independent capture time, and UTC/Tehran values derived from the same instant.
- Original platform send time is recorded only when the host exposes it. Otherwise it remains NOT_EXPOSED / UNKNOWN; capture time must never be substituted.
- Each OUT names one or more existing prior IN event IDs. An IN may have zero or many later OUT events; a one-to-one pairing is not assumed.
- Corrections are append-only. A working copy is separate from the immutable reference.
- Read-back verifies exact text, digest, event identity, goal/thread lineage, time pair, contract ID/version, root, queue and Connection ID.
- Any failed check stops the affected transition, preserves prior evidence, and exposes the failure state. No silent fallback.

## Delivery and acknowledgment

- SEALED means the exact OUT has been stored, hashed and independently read back. It does not mean SENT.
- SEND / RETRY require a structured receipt from the real host transport adapter, bound to the exact OUT event ID and payload digest, with an accepted timestamp and adapter evidence.
- A ledger write, CI result, test fixture, synthetic transport or non-empty string is not a real transport receipt.
- Without the real adapter and its verifier, SEND / RETRY remain blocked and the state stays SEALED / AWAITING_TRANSPORT.
- DELIVERY_UNKNOWN is unresolved. A retry is permitted only through the real adapter with a new receipt bound to the same exact OUT.
- USER_ACKNOWLEDGED requires a later explicit user-side event linked to the exact OUT. A transport receipt does not prove that the user saw or understood the message.
- Owner acceptance is separate from receipt ACK.

## Contract lock and recovery

All four repository roles must use this same contract ID, version, root, sole queue and existing Connection ID. Runtime guards validate these values on append and read-back. Unknown or mismatched schema/contract/root/queue/connection values fail closed. Historical records remain preserved but cannot be treated as new delivery proof unless missing evidence is supplied by a new append-only event.

## Four-repository roles

- MAIN / Mother: canonical owner-facing anchor and final owner authority.
- MASTER: sanitized architecture mirror of the same contract.
- Copy2 / RAHM: private custody, working copies, runtime, receipts and full-fidelity evidence.
- Copy3 / Lab: public policy mirror and synthetic portable regression only. It receives no raw owner IN/OUT payloads, private comments, credentials, or promotion authority.

## Public Lab test boundary

The portable regression suite verifies selected core source blobs against the recorded private-candidate blob IDs, compiles the source snapshot, and runs tests against synthetic in-memory persistence. This is code/test evidence only. It is not proof of a private runner, live ChatGPT-app transport, user-visible delivery, real receiver ACK, or live GPR.

GPR remains OFF until a real transport adapter, destination receipt, retry/restart recovery and user-visible end-to-end ACK have each been separately proven.

This document does not create a new project root, queue, Goal lineage, ledger, bridge, repository, or Connection ID.
