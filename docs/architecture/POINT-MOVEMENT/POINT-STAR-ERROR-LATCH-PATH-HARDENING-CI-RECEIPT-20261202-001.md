# POINT-STAR — sanitized hardening CI receipt (Copy3 mirror)

- Receipt ID: `PALANG-POINT-STAR-ERROR-LATCH-PATH-COPY2-PR30-20261202-001`
- Parent: `POINT-0/GOLDEN → CURRENT-145 → sole NEXT-051 → POINT-STAR → existing GPR`
- Shared Connection ID: `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`
- Source execution lane: private Copy2 / RAHM; raw source and private PR links are intentionally not mirrored here.
- Exact tested candidate head SHA: `f1eb6840b06dd3c4175b267d76ce28ff71c7eedc`
- Resulting merged Copy2 SHA: `beb11599ade5e38a157cf37d9bd95cf4648e9ab5`
- GitHub Actions workflow run: `46842337112`; job: `143325861497`; result: `success`.
- Time source: GitHub-hosted runner log and Git commit metadata; these are CI/commit times, not owner-message time.

## Test result

**63/63 tests PASS** (`Ran 63 tests`, `OK`), including the exact PR identity guard. The test families cover:
- shared ON/OFF and fail-closed ambiguity;
- one-step backward read-only trace and one-step forward proposal;
- owner-selected PR→PL and PL→PR proposal return;
- external-agent PR-only authority and safe path scope;
- client-network interruption, four independent repository-link states and reconnect;
- sticky `ERROR_OFF` across reconnect;
- rejection of POSIX, Windows drive/UNC/backslash and percent-encoded traversal paths.

## What this proves

The pure Copy2 policy evaluator and disposable fixtures passed on the exact immutable candidate head, and that tested candidate was merged in its isolated work lane.

## What this does not prove

This does not prove a physical network interruption, a persistent production switch, a real owner-authentication service, live Publisher Effect OUT/IN, a filesystem sandbox or live PR→PL execution. The safe model default is OFF; production endpoint state remains NOT VERIFIED. Only the owner may restore ON on the same connection after exact-SHA read-back, recovery proof and fresh authorization.

This public mirror is a sanitized evidence reference only. It contains no raw owner input, credential, token, private workspace data or private source diff.
