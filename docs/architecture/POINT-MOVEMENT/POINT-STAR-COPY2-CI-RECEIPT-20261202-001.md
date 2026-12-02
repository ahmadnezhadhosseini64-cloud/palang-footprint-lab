# POINT-STAR Copy2 hosted CI receipt — PR #26

- Receipt ID: `PALANG-POINT-STAR-CI-COPY2-PR26-20261202-001`
- Parent: `POINT-0/GOLDEN → CURRENT-145 → sole NEXT-051 → existing GPR`
- Point: `PALANG-POINT-STAR-20261202-001`
- Shared Connection ID: `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`
- Source PR: [Copy2 PR #26](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint/pull/26)
- Source branch: `pl/point-star-reversible-movement-20261202`
- Exact tested head SHA: `7c667983abac129040d28ceeef1f74f116b828e6`
- Post-merge SHA: `0bbc3f210fbab0bc359744b317131bf6ec058f60`
- Workflow: `Palang GPR fail-closed PR gate`
- Workflow run: `46831149895`
- Job: `143288245994`
- Hosted runner: Ubuntu 26.04, Python 3.12.16
- Workflow token permissions observed in log: `contents: read`, `pull-requests: read`
- Checkout used the exact PR head SHA and `persist-credentials: false`.

## Test result

- Shared switch tests: 8 PASS.
- PR event-envelope tests: 7 PASS.
- POINT-STAR reversible movement tests: 19 PASS.
- Total: **34 tests PASS**, `Ran 34 tests`, `OK`.
- PR event identity check: PASS; exact repository/base/head SHA verified.
- Job conclusion: `success`.
- Result was read back from job `143288245994` log, not inferred from a green badge.

## Time binding

- Test command start (GitHub runner log): `2026-12-02T07:15:23.083Z` (UTC).
- Test completion/log end: `2026-12-02T07:15:23.486Z` (UTC).
- Asia/Tehran displays: `2026-12-02T10:45:23.083+03:30` to `2026-12-02T10:45:23.486+03:30`.
- Time source/type: GitHub Actions hosted-runner log timestamps; CI execution window, not client-send time.

## What this proves

The pure Copy2 decision evaluator and its fault-injection tests passed on the exact PR head. Specifically, the tests exercise one-step backward read-only trace, one-step forward proposal, OFF proposal-only behavior, PR→PL blocked while OFF, owner-selected exact-head acceptance while ON, PL→PR return proposal, task idempotency, exact SHA, root/queue/connection identity and negative cases.

## What this does not prove

This receipt does not prove a persistent production switch, a real owner authentication/control plane, live GPR OUT/IN across repositories, PR→PL dispatch to an executing engine, live Publisher Effect, permanent monitoring or cold-start recovery. The safe model default remains OFF; production endpoint state remains NOT VERIFIED. Only the owner may authorize ON for one exact scoped action after the required checks.
