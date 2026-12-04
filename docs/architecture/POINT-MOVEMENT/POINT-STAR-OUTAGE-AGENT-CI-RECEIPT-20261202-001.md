# POINT-STAR outage/reconnect + external-agent policy CI receipt

- Receipt ID: `PALANG-POINT-STAR-OUTAGE-AGENT-COPY2-PR28-20261202-001`
- Parent: `POINT-0/GOLDEN → CURRENT-145 → sole NEXT-051 → existing GPR`
- Point: `PALANG-POINT-STAR-20261202-001`
- Connection ID: `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`
- Source PR: [Copy2 PR #28](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint/pull/28)
- Source merge SHA: `3d22887090c0b221185297d849035c8c24b9b4ff`
- Exact tested head SHA: `1c009a3848362b21299edcd8697a776baf37a053`
- Implementation blob SHA after merge: `3e3b126268d9447238cd8175852f8a5256be3655`
- Test blob SHA after merge: `6d32583b3be5d2a1ef7a383a9e8a649a34e898d3`
- Model note blob SHA after merge: `b6cb46be574407348d8ab5ec4dfca47627a91d7f`
- Workflow: `Palang GPR fail-closed PR gate`
- Run: `46833487121`
- Job: `143296083802`
- Job conclusion: `success`; PR event identity gate: `PASS`.

## Exact test result

- Existing shared switch tests: 8.
- Existing PR event-envelope tests: 7.
- Existing reversible PR↔PL movement tests: 19.
- New connectivity/reconnect/external-agent tests: 27.
- Total: **61 tests PASS** (`Ran 61 tests`, `OK`).

## Time binding

- Test command start (GitHub runner log): `2026-12-02T07:32:34.6267807Z` UTC.
- Test completion: `2026-12-02T07:32:36.3959241Z` UTC.
- Tehran display of the same interval: `2026-12-02T11:02:34.6267807+03:30` to `2026-12-02T11:02:36.3959241+03:30`.
- Time source/type: GitHub Actions hosted-runner log; this is the CI test window, not the user-message timestamp.

## Important limit

The suite verifies pure policy logic with in-memory fixtures. It does not perform an actual internet cut, external-agent login, repository-to-repository transfer, production switch mutation, or live PL dispatch. Safe model result after reconnect stays OFF; production endpoint state remains NOT VERIFIED.
