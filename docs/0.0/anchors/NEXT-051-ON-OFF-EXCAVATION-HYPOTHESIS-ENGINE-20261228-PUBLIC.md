# NEXT-051 — ON/OFF Excavation and Immutable Reference Asset Engine (Public LAB)

- Parent: existing Golden Return Dock `PALANG-GOLDEN-FLOURISHING-OWNER-RETURN-DOCK-20261217-003`.
- Sole queue: NEXT-051; behavior event family remains EVT-0398.
- Independent observer time at creation: 2026-12-28T02:29:09+03:30 (application time source; final commit and Main read-back are separate corroboration, not a cryptographic TSA).
- Scope: public/synthetic only. No private code, owner payloads, private ledger rows, tokens or private CI artifacts.

## Purpose

This is an executable safe model of the owner's ON/OFF rule and adversarial learning loop. It is not a production executor and does not receive write authority.

## ON mode

ON permits only synthetic or sanitized fixtures on disposable targets. Positive cases, expected failures and unexpected outcomes are recorded as evidence. An expected failure is not a defect in the test harness; it is a useful result only if it is preserved and routed to root-cause analysis plus a regression test.

## OFF mode

OFF denies execution and mutation. It remains safe to inspect evidence and update a read-only record, but no test action may write to Main, change an original asset or use privileged credentials.

## Result classes

- `PASS_SYNTHETIC_CASE`: expected PASS and observed PASS.
- `EXPECTED_FAILURE_RECORDED`: expected FAIL and observed FAIL; preserve as learning evidence.
- `UNEXPECTED_RESULT_REQUIRES_EXCAVATION`: observed result differed from the hypothesis.
- `BLOCKED_OFF`: OFF mode prevented the action.
- `BLOCKED_WRITE_REQUEST`: a public test attempted to request write authority.

No result from LAB is automatically promoted to private RAHM or Mother Main.

## Immutable reference image / asset rule

When an owner marks an image/file as a reference or immutable, its original SHA-256 and exact bytes remain unchanged. Editing requires explicit authorization and creates a separate derivative identity with the original hash as parent. The original reference remains present. An unrequested transformation is blocked; a derivative without parent lineage is blocked.

The contract tests prove both sides: unchanged references pass; unauthorized mutation and broken derivative lineage are denied. Fixtures are hashes and synthetic metadata only, not owner images.

## Executable components

- `scripts/chaos_lab/case_contract.py`
- `tests/chaos_lab/test_case_contract.py`
- Synthetic fixtures under `tests/chaos_lab/fixtures/`
- Read-only GitHub workflow `.github/workflows/palang-chaos-case-contract.yml`

## Proof ceiling

A hosted PASS proves only this public LAB workflow and synthetic fixtures on that exact SHA. It never proves private code, actual host recovery, or cross-repository promotion.

OPEN_END = TRUE
