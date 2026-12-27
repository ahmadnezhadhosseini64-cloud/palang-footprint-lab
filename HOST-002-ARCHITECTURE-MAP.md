# Host-002 architecture tour — what exists, what is tested, what is not

This guide is a public, synthetic/sanitized map for Host-002. It is an index of files and source-level test inventory, not a claim that every workflow passed on the current Main SHA.

## 1. The four-repository architecture

- **Mother** — private canonical owner root and final decision authority.
- **RAHM / Copy2** — private implementation, full-fidelity event ledger, owner INPUT/OUTPUT custody and execution evidence.
- **MASTER** — private sanitized architecture archive.
- **LAB / Copy3** — public synthetic models, sanitized contracts, reusable examples and host projects.

Host-002's intended access is **public LAB only**. This four-repository map does not authorize access to Mother, RAHM or MASTER. Do not copy private event rows, private SHAs, owner text, secrets or production adapters into LAB.

The governing chain remains `POINT-0/GOLDEN → CURRENT-145 → NEXT-051 → POINT-ESKAN → 0.0`. There is one existing NEXT-051 queue. A new host project under LAB is a separate child project, not a new Palang root or queue.

## 2. Public components already present in LAB

| Component | Source location | What it provides | Boundary |
|---|---|---|---|
| Host admission and PR safety scan | `HOST-ONBOARDING-POLICY.md`, `.github/workflows/host2-pr-gate.yml`, `.github/scripts/host2_pr_gate.py` | Collaborator Write policy for LAB and read-only changed-file secret-pattern scan | Scan does not execute contributor code; not a full security audit |
| Host gate unit tests | `.github/scripts/test_host2_pr_gate.py`, `.github/workflows/host2-gate-tests.yml` | 10 source test methods for PR context, target branch, paths and secret-pattern rejection | Source count is not a latest CI PASS |
| Public task lifecycle model | `task_engine_model/task_lifecycle.py` | Fail-closed task states, immutable records, exact result/read-back, compensation and separate delivery ACK state | Synthetic in-memory fixtures; no production ledger adapter |
| Public scheduler model | `task_engine_model/daily_scheduler.py`, `config/palang_daily_schedule.json` | A/B/C slot validation, explicit assignment projection, compensation and C-after-B evidence gate | Does not run the private scheduler or create production tasks |
| Task model tests | `tests/test_public_task_lifecycle.py`, `tests/test_public_daily_scheduler.py` | 14 lifecycle + 32 scheduler test methods in current source | The current task-engine-model CI workflow runs the scheduler suite; lifecycle suite has its own local command in the model README |
| Copy2 portable synthetic snapshot | `portable/copy2-delivery-gate/` | Sanitized custody/runtime, worker, daily mission, evidence anchor and delivery reference models | No private RAHM credentials, owner payloads or live network/production transport |
| Copy2 portable regression suites | Six `test_*.py` files in `portable/copy2-delivery-gate/` | Current source counts: 59 custody/runtime + 10 task-engine parity + 11 evidence-anchor + 28 daily model = 108 test methods | Workflow runs these suites and repeats from a clean source snapshot; do not infer a current PASS from test count |
| Standalone event/time-anchor model | `portable/event-anchor-contract/` | Synthetic append-only event, independent time and two-phase handoff contracts | 18 + 11 = 29 source test methods; no private event stream |
| Asset identity verifier | `scripts/asset_identity_verify.py`, `tests/test_asset_identity_verify.py` | Binary and pixel identity checks for image assets | 9 source test methods; not proof of any private asset delivery |
| Daily schedule configuration | `config/palang_daily_schedule.json` | One public synthetic schedule source and Mother temporal-root pointer | Current base entries: A 00:01, B 01:01, C last-configured 22:59; activation marks A/B active and C paused pending owner time |

## 3. Current schedule — read the machine-readable source

The current LAB configuration is `config/palang_daily_schedule.json`:
- Timezone: Asia/Tehran.
- Base phase entries: A 00:01, B 01:01, C 22:59.
- Activation state: A ACTIVE; B ACTIVE; C `time: null`, `PAUSED_PENDING_OWNER_TIME`; 22:59 is last-configured metadata only.
- The C gate requires qualifying B evidence and at least 60 full minutes after B's actual qualifying completion.
- A scheduler trigger alone is not task assignment, execution, RESULT, quota use, delivery or ACK.

Some older prose in the repository described B=06:00 or C=16:00 and is historical. The current JSON config and its `phase_activation` block take precedence. Do not change scheduler times from this tour; only the owner may change the existing canonical schedule through its existing process.

## 4. Test inventory versus test results

These are current source test-method counts read from the test files:
- Task lifecycle: 14.
- Public daily scheduler: 32.
- Host-2 PR gate: 10.
- Asset identity: 9.
- Copy2 portable synthetic suites: 108 total (59 + 10 + 11 + 28).
- Standalone event/time-anchor suites: 29 total (18 + 11).

A test method existing in source is not a test result. A workflow configured in YAML is not proof that it ran. A historical PASS applies only to its exact historical tested SHA. For every change, inspect the current run, tested SHA, job steps, conclusion and clean-snapshot result. If the run failed before any step, classify it as infrastructure/runner unknown, not as a Python assertion failure and not as PASS.

The public model and Copy2 portable suites validate synthetic contracts only. They do not prove private RAHM runner availability, real ChatGPT transport, GPR, delivery, receiver ACK, owner ACK, production quota or private P0 closure.

## 5. Existing continuity and recovery documents

Read in this order:
1. `docs/0.0/anchors/PALANG-HOST-002-ENTRY-AND-COMMON-ROOT-ADDENDUM-20261225-001.md`
2. `docs/0.0/anchors/PALANG-COMMON-ROOT-RECONCILIATION-20261212-001.md`
3. `docs/0.0/anchors/PALANG-0.0-CONTINUITY-RESUME-PROTOCOL-20261214-001.md`
4. `docs/0.0/anchors/PALANG-GOLDEN-FLOURISHING-OWNER-RETURN-DOCK-20261217-003.md`
5. The live LAB README and the host's own open PRs.

The Golden Bloom child return point PR #111 was merged on 2026-12-18; the file is on LAB main. Do not describe that item as still awaiting PR #111.

## 6. Historical Host-002 admission snapshot — before Write acceptance

- Display name in registry: Mohammad Hassan Vaziri.
- Host ID: `PALANG-HOST-002-66e938b0b97f`.
- First experiment ID: `PALANG-EXP-001-9e0a350edc62`.
- GitHub username: null / not verified.
- Collaborator Write invitation: pending owner action.
- Invitation acceptance: not verified.
- ChatGPT GitHub OAuth: owner reports the app connection has been enabled; Host-002 must authorize their own GitHub identity and test the actual available read/write scope.
- Live LAB Main ruleset was directly fetched on 2026-12-25: ID 28352035, name COPY3-LAB-MAIN-PROTECTION, enforcement active on refs/heads/main; it requires PR-based updates and Code Owner Review, prohibits deletion/non-fast-forward, and allows merge/squash/rebase. This confirms Main protection rules, not Host-002 membership or acceptance.

## 7. Recommended Host-002 workflow

1. Read the quick start and this map.
2. Sign in to the host's own GitHub account and send Ahmad the exact public username.
3. Accept the LAB Collaborator Write invitation when it arrives.
4. Connect that same GitHub account to the host's own ChatGPT account.
5. Ask the GPT to read the live public LAB README and explain the architecture before changing anything.
6. For an independent project, create a clearly separated LAB folder with README, scope, architecture, synthetic-data boundary and tests.
7. After Collaborator Write is accepted and verified, work across the full LAB repository on a feature branch, implement a meaningful independent project increment with tests/evidence, open a PR to LAB main, and merge eligible PRs only when actual GitHub permissions and the active ruleset allow it. Do not pause ordinary low-risk LAB work for a separate owner approval per file or task; sensitive architectural/security changes remain owner-controlled.
8. After disconnect, recover from current main, this map, the common-root addendum, the continuity protocol and the host's open PR history. Never guess inaccessible private state.

No host credential or owner private data belongs in this public package.


## 8. Historical admission and Main-rule reconciliation — 2026-12-25

The live registry still records username null, owner invitation pending, acceptance not verified, and private repository access false. The exact public username, invitation, acceptance and the host's own OAuth connection remain distinct steps. Public read access is not proof of Write.

The LAB ruleset was independently fetched at https://api.github.com/repos/ahmadnezhadhosseini64-cloud/palang-footprint-lab/rulesets/28352035 on 2026-12-25. It is active for refs/heads/main, requires Pull Requests and Code Owner Review, restricts deletion and non-fast-forward, and permits merge, squash or rebase. No bypass actor is configured. The ruleset does not prove that Host-002 has accepted an invitation.


## 9. Host-002 authoritative collaboration package — current source alignment

The current LAB host-specific authority files are:
- HOST-002/CONTRIBUTION-CONTRACT.md — repository-wide Collaborator Write contract and two-way collaboration.
- HOST-002/START-HERE.md / HOST-002/README.md — direct admission steps and independent LAB work authority.
- HOST-002/authorized-tasks.json — non-blocking status record; it explicitly says no task/path allowlist and no per-change owner approval are required. It is not an allowlist and is not read by the PR safety scan.
- HOST-002/participants/mohammad-hassan-vaziri/CHATGPT-STARTER-PROMPT.md — the participant's direct GPT-6 instructions.
- HOST-002/participants/mohammad-hassan-vaziri/INVITATION-MESSAGE.md and FIRST-REPLY-TEMPLATE.md — human identity/invitation checkpoints.
- HOST-002/participants/mohammad-hassan-vaziri/PROPOSAL-INTAKE.md — optional fallback text relay only; not a gate and not a substitute for direct GitHub engineering.

After effective Write is verified, Host-002 does not wait for Task assignment or per-change approval for ordinary LAB work. It may independently modify existing code/docs/tests/workflows or start new public LAB projects. Main integration remains PR-based under the live ruleset; sensitive governance/security/canonical changes remain owner-controlled.


## 10. Authoritative admission correction — 2026-12-27

This section supersedes the older Host-002 username/invitation state in Sections 6 and 8 for current operations. Earlier entries remain historical snapshots and are not rewritten.

### Current identity and invitation state
- Repository owner type: `User` (personal account), not an organization.
- Repository: `ahmadnezhadhosseini64-cloud/palang-footprint-lab` (public).
- Host account: `mohamadhaanvaziri-wq`.
- Host ID: `PALANG-HOST-002-66e938b0b97f`.
- Owner-provided Settings read-back: `Pending Invite`; `Awaiting mohamadhaanvaziri-wq’s response`; one invitation, zero accepted collaborators.
- Current stage: invitation sent; acceptance pending. Do not repeat username collection or resend the invitation.

### Correct GitHub permission interpretation
GitHub's official personal-account repository guide documents the Add people → select account → Add NAME to REPOSITORY workflow. It does not show an organization-style role selector for this flow. After accepting, a personal-repository collaborator can pull (read) and push (write). The expected post-acceptance collaborator permission is therefore `write`.

The earlier collaborator permission endpoint read-back returned `read`. Do not interpret that as the permission attached to the pending invitation: the collaborator-permission endpoint checks effective collaborator role; the separate open-invitations endpoint returns the invitation object and its `permissions` field. The current connected GitHub tool could not fetch the open-invitations endpoint, so that invitation metadata remains `NOT_DIRECTLY_READ`. Effective `write` must still be verified after acceptance, followed by the independent first-write test.

### Next human action and remaining proof
1. Mohammad Hassan signs in as `mohamadhaanvaziri-wq`.
2. He accepts the pending LAB invitation from GitHub Notifications or the invitation email.
3. The owner/Palang-Yaar independently re-reads collaborator membership and permission; expected value: `write`.
4. The host separately authorizes GitHub in his own ChatGPT account.
5. The host completes the first-write branch/commit/PR proof in `HOST-002/FIRST-WRITE-VERIFICATION.md`.

GitHub OAuth is not repository membership. Public read visibility is not Write. A successful collaborator invitation is not proof of acceptance or first-write capability. Mother, RAHM/Copy2 and MASTER remain private and inaccessible to Host-002.

Official references:
- Invitation flow: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/repository-access-and-collaboration/inviting-collaborators-to-a-personal-repository
- Personal repository collaborator permissions: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/repository-access-and-collaboration/permission-levels-for-a-personal-account-repository
- Repository invitation API: https://docs.github.com/en/rest/collaborators/invitations
- Collaborator permission API: https://docs.github.com/en/rest/collaborators/collaborators#get-repository-permissions-for-a-user



## 11. Current verified Host-002 connection and first-write receipt — 2026-12-27

This section is the latest operational read-back and supersedes the pending-invitation wording in Sections 6, 8 and 10. Those sections remain preserved as dated historical snapshots.

- GitHub account: `mohamadhaanvaziri-wq`; Host ID: `PALANG-HOST-002-66e938b0b97f`; experiment ID: `PALANG-EXP-001-9e0a350edc62`.
- Fresh effective collaborator permission read-back: `write`. Repository metadata read-back: `pull=true`, `push=true`, `admin=false`, `maintain=false`.
- Successful first-write evidence: branch `host-002/first-write-proof-20261227`; commit `fa009a245d862710a8efc174d07c368a84a20167`, author/committer `mohamadhaanvaziri-wq`; proof file `HOST-002/participants/mohammad-hassan-vaziri/proofs/first-write-proof.md`.
- PR [#197](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint-lab/pull/197) is CLOSED / MERGED by squash. GitHub reports merge time `2026-12-27T07:50:49Z`; merge commit `5ecdd7542370ce63dda8245c56808cbd36f69beb`. Direct post-merge `main` read-back matched that SHA. Main remained protected; integration occurred through the PR, not a direct push.
- Effective Collaborator `write` for `mohamadhaanvaziri-wq` and the account-attributed first write are evidenced by the permission read-back and PR #197. This is not Admin authority. Mother, RAHM/Copy2 and MASTER remain outside Host-002 scope.
- Independent application time observation after permission/PR/commit read-back: `2026-12-27T11:09:49+03:30` (UTC `2026-12-27T07:39:49Z`; Europe/Berlin `2026-12-27T08:39:49+01:00`). This is not a cryptographic TSA timestamp.
- Application/unit tests: `NOT RUN`. The PR safety scan workflow completed successfully (run `52076449996`); the separate runner probe (`52076449986`) confirmed hosted-runner allocation only. The post-merge source evidence is recorded in [PALANG-HOST-002-CONNECTION-FIRST-WRITE-ANCHOR-20261227-001](docs/0.0/anchors/PALANG-HOST-002-CONNECTION-FIRST-WRITE-ANCHOR-20261227-001.md).


## 12. Current Main read-back after Host-002 post-merge correction — 2026-12-27

- PR [#201](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint-lab/pull/201) is CLOSED / MERGED by squash.
- GitHub-reported merge time: `2026-12-27T07:58:04Z`.
- Merge commit: `a0e40f7b76c872b729094671235685a6ff9c7f7f`.
- Direct Main read-back confirmed `HOST-REGISTRY.json` blob `339e8dc335e7d4e888ba36c8fbdf152c77cec1f2` and this map blob `125cc8fcf5722e678eb01a1bff4dc19dc882a39b` after merge.
- The PR safety scan run `52077757367` completed successfully, including the changed-file scan step. No application/unit tests were run because this was a documentation/status reconciliation.
- Independent application time observation after PR/Main/file read-back: `2026-12-27T11:28:20+03:30` (Asia/Tehran); not a cryptographic TSA timestamp.
- Scope remained public LAB only. Mother, RAHM/Copy2 and MASTER were not accessed or changed.

This is an append-only continuation of the existing Host-002 return chain; no new root, queue, mission, task, connection, event base or private ledger is created.


## 13. Latest LAB Main read-back — PR #202 — 2026-12-27

- PR [#202](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint-lab/pull/202) is CLOSED / MERGED by squash.
- GitHub-reported merge time: `2026-12-27T07:58:52Z`.
- Merge commit and Main head read-back: `4ba5062efb69c76fea74513e24621f71220e4f41`.
- Direct Main file read-back confirmed the registry, architecture map and existing first-write anchor contain the PR #201 reconciliation receipt.
- Independent application time observation after PR #202/Main/file read-back: `2026-12-27T11:29:00+03:30` (Asia/Tehran); not a cryptographic TSA timestamp.
- Public LAB only. Mother, RAHM/Copy2 and MASTER were not accessed or changed.

This is the latest append-only receipt in the existing Host-002 chain; no parallel root, queue, mission, task, connection, event base or ledger is created.


## 14. Historical PR retirement and current-state authority — 2026-12-27

This section is the current operational rule for old LAB pull requests. It supersedes any older prose, PR body, or proposal branch that appears to describe a still-open or pending state.

### Verified merge chain
- PR #197: CLOSED / MERGED; first-write proof.
- PR #201: CLOSED / MERGED; post-merge status reconciliation.
- PR #202: CLOSED / MERGED; receipt for #201.
- PR #203: CLOSED / MERGED; publication of the #202 receipt.
- Latest Main head after PR #203: `61503646634d8f94e88f105aac7fb6c53bbaa069`.

### Retired stale, unmerged PRs
The following 22 historical PRs were closed, not merged: #193, #192, #135, #119, #118, #117, #104, #61, #59, #43, #28, #24, #23, #22, #10, #8, #7, #6, #5, #4, #3 and #2.

- Each closure received a comment explaining retirement and the revalidation rule.
- No branch or commit was deleted; closure did not merge or discard proposed code.
- A post-closure GitHub open-PR search returned zero results.
- These closed PRs are historical proposals only. Their old base SHA, branch head, review status, descriptions and embedded status claims must never be treated as current Main state, active work, required review, or evidence of a current blocker.

### Permanent LAB PR lifecycle rule
1. Current operational state is derived from live GitHub PR state and direct read-back from `main`, never from an old PR body or historical prose.
2. A merged PR is immutable historical evidence; it is not an outstanding task and must not be reintroduced as open.
3. A closed-unmerged PR is retired history. Its branch may remain for traceability, but it is not an integration candidate.
4. Any work still needed from a retired proposal must be compared with current `main`, selectively reapplied/rebased on a fresh branch, validated at the exact current head, and submitted as a new PR. Reopening an old PR requires explicit owner direction.
5. Never merge an old branch merely because its PR once existed or carried a previous approval/check. Re-run applicable safety checks and current tests against the exact proposed head.
6. This policy applies to public LAB only and grants no access to Mother, RAHM/Copy2 or MASTER.

This is an append-only continuation of the existing Host-002 connection/first-write anchor chain. No new root, queue, mission, task, connection, event base or private ledger is created.


### Independent observation time for the retirement
- Independent application-time observation after closing the 22 stale PRs and after GitHub's open-PR search returned zero results: `2026-12-27T11:33:53+03:30` (UTC `2026-12-27T08:03:53Z`; Europe/Berlin `2026-12-27T09:03:53+01:00`).
- This is an application time observation, not a cryptographic TSA timestamp. GitHub PR/merge timestamps and exact Main commit/blob read-backs remain separate source evidence.
