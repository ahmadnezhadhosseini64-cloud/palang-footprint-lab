# Owner-facing intake and read-only review protocol — PR.MV.v1

Status: public LAB contract; sanitized; non-executable.

## Four-repository authority

1. Mother (repository 1, future-ai-palang-footprint) is the owner's only canonical repository. Owner INPUT enters here first. It owns the shared root, decisions and permanent return point.
2. MASTER (repository 2, future-ai-palang-footprint-master) is the private curated architecture/reference layer.
3. RAHM / Copy2 (repository 3, palang-footprint) is the private engineering executor, production code/schedule and full-fidelity event ledger.
4. LAB / Copy3 (repository 4, palang-footprint-lab) is the public think-tank, synthetic test laboratory and host workspace. It is not an owner repository and has no promotion authority.

Promotion order: identify a proposal in LAB (4) → independently implement/reconcile in RAHM (3) → curate the sanitized architecture in MASTER (2) → owner-controlled verification, registration and common-root anchoring in Mother (1). Owner INPUT starts at Mother (1); the promotion order never reverses owner authority.

## PR.MV.v1 — Pull Request Message & Verification envelope

Every PR opened against LAB Main is a public, untrusted proposal and an owner-readable review item. The .github/PULL_REQUEST_TEMPLATE.md provides the envelope. The .github/CODEOWNERS file requests review by @ahmadnezhadhosseini64-cloud for every PR.

The owner may read the PR diff, metadata, comments, checks and public evidence without executing contributor code. A PR, a review request, a passing scan, or a comment is not an authorization to run code, merge, grant access, or promote changes to any private repository. The owner replies in the PR conversation; the GitHub author identity and PR metadata remain the attribution evidence.

The PR body must include exact head/base SHAs, changed files, purpose, risk, actual test commands/output/exit codes, NOT RUN markers, public evidence links, and the precise owner question/decision. No private SHA/PR/branch, raw owner INPUT/OUTPUT, private ledger rows, credentials, tokens, secrets, private CI output or personal confidential data may be included.

## Owner Inbox — non-PR communication

Use the single GitHub Issue template at .github/ISSUE_TEMPLATE.md for a question, concern, blocker, architecture proposal or owner decision that does not need a code PR. The owner reads and replies in that issue thread. The issue is public; send sanitized text and public LAB links only. GitHub issue/PR conversations are communication surfaces, not execution channels.

## Email side channel

Gmail is an optional second notification/reply channel. Until the owner connects Gmail and the address/permissions are confirmed, no email has been sent and no mailbox automation is active. When connected, use email as a pointer to the public LAB PR/issue URL plus a short sanitized summary; never forward private repo content, secrets or raw owner data into the public LAB.

## Execution isolation and promotion

- A reviewer opening a PR must not run code, workflows, scripts, notebooks, binaries, or external links supplied by the contributor.
- Public CI results are evidence only for the exact tested head SHA. A workflow startup failure before steps is PRE-STEP INFRASTRUCTURE FAILURE, not PASS or code failure.
- The LAB PR safety scan is read-only and must not be treated as a security guarantee or merge authorization. Its check can be changed by a contributor in a PR; trusted enforcement requires repository-level rules and independent review.
- The live LAB Ruleset currently protects Main against deletion and non-fast-forward only. It does not require PRs or owner approval; the owner previously authorized Host-002 direct fast-forward Main pushes. Therefore a CODEOWNERS review request is notification/routing, not an enforced merge gate, and direct Main pushes do not generate PR review requests. This limitation must remain visible until the owner changes the live Ruleset in GitHub settings.
- No automatic LAB→RAHM/MASTER/Mother merge, copy, dispatch, credential sharing or promotion is permitted. Promotion is a separate owner/Palang-Yaar-controlled read-before-write operation, with exact source SHA, target Main SHA, diff, tests, privacy scan, independent timestamps and read-back.
- Host-002 (mohamadhaanvaziri-wq, PALANG-HOST-002-66e938b0b97f) has LAB-only Collaborator Write. It has no access to Mother (1), MASTER (2), or RAHM (3). Future hosts require distinct identities and explicit LAB-only admission.

## Append-only evidence

Use the existing HOST-REGISTRY.json for public host identity/activity evidence. Use the existing common-root / Return Dock and Mother NEXT-051 Issue #218 for cross-repository owner evidence and retryable failures. Do not create a second root, queue, event ledger or host register. Preserve prior claims and append corrections; never fabricate the executor identity. Record source-change time, independent read-back time, exact SHA/blob, Main-vs-branch state, workflow/run/job IDs, actual outputs and precise retry condition.

## Owner response semantics

Owner replies are one of: ACKNOWLEDGED, QUESTION, DECISION_REQUIRED, APPROVED_FOR_LAB_ONLY, REJECTED, HOLD, or PROMOTION_CANDIDATE. None of these by itself authorizes private-repository writes. Only a separate verified promotion receipt in the private chain can establish that a change reached repositories 3, 2 and 1.


## Stable shared mailbox link — 2026-12-27T18:50:55Z / 2026-12-27 22:20:55 +03:30

The single shared owner-facing mailbox is https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint-lab/issues/222. Add one sanitized comment per non-PR message; the owner reads and replies in that same thread. PR-specific questions stay in the PR conversation. This issue is a communication surface only, not a task queue, execution endpoint, merge authorization or private-repository bridge.


## Privileged workflow removal and manual receipt boundary — 2026-12-27T18:56:45Z / 2026-12-27T22:26:45+03:30

Security correction: the previous public activity workflow had contents:write and pull_request_target; the GPR receiver workflow had issues:write and pull_request_target. Because Host-002 has LAB Write and direct fast-forward Main was previously authorized, a Main contributor could alter a workflow that later ran with a write-capable token. This was an unsafe trust assumption.

The activity workflow is now read-only, Main-push-only, and has contents:read; it emits metadata to the workflow summary and does not commit or update HOST-REGISTRY. The privileged GPR ACK workflow is removed while GPR remains OFF. Existing HOST-REGISTRY receipts are preserved unchanged. Future receipts must be appended manually by the owner/Palang-Yaar only after direct GitHub API source read-back, exact SHA/blob checks, independent time observation and actor-attribution classification. No workflow write token is trusted in the public host workspace.

The Host-2 PR scanner now rejects pull_request_target, workflow_run, repository_dispatch, GitHub token write scopes, write-all, secrets references, persist-credentials:true and unpinned third-party Actions in changed workflow files. It is defense-in-depth only: it is not a hard merge gate while the live Ruleset does not require PR review and Host-002 retains direct Main fast-forward authorization. No code from PRs is executed by the scanner.
