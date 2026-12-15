# PALANG Verbatim Interaction Custody and Recovery Rule — v1.0.0

- Stable ID: `PALANG-VERBATIM-INTERACTION-IMMUTABLE-CUSTODY-AND-RECOVERY-RULE-2026-12-15-001`
- Version: `1.0.0`
- Parent: `POINT-0/GOLDEN → CURRENT-145 → sole NEXT-051 → POINT-ESKAN`
- Root charter: `PALANG-ROOT-COMMON-OWNER-PL-BIRTH-20261202-001`
- Common four-repository role/lineage companion: `PALANG-COMMON-ROOT-RECONCILIATION-20261212-001`
- Shared Connection ID: `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`
- Owner / final authority: احمد نژادحسینی
- PL role: technical execution, custody, recovery and continuity; not the owner or final authority.
- Classification: common child contract; not a new root, queue, task, connection, ledger or host.

## 1. Purpose

Every owner interaction that is acted upon must remain recoverable after a client disconnect, network interruption, context switch or incomplete assistant response. Exact source messages are retained before interpretation. The system must never silently discard partial work, fabricate an absent response, or rewrite an earlier source event to make history appear complete.

## 2. Four-repository roles

- LAB / Copy3 is public: it may hold only sanitized policy, metadata, source hashes, synthetic fixtures and test evidence. It must never receive raw owner messages, private assistant payloads, private event JSONL, credentials or private tokens.
- RAHM / Copy2 is private: it is the full-fidelity event ledger, implementation, phase state, exact INPUT/OUTPUT payload custody, receipt and recovery source of truth.
- MASTER is private: it stores the reusable architecture/policy reference and private owner-authorized exact references; it is not the dynamic execution ledger.
- Mother is private: it is the canonical owner-facing root, 0.0 point index, living behavior index, final recovery pointer and cross-repository integration record.

Information route: sanitized LAB proposal → private RAHM/PL triage and implementation → private MASTER reference → Mother root/index. Full owner payloads stay private. The common-root file at the same path remains byte-identical across all four mains; this policy is a child and does not rewrite it.

## 3. Exact INPUT and OUTPUT custody

For every captured interaction, preserve two separate exact source events:

1. INPUT — the full owner-provided text exactly as received by the assistant runtime, including punctuation, whitespace, line breaks and any text the owner quoted.
2. OUTPUT — the full assistant response actually produced for that interaction, as delivered or as an explicitly labeled partial response. Never replace a partial response with a later summary.

Each record must have its own:
- Unique event ID and shared interaction ID.
- Record kind INPUT or OUTPUT.
- Exact payload text, unchanged.
- SHA-256 over UTF-8 bytes and exact UTF-8 byte count.
- Independent UTC processing/capture timestamp; Asia/Tehran is derived from that same instant.
- Parent event ID, source path/blob identity, goal/task/connection/phase identity where applicable.
- Append-only durable location in the existing private RAHM event stream.

The owner's actual client-send time is recorded only when the source provides it. If it is unavailable, state NOT_EXPOSED / UNKNOWN; do not substitute the repository commit time or assistant processing time.

## 4. Independent receipt and read-back

After INPUT and OUTPUT writes:
- Fetch the records again from the destination.
- Verify exact payload equality, IDs, event kinds, order, parents, timestamps, SHA-256 and byte counts.
- Append a third independent RECEIPT with its own UTC/Tehran capture and parent = exact OUTPUT.
- Fetch the stream once more and verify the INPUT → OUTPUT → RECEIPT triplet occurs exactly once and RECEIPT is the final appended record.

WRITE, READ-BACK, MATCH and VERIFIED are distinct states. A successful write or commit alone is not proof of read-back.

## 5. Interruption and incomplete-work protocol

If a network/client interruption occurs after INPUT but before OUTPUT:
- Preserve the exact INPUT.
- Mark the interaction `IN_ONLY / OUT_PENDING` and the mission `INTERRUPTED / OPEN`.
- Record the exact last successful event/receipt pointer and the known blocker. Do not invent the missing OUTPUT.
- Keep an open behavior finding for Palang Eye/Hunter review.
- At the next connection, read the latest valid RAHM receipt first. Continue only the missing delta. If the original assistant response exists verbatim and is available, append that exact response; if it does not exist, append a new explicit recovery OUTPUT saying the earlier turn was interrupted and continue from the source INPUT. Never rewrite the original INPUT.

If OUTPUT exists but receipt/read-back is missing, mark `OUTPUT_REGISTERED / RECEIPT_PENDING`; fetch and finish the receipt step. A later correction or revised answer is a new linked event/version, never an overwrite.

## 6. Palang Eye and Palang Hunter boundary

- Palang Eye checks recorded chain integrity, hash/byte consistency, duplicate IDs, missing parents, time-pair consistency, missing OUT/RECEIPT states and stale cross-repository pointers.
- Palang Hunter creates evidence-linked OPEN findings for missing/contradictory/partial records. A finding is not an inferred psychological diagnosis; it remains an observable evidence issue until reviewed.
- A scheduled/on-demand run can inspect available repository records. Do not claim a continuously running daemon, universal native ChatGPT capture hook, client-render ACK, or background monitoring unless a real deployed adapter and independent execution evidence prove it.

## 7. New-session and reconnection recovery

At every new interaction continuation or reconnection:
1. Read the latest `main` head and the common-root companion from all four repositories.
2. Confirm the shared root/role map and the latest child 0.0 point/time binding.
3. Read the latest RAHM canonical JSONL RECEIPT and verify its parent chain and exact record hashes.
4. Read Mother and MASTER navigation pointers and LAB's sanitized matching metadata; do not mistake mirrors for the full-fidelity ledger.
5. Scan for OPEN / IN_ONLY / OUT_PENDING / RECEIPT_PENDING / INTERRUPTED findings before starting new work.
6. Resume the latest unfinished task under the existing NEXT-051; do not create a parallel queue or mission.

The latest verified time-bound point is the recovery cursor; older points remain linked historical evidence, not competitors.

## 8. Library task-engine binding

The Library is a distinct persistence destination, not a GitHub repository. Its engine packages and event/reference documents must be read, written and read back independently. The Copy2 Core and Copy3 Host profiles remain distinct. A Library package test does not prove a live ChatGPT scheduler adapter, and a configured A/B/C automation does not by itself prove package runtime activation.

## 9. Append-only and owner authority

Original INPUT, OUTPUT, RECEIPT, root charter and historical points are not silently edited or deleted. Corrections are new records with explicit links to their predecessors and independent time bindings. The owner alone may approve a material change to the permanent root contract. The rule may be versioned and extended without changing the historical v1.0.0 text.

## 10. Evidence status vocabulary

Use only:
- `REGISTERED`
- `READ-BACK VERIFIED`
- `MATCH VERIFIED`
- `IN_ONLY / OUT_PENDING`
- `OUTPUT_REGISTERED / RECEIPT_PENDING`
- `INTERRUPTED / OPEN`
- `NOT RUN / NOT VERIFIED`
- `BLOCKED`

Never promote a partial state to completion because a summary, status report, PR, scheduler run or assistant confidence exists.
