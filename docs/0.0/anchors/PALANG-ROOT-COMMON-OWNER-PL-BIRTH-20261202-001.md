# POINT-0/GOLDEN — sanitized common-root mirror and event-anchor contract

- Shared root anchor: `PALANG-ROOT-COMMON-OWNER-PL-BIRTH-20261202-001`
- Canonical root: `POINT-0/GOLDEN`
- Parent/current lineage: `CURRENT-145 → NEXT-051`
- Role: Copy3/LAB public, sanitized hypothesis and synthetic-test environment.
- Local registration event: `PALANG-LAB-EVENT-ANCHOR-REGISTRATION-20261212-001`
- Independent registration UTC: `2026-12-12T10:38:54.209Z`
- Independent Tehran time: `2026-12-12T14:08:54.209+03:30`
- Detail: [PALANG-LAB-EVENT-ANCHOR-REGISTRATION-20261212-001](../../architecture/BEHAVIOR-TRACE/PALANG-LAB-EVENT-ANCHOR-REGISTRATION-20261212-001.md)

## Shared-root role contract

LAB is one of four role-bound environments under one owner and one common root. It is not a second root, queue, ledger authority, or production executor. The owner-approved Mother root governs if sanitized mirrors disagree. RAHM holds private execution and verbatim evidence; MASTER holds sanitized recovery/reference material; LAB holds public synthetic fixtures only.

## Permanent independent event-anchoring rule

Every IN, OUT, receipt, ACK, correction, and repository registration is a distinct immutable event. Every event gets a unique ID, a fresh independent UTC capture time and corresponding Asia/Tehran time, source/precision metadata, content digest, parent link, repository/ref/SHA, write receipt and independent read-back result.

The original source-message time is separate from the recorder's capture time. When the source time is unavailable it stays `NOT_EXPOSED` / `UNKNOWN`; the recorder still captures its own time. IN and OUT may share an interaction identity, but never an event ID or timestamp. Repository receive, commit, read-back, delivery, receiver ACK and owner ACK all have separate time fields. Corrections append new events and never rewrite the source record.

## Public privacy boundary

No raw owner/assistant text, private event payload, private ledger comment, secret, credential, or real private compensation/task identifier is permitted here. Tests use synthetic IDs and synthetic payloads. A public synthetic PASS is not proof of private RAHM execution or live delivery.

## Runtime truth boundary

A schema, policy or repository write does not prove that the live ChatGPT stream is connected. Automatic ingress/egress capture and GPR remain unverified until a supported live producer, durable write, exact digest, independent read-back and required acknowledgements pass.


## Synthetic validation receipt — PALANG-LAB-SYNTHETIC-EVENT-ANCHOR-TESTS-20261212-002

- Event: `PALANG-LAB-SYNTHETIC-EVENT-ANCHOR-TESTS-20261212-002`
- Registration UTC: `2026-12-12T10:43:57.767Z`
- Registration Tehran: `2026-12-12T14:13:57.767+03:30`
- Model/tests: `portable/event-anchor-contract/`
- Exact-head workflow: `.github/workflows/event-anchor-contract-tests.yml`
- Detail: [PALANG-LAB-SYNTHETIC-EVENT-ANCHOR-TESTS-20261212-002](../../architecture/BEHAVIOR-TRACE/PALANG-LAB-SYNTHETIC-EVENT-ANCHOR-TESTS-20261212-002.md)

This is a public synthetic test only. It proves neither private RAHM execution nor real-message capture, delivery, ACK or GPR.
