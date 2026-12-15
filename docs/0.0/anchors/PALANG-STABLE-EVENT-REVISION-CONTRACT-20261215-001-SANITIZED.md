# Stable Event ID / Unbounded Revision Contract — Public Synthetic Mirror

- Contract ID: PALANG-STABLE-EVENT-REVISION-CONTRACT-001
- Scope: public, synthetic-only reference model for the existing POINT-0/GOLDEN → CURRENT-145 → sole NEXT-051 lineage.
- Canonical owner source: Mother / MAIN.
- Full-fidelity ledger and execution custody: private RAHM.
- MASTER: private sanitized architecture mirror.
- LAB: public synthetic contract and tests only.
- This document contains no real owner message, private ledger row, credential, token, or production adapter.

## 1. Stable identity, changing revision

A logical event slot has one stable event ID, for example `EVT-0001`. Its immutable revisions use the same event number with a decimal string suffix:

- `EVT-0001.00000000000001`
- `EVT-0001.00000000000002`
- `EVT-0001.00000000000003`
- ... without a configured maximum length.

The stable event number does not advance to EVT-0002 for each continuation. The decimal suffix is the changing revision. The suffix is a string, never a floating-point or fixed-width machine integer. It is at least 14 digits, zero-padded on the left while shorter than 14 digits, and expands by one digit on rollover. Decimal carry is performed character-by-character.

## 2. Version record contract

Every revision is a separate immutable record and carries:

- stable_event_id, version_id, event_id (= version_id), interaction_id and record_kind;
- exact source payload or an explicit payload reference, payload SHA-256 and UTF-8 byte count;
- parent version, timestamp basis, UTC instant and Tehran equivalent derived from that same instant;
- source artifact path and blob SHA, read-back state, correction/related-version links and status.

Supported record kinds include INPUT, OUTPUT, TIME_BINDING, RECEIPT, CORRECTION, ROOT_SNAPSHOT, SYNC and ACK. INPUT and OUTPUT remain separate. A receipt is not an owner ACK. A correction never edits its predecessor.

Within one stable event, versions must be unique, consecutive, gap-free and parent-linked to the previous version. Concurrent writers must re-fetch the canonical pointer and ledger after a conflict; they must never reuse a version that may already have been allocated.

## 3. Fixed current pointer

One stable pointer path is retained for the lifetime of the event slot. Its identity does not change; its content is updated as append-only revisions are committed. It exposes:

- stable event ID and current confirmed version;
- last independently read-back RECEIPT version and source path;
- canonical RAHM ledger path, blob SHA and record count;
- current temporal-root snapshot and Mother reference-index location;
- pending version, pending action, exact blocker and retry trigger, when a version is incomplete;
- recovery order and role-safe mirror locations.

The pointer may mark a pending version, but the confirmed cursor advances only to a RECEIPT that has been independently fetched and verified against the source, paired mirrors and canonical ledger. Failed or incomplete attempts remain visible; they never replace the last valid receipt.

## 4. One ledger, four repository roles

- Mother / MAIN: canonical owner-facing root, full owner IN/OUT references, current pointer and final authority.
- RAHM / Copy2: the one private full-fidelity JSONL event ledger, source payload custody, exact version artifacts, execution evidence and recovery.
- MASTER: private sanitized policy/reference mirror only; no raw owner payload or private ledger rows.
- LAB / Copy3: public synthetic-only implementation and regression tests; no raw owner IN/OUT, private ledger, credentials or production adapter.

This contract creates no new queue, task, scheduler, event ledger or authority route. It remains attached to POINT-0/GOLDEN → CURRENT-145 → NEXT-051 → POINT-ESKAN → 0.0 and the existing shared connection.

## 5. Interruption and recovery

After a disconnect, resume from the fixed pointer's last confirmed receipt, then fetch the corresponding immutable revision and canonical RAHM ledger row. Do not reconstruct from chat history or the newest unreceipted output. If a partial write exists, preserve its exact status and retry trigger, allocate the next version only after re-fetching the ledger, and continue under the same stable event ID. The current pointer and ledger are independently re-read before the result is declared closed.

## 6. Host admission boundary

This is a preparation contract, not evidence that a new host has been admitted or activated. A future host receives only the sanitized contract and approved, read-only pointer surface. It receives no Mother/RAHM write credentials, raw owner payload, private JSONL, secrets, or promotion authority.

Admission requires owner authorization plus exact-source tests for: stable-ID continuity; arbitrarily long decimal rollover; no duplicate, skipped or reordered versions; exact parent linkage; source SHA and payload fidelity; UTC/Tehran same-instant binding; stale-pointer rejection; interrupted-write recovery; clean-start extraction; cross-repository role isolation; and explicit owner approval. Passing public synthetic CI does not prove a live host, GPR transfer, receiver ACK, owner-device delivery or production activation.

## 7. Public synthetic proof

The public test suite exercises legacy event compatibility, fixed stable event identity, string-based unbounded revision increment, rollover beyond 14 digits, a 160-digit revision, gap/parent rejection, and fail-closed current-pointer advancement. These tests are contract evidence only; private RAHM execution and host admission remain independently gated.
