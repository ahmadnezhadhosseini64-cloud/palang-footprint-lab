# Copy2 delivery-gate portable regression snapshot

This folder is a public, synthetic-only test lane for the private Copy2 candidate.

- Candidate source commit (private Copy2): `04f6949016c0c7b9f49c435f9005bf54b7155d92`
- The three core custody/delivery runtime files listed in `source-blob-manifest.json` are byte-identical to their source Git blob IDs. The workflow also pins the public Git blob of a sanitized current task-engine snapshot. That task-engine snapshot replaces its private repository locator and every live mission/task/compensation/receipt identifier with synthetic-only fixtures; it does not contain owner-specific ledger data.
- The adapter and test harness contain fake in-memory GitHub requests only. Private repository locator strings are replaced with a synthetic Lab fixture locator.
- No real owner input/output text, raw interaction events, private ledger comments, tokens or credentials are included.

## Synthetic daily-engine model

`daily_engine_model.py` is a small executable reference model for the same architectural contract:
- one synthetic task ID and one synthetic OPEN / zero-quota compensation carried across A/B/C;
- one shared schedule source at `config/palang_daily_schedule.json`, current base entries are A 00:01, B 01:01, C last-configured 22:59 Asia/Tehran; the config activation block marks C PAUSED_PENDING_OWNER_TIME with no active time; both model implementations load the same revision and accept an explicit override for change tests;
- a source-role claim is available only to the matching phase; an A-role compensation cannot be dispatched by B or C;
- unverified historical compensations remain quarantined and are not dispatchable;
- unassigned scheduler slots create neither a task nor a compensation;
- B execution qualifies only with exact source/test SHA, successful CI, normal and clean test suites, a real result identifier and independent receipt read-back;
- C remains HOLD until qualifying B completion plus at least 60 full minutes;
- IN/OUT custody is append-only and idempotent on exact replay, while conflicting reuse is rejected;
- delivery proceeds PREPARE → SEAL → verified transport SEND → separate receiver ACK.

All IDs and payloads in this model are synthetic. It has no network access and cannot activate production work.

## Independent IN/OUT evidence anchor contract

`evidence_anchor_contract.py` validates standalone append-only event records and complete ledger streams. Each record requires its own event ID, interaction ID, parent reference where applicable, independent UTC-Z and Tehran timestamps for the same instant, exact payload text and SHA-256. The stream validator enforces globally unique IDs/timestamps, strictly increasing append time, OUTPUT→INPUT linkage, RECEIPT/ACK parent constraints, and additive CORRECTION records.

`test_evidence_anchor_contract.py` contains 11 tests with synthetic IDs and payloads only. It does not contain real owner input/output text or private ledger records.

The public workflow runs:
1. exact core-file and synthetic fixture blob verification;
2. Python bytecode compilation;
3. the existing custody and delivery-gate regression suite (59 tests);
4. sanitized current task-engine parity (10 tests);
5. independent IN/OUT evidence-anchor validation (11 tests);
6. synthetic daily-engine A/B/C model tests (26 tests);
7. the same compilation and four test suites from an exact clean source snapshot.

A PASS proves only that these exact source files pass the included portable regression suite in the public Lab runner. It does **not** prove that the private GitHub Actions runner allocated, that a live ChatGPT-app transport adapter exists, or that a user-visible delivery/ACK occurred. GPR remains OFF.


Current source inventory by test file: custody/runtime 59 (34 + 12 + 13), task-engine parity 10, evidence-anchor 11, and daily model 28, for 108 test methods. This count describes current source only; it is not a claim that the latest workflow run passed.


## Operational-authority boundary — public test fixture only

The schedule and identifiers in this public portable model are synthetic test fixtures. They are not the live owner-approved Palang A/B/C schedule, production automation bindings, or a production scheduler source. In particular, the fixture's B=01:01 and C=PAUSED_PENDING_OWNER_TIME values must not be copied into or used to update the private production control plane.

The live operational schedule and automation bindings remain in private RAHM/Copy2 and must be re-read from its current Main and canonical evidence before operational use. Mother remains the owner-facing canonical authority and return point. Public LAB validates a portable synthetic contract only; it cannot authorize, schedule, or execute production work.


## Fallback runner probe — 2026-12-27

This documentation-only change intentionally exercises the existing public LAB `copy2-candidate-portable-regression.yml` workflow and the PR runner probe. Its purpose is to test public runner allocation and the sanitized synthetic regression suite after repeated pre-step failures in the private RAHM CI path.

**Strict boundary:** a public LAB PASS is evidence only for the exact public LAB commit, its synthetic fixtures, and the LAB hosted-runner path. It is not a private RAHM result, does not prove private workflow permissions or private runner availability, and cannot authorize production behavior, GPR, delivery or ACK. No private source/payload/ledger is copied into LAB.
