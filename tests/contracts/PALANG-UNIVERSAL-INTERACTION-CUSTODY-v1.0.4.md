# PALANG Universal Interaction Custody — LAB Conformance Specification v1.0.4

Stable policy ID: PALANG-VERBATIM-INTERACTION-IMMUTABLE-CUSTODY-AND-RECOVERY-RULE-2026-12-15-001
Version: 1.0.4
Role: public-safe synthetic conformance specification only.
No real owner INPUT/OUTPUT, personal records, private event rows, credentials or secrets may be used in LAB.

## Normative behavior
1. Capture is default-on for every active owner INPUT and actual assistant OUTPUT, independent of topic and explicit registration request.
2. INPUT and OUTPUT are separate immutable source objects. Corrections, analysis, behavior traces, time bindings and receipts are linked append-only objects; never rewrite source objects.
3. Every source has unique event and interaction IDs, parent/related links, independent capture time, payload digest and byte count when available.
4. Partial outputs remain PARTIAL and are not overwritten by later continuation.
5. A write response alone is not proof of read-back, byte match, ledger inclusion or delivery.
6. Failed/unavailable capture produces explicit OPEN/BLOCKED/NOT_CAPTURED state and preserves the last confirmed cursor.
7. Retries are idempotent and do not duplicate source events or reuse IDs.
8. The only full-fidelity ledger belongs in private RAHM. LAB fixtures are synthetic and sanitized.
9. No out-of-turn/always-on guarantee without a separately deployed and tested producer.
10. Secret exclusion is mandatory; no credentials or real private conversation content are allowed.

## Required synthetic test cases
- topic changes do not disable capture;
- no "register this" instruction is needed;
- explicit "not important" does not disable default custody;
- one INPUT links to multiple OUTPUTs;
- multiple INPUTs link to one OUTPUT;
- partial OUTPUT plus continuation remains two linked records;
- immutable source digest remains unchanged after correction;
- missing permission yields BLOCKED without advancing cursor;
- retry is idempotent;
- public mirror rejects raw/private payload;
- secret detector prevents credential persistence;
- pointer advances only after terminal ledger receipt and independent read-back.

LAB validates behavior using synthetic data only. It is not a production producer, private ledger, or proof that every ChatGPT interaction is captured.
