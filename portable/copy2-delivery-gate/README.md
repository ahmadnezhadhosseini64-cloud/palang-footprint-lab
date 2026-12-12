# Copy2 delivery-gate portable regression snapshot

This folder is a public, synthetic-only test lane for the private Copy2 candidate.

- Candidate source commit (private Copy2): `04f6949016c0c7b9f49c435f9005bf54b7155d92`
- The three core custody/delivery runtime files listed in `source-blob-manifest.json` are byte-identical to their source Git blob IDs. The workflow also pins the public Git blob of a sanitized current task-engine snapshot. That task-engine snapshot replaces its private repository locator and every live mission/task/compensation/receipt identifier with synthetic-only fixtures; it does not contain owner-specific ledger data.
- The adapter and test harness contain fake in-memory GitHub requests only. Private repository locator strings are replaced with a synthetic Lab fixture locator.
- No real owner input/output text, raw interaction events, private ledger comments, tokens or credentials are included.

## Synthetic daily-engine model

`daily_engine_model.py` is a small executable reference model for the same architectural contract:
- one synthetic task ID and one synthetic OPEN / zero-quota compensation carried across A/B/C;
- explicit Tehran phase targets A 08:00, B 12:00, C 22:59;
- a source-role claim is available only to the matching phase; an A-role compensation cannot be dispatched by B or C;
- unverified historical compensations remain quarantined and are not dispatchable;
- unassigned scheduler slots create neither a task nor a compensation;
- B execution qualifies only with exact source/test SHA, successful CI, normal and clean test suites, a real result identifier and independent receipt read-back;
- C remains HOLD until qualifying B completion plus at least 60 full minutes;
- IN/OUT custody is append-only and idempotent on exact replay, while conflicting reuse is rejected;
- delivery proceeds PREPARE → SEAL → verified transport SEND → separate receiver ACK.

All IDs and payloads in this model are synthetic. It has no network access and cannot activate production work.

The public workflow runs:
1. exact core-file blob verification against the private candidate's recorded blob IDs;
2. Python bytecode compilation;
3. the existing custody and delivery-gate regression suites with fake in-memory persistence;
4. `test_daily_engine_model` for the synthetic A/B/C and compensation contract;
5. `test_task_engine_daily_mission` against the sanitized current task-engine candidate, in both normal and clean-snapshot lanes.

A PASS proves only that these exact source files pass the included portable regression suite in the public Lab runner. It does **not** prove that the private GitHub Actions runner allocated, that a live ChatGPT-app transport adapter exists, or that a user-visible delivery/ACK occurred. GPR remains OFF.
