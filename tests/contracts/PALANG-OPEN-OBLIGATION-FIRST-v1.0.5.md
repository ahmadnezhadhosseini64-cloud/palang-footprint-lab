# LAB Synthetic Conformance Contract — Open-Obligation-First v1.0.5

Policy ID: PALANG-VERBATIM-INTERACTION-IMMUTABLE-CUSTODY-AND-RECOVERY-RULE-2026-12-15-001
Version: 1.0.5
Public-safe synthetic fixtures only. No real owner payloads, private event rows, personal data or secrets.

## Required behavior
1. Every output is checked for incomplete promises, missing evidence, partial work, blockers, failed read-back and unexecuted tests.
2. Incomplete work creates a linked OPEN OBLIGATION without rewriting source INPUT/OUTPUT.
3. At the start of every active interaction, inspect the one existing open-obligation register before handling the new request.
4. Attempt the highest-priority safe bounded next action first.
5. If not completed, preserve OPEN with exact blocker and next action; no false background claim.
6. The register is a section of the existing fixed pointer, not a second queue or ledger.
7. Close only after evidence, tests as applicable and independent read-back.
8. Preserve all prior states append-only; do not delete or overwrite history.
9. Reconcile pointer against the actual terminal ledger row before selecting the next event revision.
10. LAB uses synthetic data only and cannot prove production capture.
11. Recover the actual terminal ledger row; a stale cached cursor must fail closed.
12. Order dependency-ready obligations by priority and age; older ready work cannot be bypassed by a new topic.
13. Newly discovered defects and missing evidence become OPEN obligations automatically without a manual owner reminder.
14. Every INPUT and OUTPUT has separate identity and timestamp; source payloads remain immutable.
15. An incomplete output retains its last completed step, unfinished step, blocker and exact resume pointer.
16. A blocked item remains visible and is retried at the next active invocation before unrelated work.
17. Explicit owner pre-emption does not delete or close the interrupted obligation.
18. A draft PR, workflow launch or assistant narrative cannot satisfy the completion gate.

## Synthetic tests
- a new unrelated topic still triggers inspection of open obligations;
- an open item is attempted before new-topic work;
- a blocked item stays OPEN and is retried at next active invocation;
- completed item closes only with independent read-back;
- source payload digest remains unchanged after progress/correction;
- multiple obligations are ordered without creating a second queue;
- exact duplicate retry is idempotent;
- no out-of-turn execution is claimed;
- public output rejects private payload and secrets.


## Additional synthetic adversarial cases
- stale pointer behind the actual ledger terminal row is rejected;
- newer low-priority work cannot bypass an older dependency-ready obligation;
- a newly discovered digest mismatch creates an OPEN obligation without requester instruction;
- a partially written INPUT/OUTPUT pair remains recoverable and is not falsely closed;
- owner pre-emption preserves the prior work item and its resume pointer;
- an exact retry is idempotent and does not create duplicate events;
- total disconnection does not produce a false background-execution claim;
- sanitized public output rejects owner payloads, private ledger rows and credentials.
