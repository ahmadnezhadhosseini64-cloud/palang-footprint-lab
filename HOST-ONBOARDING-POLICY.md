# Reusable host onboarding policy — public LAB

Each host uses their own GitHub identity as a Collaborator in `ahmadnezhadhosseini64-cloud/palang-footprint-lab`. Host-002 (`mohamadhaanvaziri-wq`) has effective `write` verified. Future hosts receive distinct IDs, usernames and registry entries.

An admitted host may work throughout the entire public LAB: inspect, create, modify, delete, test, document, develop projects, create branches/commits, open/review/comment on PRs and merge eligible PRs under actual GitHub rules. No Task ID, allowlist, folder restriction, branch prefix, fork, PR manifest or per-change approval is required for ordinary work. `authorized-tasks.json` is non-blocking, not an allowlist.

## Main policy — security hold pending technical enforcement

Ruleset `COPY3-LAB-MAIN-PROTECTION` ID `28352035` is active on Main. Latest direct Ruleset read-back: only `deletion` and `non_fast_forward`; there is no `pull_request` rule and no required approving review. The live rule therefore still permits a collaborator with Write to push a normal fast-forward directly to Main.

**Owner-directed security hold (2026-12-27):** the prior direct-Main authorization is suspended. Host-002 and all future hosts must use a feature branch and PR only; no direct push to Main is authorized under the current security hold. This is a governance instruction and is **not yet a technical lock**: the collaborator's effective Write permission remains active and the existing Ruleset still does not block a direct fast-forward. Do not describe Main as protected against direct pushes until the Ruleset is updated and read back.

Required Ruleset target:
- Require a pull request before merging Main.
- Require at least one approval and require CODEOWNERS review.
- Dismiss stale approvals on new commits; require approval of the most recent push.
- Require review conversations to be resolved.
- Do not configure bypass actors; retain no-bypass behavior.
- Require the Host-2 PR safety scan and Host-2 gate tests as status checks after they are confirmed stable.

`.github/CODEOWNERS` is review routing only until the Ruleset enforces it. The PR scanner is defense-in-depth, not a Main write barrier. The GitHub connection used in this session exposes Ruleset reads but no Ruleset mutation action; the technical lock remains an external Settings → Rules → `COPY3-LAB-MAIN-PROTECTION` action.

## Privacy
This policy applies only to public LAB. Mother, RAHM/Copy2, MASTER, private ledgers, raw owner INPUT/OUTPUT, credentials, tokens and private secrets remain outside host access. Never copy private hashes, private PR/branch identifiers, production adapters or private CI evidence into LAB.

## Attribution — one existing register
`HOST-REGISTRY.json` is the single host/activity register. A trusted workflow records Main pushes and PR lifecycle events: authenticated event actor, pusher, PR author, merger, commit author/committer logins, branch/ref, exact SHAs, source times and workflow run URL. For a feature branch, activity is captured at PR lifecycle events (including the current head and commit list); an unassociated branch push is not claimed as captured. The workflow checks out trusted Main only and never checks out or executes contributor code.

Host-002 is identified by the authenticated GitHub login `mohamadhaanvaziri-wq`; owner-account actions by `ahmadnezhadhosseini64-cloud` are recorded as owner-account activity. Palang-Yaar uses the owner connection and is not a separate GitHub identity. `Executor: Palang-Yaar` and `Executor: Owner` are retained only as self-declared executor claims; they are not independent authentication and do not override the authenticated GitHub actor. Therefore owner-account activity remains `OWNER_ACCOUNT_EXECUTOR_UNRESOLVED` unless a separately authenticated execution identity is added. No attribution is fabricated or inferred from a claim alone.

Future hosts remain LAB-only and use their own identity. Keep one reusable onboarding policy; no parallel queues or ledgers.

## Operational status of attribution receiver — 2026-12-27

The Main-push capture path has completed one visible-step run with verified Main read-back: `52150111166`. The `pull_request_target` receiver is present and checks out trusted Main only, but its attempts `52150111639`, `52150226589`, `52150339285`, `52150345986` and `52150431603` ended in `startup_failure` before any job or step. This is PRE-STEP INFRASTRUCTURE FAILURE, not a workflow test pass or code failure. Keep PR-lifecycle capture marked NOT YET VERIFIED until a run starts visible steps and writes/read-backs a receipt.

The existing `authorized-tasks.json` records `WRITE_CAPABILITY_OBSERVED_IN_CURRENT_CONNECTED_SESSION`. Preserve that as a session-level observation; it has not been independently reverified from the owner's session. GitHub Collaborator Write itself is separately proven by permission API read-back and Host-002 PR #197. A separate ChatGPT connector is not required for direct GitHub collaboration.


## Owner-facing PR.MV.v1 and communication boundary — 2026-12-27T18:43:16Z / 2026-12-27 22:13:16 +03:30

The owner's permanent repository numbering is: (1) Mother — sole owner repository and first destination for owner INPUT; (2) MASTER — private curated architecture; (3) RAHM/Copy2 — private engineering executor and full-fidelity operational ledger; (4) LAB/Copy3 — public think-tank, synthetic laboratory and host workspace. Promotion order is LAB (4) discovery → RAHM (3) private implementation → MASTER (2) curated architecture → Mother (1) owner verification and common-root anchoring. This promotion order does not transfer ownership or bypass Mother.

Every PR to LAB Main is a public untrusted proposal. The PR template implements PR.MV.v1 (Pull Request Message & Verification); CODEOWNERS requests owner review on every PR. The owner reads the diff and metadata without running contributor code and replies in the PR thread. A review request is notification/routing only, not a required approval. The live Ruleset remains deletion + non_fast_forward only; it has no PR requirement or required owner approval, and Host-002 retains the owner's prior direct fast-forward authorization. Direct Main pushes therefore bypass PR review routing. This is a visible limitation, not an implied security guarantee.

For non-PR questions, decisions, blockers or security concerns, use the public Owner Inbox issue template at .github/ISSUE_TEMPLATE.md; owner replies in the same issue thread. This is a public read-and-reply channel, not an execution or promotion channel. Gmail is a secondary channel only after the owner connects the Gmail integration and confirms the destination address; no email automation or message sending is active before that.

No PR, issue, passing scan, owner comment or public LAB merge authorizes any private write. Private promotion must be separately reviewed and executed through the established route, with read-before-write against each destination Main, exact diff and SHA, privacy checks, test evidence, independent timestamps and read-back. Host-002 remains LAB-only. Preserve the existing common root, Return Dock, NEXT-051 and HOST-REGISTRY; do not create parallel roots, queues or ledgers.


## Public workflow privilege boundary — 2026-12-27T18:56:45Z / 2026-12-27T22:26:45+03:30

No public LAB workflow may use pull_request_target, workflow_run, repository_dispatch, write-capable GITHUB_TOKEN permissions, repository secrets or persist-credentials:true. Third-party Actions must be pinned to full commit SHAs. The host PR scanner checks these conditions on changed workflow files as defense-in-depth; it does not create an enforced merge gate.

The prior activity workflow's contents:write path and the GPR receiver's issues:write path have been removed. The activity workflow is now read-only and push-only; it cannot modify HOST-REGISTRY. GPR ACK automation is disabled/removed while GPR remains OFF. Existing registry receipts are preserved; future receipts are owner/Palang-Yaar manual append-only records after independent GitHub API read-back. Do not treat workflow summaries as canonical receipts or identity proof.
