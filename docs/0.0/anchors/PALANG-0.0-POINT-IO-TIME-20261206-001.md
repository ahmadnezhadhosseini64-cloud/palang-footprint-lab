# . نقطه ثبت زمانی مستقل هر ورودی و هر خروجی

- Point ID: `POINT-IO-TIME-20261206-001`
- Type: child point under the canonical root; not a new root, queue, bridge or connection.
- Owner: Ahmad Nezhadhosseini
- Canonical continuity: `POINT-0/GOLDEN → CURRENT-145 → NEXT-051 → existing GPR`
- Existing Connection ID: `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`
- Goal ID: `HAIF-IO-ANCHOR-LEDGER-2026-10-22-001`
- Event: `EVT-0339`
- Current interaction: `INT-20261206-001`
- Shared contract: `PALANG-IO-TEMPORAL-CAPTURE-20261206-001`

## Non-negotiable capture rule

Every accepted interaction has two distinct immutable anchors, one IN and one OUT. Each anchor has its own event time, clock provenance, precision, timezone, goal ID, existing Connection ID, exact content SHA-256, repository receipt, and independent read-back.

When a provider/user-side source timestamp is not exposed, record an assistant/runtime capture-time fallback immediately. Mark it explicitly as fallback; never claim it is the user's exact send time. Also preserve capture time separately from provider/event time, Git commit time, and read-back time. An event must never be left untimed.

## Current pair — private owner evidence held in MAIN only

- IN record: `IN-20261206-001`; source message timestamp: NOT_EXPOSED; assistant-side fallback: `2026-12-06T17:41:00Z` (minute precision; Asia/Tehran display `2026-12-06T21:11:00+03:30`).
- IN payload SHA-256 (UTF-8): `9fea49685df8d2157818f825b915bf28dcde4631430257dcafbb9277b2a4dbe8`.
- IN commit/blob: `31acb8dc5f031e2185a10f29bfabdcd1611cee5e` / `d261f8b482cd8000ffcc72ebaf890f169049fc88`; independent read-back: `2026-12-06T17:59:30.662Z`.
- OUT record: `OUT-20261206-001`; provider delivery time and user-device ACK: NOT_EXPOSED; assistant-side fallback: `2026-12-06T18:01:20.791Z` (millisecond precision; Asia/Tehran display `2026-12-06T21:31:20.791+03:30`).
- OUT payload SHA-256 (UTF-8): `780b4c2aff88f09532f401af32db0065b549ef774fad9fb9139b91869011a964`.
- OUT commit/blob: `2a2508ed50d63f0b4802a14448b72e68133e4970` / `f8f3a584210200c8887ac5d2dbf15e1a08a8b94e`; independent read-back: `2026-12-06T18:01:31.865Z`.
- IN and OUT are different files tied to the same interaction, goal, and existing Connection ID. Git commit timestamps and read-back capture timestamps are recorded separately.

## Four-repository common anchor

The same sanitized point identity and capture contract are mirrored across MAIN, RAHM, MASTER and Copy3/Lab. The shared contract Blob SHA verified identical across all four proposal branches is `33610151f5d93d11aa9acf3e519e1acb7c01f9ac`.

Raw owner input/output are held only in private MAIN custody. RAHM has a private evidence pointer/digest record; MASTER and public Copy3/Lab receive only the point, contract, IDs and non-reversible digests. No raw owner payload is copied to public Lab.

## Runtime adaptation candidate in private RAHM

The existing goal-linked runtime/worker was updated on the RAHM proposal branch:
- `goal_interaction_runtime.py`: new IN/OUT writes resolve absent source timestamps to a UTC+Tehran assistant-runtime fallback, preserve event/source and write-capture timestamps separately, and bind both records to the existing Connection ID.
- `goal_interaction_worker.py`: missing IN timestamps are accepted as input to the fallback path; exact retries verify the recorded fallback rather than creating new timestamps; legacy untimed retries fail closed.
- Tests added for missing-time fallback, explicit source timestamps, independent IN/OUT clocks, idempotent retry, canonical Connection ID, and no partial OUT beside a legacy unbound IN.
- Candidate source branch: `governance/io-temporal-anchor-evt0339-20261206`; current RAHM PR: `#53`.

**Proof boundary:** this changes the RAHM worker/runtime when it is invoked with an inbox record. It does not create an automatic hook from every ChatGPT conversation turn into the inbox. Automatic capture of every future conversation remains NOT IMPLEMENTED / NOT VERIFIED.

The newly created GitHub Actions validation job has so far failed before any runner/step was assigned (`runner_id=0`, empty step list); therefore the Python suite is not yet test-PASS evidence. Do not mark the runtime candidate as validated or deployed until a real runner executes the tests and a clean-workspace read-back proves the same source SHA.

## PL disposition

- Current manual IN/OUT pair: registered and independently fetched back on the MAIN proposal branch — DONE WITH EVIDENCE for this pair only.
- Four-repository point/contract mirrors: proposal branches and open draft PRs only; no merges.
- RAHM runtime fallback change: candidate implementation present; CI not proven.
- Automatic ChatGPT/host per-turn capture and restart recovery: OPEN / NOT IMPLEMENTED.
- Overall point: `OPEN / NOT COMPLETE` until normal review/owner-controlled promotion, runtime test evidence, authorized inbox producer/adapter, durable idempotent collector, and end-to-end cold-start/read-back proof.

All work remains a child of the single existing NEXT-051 queue and the existing Connection ID. No root rewrite, parallel queue, or automatic promotion.
