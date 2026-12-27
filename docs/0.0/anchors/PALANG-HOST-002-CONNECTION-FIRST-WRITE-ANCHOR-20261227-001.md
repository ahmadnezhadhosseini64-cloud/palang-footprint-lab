# PALANG-HOST-002-CONNECTION-FIRST-WRITE-ANCHOR-20261227-001

**Anchor ID:** `PALANG-HOST-002-CONNECTION-FIRST-WRITE-ANCHOR-20261227-001`  
**Anchor class:** append-only sanitized Host-002 admission/connection evidence  
**Record date:** 2026-12-27  
**Parent continuity record:** `docs/0.0/anchors/PALANG-HOST-002-ENTRY-AND-COMMON-ROOT-ADDENDUM-20261225-001.md`  
**Existing project chain:** `POINT-0/GOLDEN → CURRENT-145 → NEXT-051 → POINT-ESKAN → 0.0`  
**Publication state:** appended to the existing Host-002 first-write PR branch; pending review and merge to LAB `main`.

## Identity and scope

- Host ID: `PALANG-HOST-002-66e938b0b97f`
- First experiment ID: `PALANG-EXP-001-9e0a350edc62`
- GitHub account: `mohamadhaanvaziri-wq`
- Repository: `ahmadnezhadhosseini64-cloud/palang-footprint-lab` (public LAB / Copy3)
- Scope evidenced here: this repository only. Mother, RAHM/Copy2 and MASTER remain outside Host-002 access.

## Direct GitHub permission read-back

After re-reading the repository and collaborator permission endpoints in the connected GitHub integration:

- Repository permissions for the active connection: `pull=true`, `push=true`, `triage=true`, `maintain=false`, `admin=false`.
- Effective collaborator permission for `mohamadhaanvaziri-wq`: `write`.
- This establishes effective repository Write for the named account; it is not Admin authority.
- The previous `read` result in the pre-admission record is retained as historical evidence. It did not describe the pending invitation object and is superseded for current effective access by this direct `write` read-back.

## First-write evidence

- Branch: `host-002/first-write-proof-20261227`
- Original first-write commit: `fa009a245d862710a8efc174d07c368a84a20167`
- Commit author and committer login returned by GitHub: `mohamadhaanvaziri-wq`
- GitHub commit author/committer time: `2026-12-27T07:36:58Z`
- Proof file: `HOST-002/participants/mohammad-hassan-vaziri/proofs/first-write-proof.md`
- Proof-file blob SHA: `defc5d9918e52f4302cd63ce2591c8733c95e9cd`
- Pull Request: [#197 — host-002: first-write capability proof](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint-lab/pull/197)
- PR state at this read-back: `OPEN`, base `main`, author `mohamadhaanvaziri-wq`; not merged.
- The GitHub commit object reports signature verification as `unsigned`; its SHA and author metadata are repository evidence, not a cryptographic signature.

The successful account-attributed branch, commit and PR operations, together with the effective `write` permission read-back, provide operational evidence that the invitation is no longer pending and the Host-002 account has active write capability. The separate pending-invitations collection was not independently fetched; no claim is made about that endpoint's historical invitation metadata.

## Independent time anchor

An independent application time-source observation was taken immediately after the current GitHub permission, PR and commit read-backs:

- Source-returned timestamp: `2026-12-27T11:09:49+03:30`
- UTC equivalent: `2026-12-27T07:39:49Z`
- Europe/Berlin equivalent: `2026-12-27T08:39:49+01:00`

This is an independently obtained application time observation, not a cryptographic TSA timestamp and not a GitHub-signed timestamp. GitHub's commit time above is kept as a separate repository-side record. The two clocks are not conflated.

## Validation and boundaries

- Branch creation, file commit and PR creation: observed successful.
- Automated tests: `NOT RUN`; this is a documentation/evidence update.
- LAB `main`: not directly modified; all current changes remain on the feature branch and within PR #197.
- No private repository, private ledger, owner-private payload, credential, token or secret was accessed or added.
- This anchor is an additive child of the existing Host-002 continuity record. It creates no new Palang root, queue, mission, scheduler, task, connection, event base or private ledger.

## Current fixed point

Host-002 effective Collaborator Write and the first account-attributed Branch/Commit/PR are verified for public LAB. PR #197 remains open pending required review and merge. GitHub write capability in this connected session is demonstrated; this does not imply Admin access, private-repository access, test execution, PR approval or merge.


## Additive post-merge Main read-back — 2026-12-27

The prior sections above record the state at their original observation time, when PR #197 was still open. The subsequent GitHub merge event supersedes that open-PR state for current operations; the earlier observation is preserved as historical evidence.

- PR: [#197](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint-lab/pull/197) — CLOSED and MERGED.
- GitHub-reported merged_at: `2026-12-27T07:50:49Z`.
- Merge method: squash.
- Merge commit: `5ecdd7542370ce63dda8245c56808cbd36f69beb`.
- Direct post-merge `refs/heads/main` read-back returned the same SHA: `5ecdd7542370ce63dda8245c56808cbd36f69beb`.
- Direct Main file read-back: this anchor is present; registry JSON parses successfully; the Host-002 safety workflow remains present.
- Independent application time observation after PR/Main/file read-back: `2026-12-27T11:21:10+03:30` (Asia/Tehran). This is an application time observation, not a cryptographic TSA timestamp.
- The first-write PR is no longer pending. The initial account-attributed commit remains `fa009a245d862710a8efc174d07c368a84a20167`; final PR head before merge was `3ba7fdfdca4fd1e58e89d0e64b0af91b75954e6c`.
- Automated application/unit tests remain NOT RUN; the successful PR workflow was a read-only secret scan, and the runner probe established allocation only.

This is a post-merge status addendum to the same anchor and existing Host-002 chain. It creates no new root, queue, mission, task, connection, event base or private ledger.


## Additive post-merge reconciliation publication receipt — 2026-12-27

The status correction in PR [#198](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint-lab/pull/198) was itself merged after the PR #197 receipt above:

- PR #198: CLOSED / MERGED by squash.
- GitHub-reported merged_at: `2026-12-27T07:52:21Z`.
- PR #198 merge commit and direct `refs/heads/main` read-back immediately after merge: `8bbae94fba55ce5f2852155b069ffa13ef61066d`.
- The merged correction reconciles the quick-start, README, participant status, machine-readable registry and this existing continuity record with PR #197's actual merged state.
- Independent application time observation after PR #198 and Main read-back: `2026-12-27T11:22:24+03:30` (Asia/Tehran); not a cryptographic TSA timestamp.
- No application/unit tests are claimed. PR #198's read-only safety scan and hosted-runner allocation probe both completed successfully; runner allocation is not an engineering test.

This publication receipt remains within the same Host-002 anchor and existing chain; no new root, queue, mission, task, connection, event base or private ledger is created.


## Additive Main reconciliation receipt for PR #201 — 2026-12-27

- PR [#201](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint-lab/pull/201): CLOSED / MERGED by squash.
- GitHub-reported merged_at: `2026-12-27T07:58:04Z`.
- Merge commit: `a0e40f7b76c872b729094671235685a6ff9c7f7f`.
- Direct post-merge Main file read-back confirmed the corrected `HOST-REGISTRY.json` and `HOST-002-ARCHITECTURE-MAP.md`; registry JSON parsed successfully.
- PR safety scan run `52077757367` completed successfully, including the changed-file scan step. Application/unit tests were not run because this was a documentation/status correction.
- Independent application time observation after PR/Main/file read-back: `2026-12-27T11:28:20+03:30` (Asia/Tehran); not a cryptographic TSA timestamp.
- Scope remained public LAB only; no action was taken in Mother, RAHM/Copy2 or MASTER.

This receipt is appended to the existing Host-002 connection/first-write anchor and creates no parallel root, queue, mission, task, connection, event base or ledger.


## Latest LAB Main read-back receipt — PR #202 — 2026-12-27

- PR [#202](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint-lab/pull/202): CLOSED / MERGED by squash.
- GitHub-reported merged_at: `2026-12-27T07:58:52Z`.
- Merge commit and Main head read-back: `4ba5062efb69c76fea74513e24621f71220e4f41`.
- Direct Main read-back confirmed the updated registry, architecture map and this existing anchor.
- Registry JSON parses successfully.
- Independent application time observation after PR #202/Main/file read-back: `2026-12-27T11:29:00+03:30` (Asia/Tehran); not a cryptographic TSA timestamp.
- Scope remained public LAB only; no action was taken in Mother, RAHM/Copy2 or MASTER.

This receipt continues the same Host-002 connection/first-write anchor and creates no parallel root, queue, mission, task, connection, event base or ledger.


## Additive latest Main publication and stale-PR retirement receipt — 2026-12-27

### PR #203 publication
- PR [#203](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint-lab/pull/203) is CLOSED / MERGED by squash.
- GitHub-reported `merged_at`: `2026-12-27T07:59:24Z`.
- Merge commit and Main head after publication: `61503646634d8f94e88f105aac7fb6c53bbaa069`.
- PR #203 published the PR #202 Main read-back receipt. It was documentation/receipt-only; no application/unit tests are claimed.

### Historical open-PR retirement
The following 22 stale, unmerged LAB PRs were closed with a retirement comment: #193, #192, #135, #119, #118, #117, #104, #61, #59, #43, #28, #24, #23, #22, #10, #8, #7, #6, #5, #4, #3 and #2.

- All 22 were closed, not merged. Their branches and commits were retained; no proposal content was deleted by closure.
- GitHub open-PR search after closure returned zero results.
- PRs #197, #201, #202 and #203 remain CLOSED / MERGED historical evidence and are not active work.
- Old PR descriptions, base SHAs, branch heads and historical status prose are not authoritative. Current state comes from live GitHub state plus direct Main read-back.
- Any work still needed from a retired proposal must be compared with current Main, reapplied to a fresh branch, validated at its exact head and submitted as a new PR. Reopening an old PR requires explicit owner direction.

### Independent observation time
- After the 22 closures and the zero-open-PR search, the independent application time source returned `2026-12-27T11:33:53+03:30` (UTC `2026-12-27T08:03:53Z`; Europe/Berlin `2026-12-27T09:03:53+01:00`).
- This is an application time observation, not a cryptographic TSA timestamp. GitHub server merge times and exact commit/blob read-backs are recorded separately.

This receipt is appended to the existing Host-002 connection/first-write anchor and creates no parallel root, queue, mission, task, connection, event base or private ledger. Scope remains public LAB only; Mother, RAHM/Copy2 and MASTER are untouched.
