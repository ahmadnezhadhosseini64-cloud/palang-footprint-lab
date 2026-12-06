# PALANG — Mandatory Independent IN/OUT Temporal Capture Contract

- Contract ID: `PALANG-IO-TEMPORAL-CAPTURE-20261206-001`
- Version: 1.0.0
- Status: ACTIVE / LIVING / IMPLEMENTATION OPEN
- Canonical root: `POINT-0/GOLDEN`
- Continuity: `POINT-0/GOLDEN → CURRENT-145 → NEXT-051 → existing GPR`
- Existing Connection ID: `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`
- Governing reference: `HAIF-IO-ANCHOR-LEDGER-2026-10-22-001`
- This is a child contract under the existing root/queue/connection. It creates no root, queue, bridge, or connection.

## 1. Non-negotiable rule

Every accepted conversation turn has two separate records:
- one immutable IN record for the complete user input;
- one immutable OUT record for the complete assistant output actually delivered.

Both belong to one `interaction_id`, but neither record substitutes for the other. Each must have its own stable ID, timestamp, timestamp source, timezone, precision, goal_id, existing Connection ID, version, content digest, repository receipt, and independent read-back.

## 2. Timestamp fallback — never leave an event untimed

For IN:
1. Use the provider's actual message timestamp when it is exposed with trustworthy provenance.
2. If it is unavailable, immediately capture the assistant/runtime observation time and record it as `assistant_capture_time`.
3. Never present the fallback as the user's exact send time. Preserve `source_message_time=NOT_EXPOSED`, the fallback timestamp, its source, precision, and timezone separately.

For OUT:
1. Capture the assistant/runtime time when the final response is produced or dispatched.
2. If an authoritative delivery timestamp is exposed, preserve it as a separate field.
3. Otherwise use the assistant-side capture time; do not leave the OUT timestamp blank.

Canonical storage is UTC. Local timezone renderings are derived from that same instant. Never mix message time, assistant capture time, API time, Git commit time, workflow time, or read-back capture time in one field.

## 3. Required fields on EACH IN and OUT

`interaction_id`, `record_id`, `record_type`, `goal_id`, existing `connection_id`, parent/root/queue, exact payload or an owner-private content pointer, content SHA-256, source message/delivery timestamp (or explicit NOT_EXPOSED), assistant capture timestamp, capture clock source, timestamp precision, timezone, response version where applicable, delivery/ACK state where applicable, repository path, commit SHA/time, blob SHA, read-back capture time, match result, limitations, and PL state.

## 4. Fail-closed acceptance

A pair is not PASS unless:
- both IN and OUT exist separately;
- both have independent non-empty event timestamps (source timestamp or clearly labelled assistant-side fallback);
- both link to the same `interaction_id`, `goal_id`, and existing Connection ID;
- exact payload/digest, commit SHA, blob SHA, and independent read-back match;
- the event and pair are linked to the existing POINT-0/GOLDEN and NEXT-051.

Missing OUT, missing time, missing digest, failed write, failed read-back, or uncertain identity keeps the pair OPEN / ERROR. A narrative report or a policy file is not a capture receipt.

## 5. Privacy and four-repository rule

The same sanitized contract is mirrored across MAIN, RAHM/Copy2, MASTER, and Copy3/Lab. Raw owner IN/OUT text is held only in owner-private MAIN/RAHM evidence custody. MASTER and public Lab carry the contract, event identity, and non-reversible digest/pointer only; never copy private raw payloads or secrets into a public repository.

## 6. Automation boundary

This contract does not itself capture ChatGPT messages. Automatic per-turn capture remains NOT IMPLEMENTED until an authorized producer/host adapter, durable append-only collector, idempotency/retry handling, and clean-start/read-back tests are implemented and proven. Do not claim automatic capture merely because this contract or a manual event was committed.

## 7. Permanent PL statuses

- `DONE_WITH_EVIDENCE`: both records, commit receipts, exact read-back, and required tests are proven.
- `OPEN / QUEUED`: registered but one or more gates are pending.
- `EXTERNAL_DEPENDENCY`: platform/provider authorization or adapter action is required.
- `ERROR / RECOVERY_REQUIRED`: a timestamp, write, digest, or read-back gate failed.

All work remains under the single NEXT-051 queue and the existing Connection ID.
