# PALANG — Common Root Reconciliation (public LAB view)

- Identity: `PALANG-COMMON-ROOT-RECONCILIATION-20261212-001`
- Chain: `POINT-0/GOLDEN → CURRENT-145 → NEXT-051 → POINT-ESKAN → 0.0`
- Mission: `GOLDEN-0.0-UNIVERSAL-DELIVERY-20261203-001`
- Task: `INTAKE-OWNER-DAILY-ENGINE-AUDIT-20261205-001`
- Sole queue: `NEXT-051`
- Connection: `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`

## Four-repository isolation
| Repository | Visibility | Sole role |
|---|---|---|
| Mother (private) | Private | Owner authority, canonical common root, return point, decisions and recovery register |
| RAHM / Copy2 (private) | Private | Production implementation, tests, operational schedule/automations, full-fidelity event custody and execution evidence |
| MASTER (private) | Private | Sanitized architecture/reference mirror |
| LAB / Copy3 `palang-footprint-lab` | Public | Synthetic models, public tests, sanitized examples and host workspace |

Mother is owner-facing authority; RAHM is the private operational source; MASTER is a private sanitized reference; LAB is public synthetic/host workspace only. Shared point ID/path does not imply byte-identical copies.

## Propagation
Common authority/architecture originates in Mother; production implementation and full-fidelity evidence stay in RAHM; MASTER receives sanitized reusable reference; LAB receives public-safe contracts, synthetic models/tests and host material only. Read each destination's live Main before writing; record source commit time, destination SHA/blob SHA and independent read-back. Never copy private Main/branch/PR identifiers, ledger hashes/rows, raw owner INPUT/OUTPUT, credentials, production adapters or private CI evidence into LAB.

## Host workspace and attribution
Host-002 is `mohamadhaanvaziri-wq`, Host ID `PALANG-HOST-002-66e938b0b97f`; effective Write is verified for the entire public LAB only. Future hosts use distinct identities and registry entries.

`HOST-REGISTRY.json` is the single public host/activity register. It records actor, pusher, PR author, merger, commit author/committer, branch and SHAs. Palang-Yaar shares the owner GitHub identity; `Executor:` markers are self-declared claims, not authentication. Owner-account activity remains `OWNER_ACCOUNT_EXECUTOR_UNRESOLVED` unless a separately authenticated execution identity is added. Host-002 is identified by the authenticated login `mohamadhaanvaziri-wq`.

## Main controls
Live Ruleset `COPY3-LAB-MAIN-PROTECTION` ID `28352035` is active on Main with `deletion` and `non_fast_forward` only; no PR requirement and no bypass actors. Direct fast-forward Main push is owner-authorized for Host-002. Future hosts need separate authorization; otherwise use branch/PR.

## Daily engine boundary
LAB task-engine/scheduler files are synthetic models and fixtures only, not the live A/B/C operational schedule or production scheduler. Live engine, schedule, automations and canonical ledger remain private in RAHM. LAB tests validate public synthetic behavior only.

Keep the existing chain and sole NEXT-051 queue. Re-read sources, preserve failures and append evidence to existing records. No parallel root, queue, ledger or event stream.

`OPEN_END = TRUE`


## Attribution correction — LAB PR #198 and connector-session evidence — 2026-12-27

LAB PR #198 is the owner-account post-merge reconciliation after Host-002 PR #197. Its PR author, merger, and all eight commit author/committer identities are the owner GitHub account. The branch name contains `palang-yar`, but that is a self-declared claim, not independent identity proof; classify it as `OWNER_ACCOUNT_EXECUTOR_UNRESOLVED`, not Host-002. It is backfilled in `HOST-REGISTRY.json` as `historical:LAB-PR-198` with source SHAs and Main read-back.

The existing `authorized-tasks.json` records `WRITE_CAPABILITY_OBSERVED_IN_CURRENT_CONNECTED_SESSION`. Preserve this as a Host-002-session observation; the owner session has not independently reverified the separate ChatGPT connector. GitHub Collaborator Write is separately proven by permission API and PR #197. Do not conflate these two capabilities.


## Owner-directed repository numbering and PR.MV.v1 — 2026-12-27T18:43:16Z / 2026-12-27 22:13:16 +03:30

Permanent numbering: (1) Mother — sole owner repository, first destination for owner INPUT, canonical root and decision authority; (2) MASTER — private curated architecture/reference; (3) RAHM/Copy2 — private engineering executor, production implementation and full-fidelity ledger; (4) LAB/Copy3 — public think-tank, synthetic laboratory and host workspace. The safe promotion sequence is 4 discovery → 3 implementation → 2 curated architecture → 1 owner verification and root anchoring. Owner INPUT always enters 1 first. LAB has no authority over the private repositories.

PR.MV.v1 is the LAB owner-facing read-only review envelope. Every PR uses .github/PULL_REQUEST_TEMPLATE.md and CODEOWNERS requests owner review. The owner reads diff/metadata and replies in the PR thread; no contributor code is run merely because a PR arrived. Non-PR questions and decisions use .github/ISSUE_TEMPLATE.md; owner replies in the same issue. Both channels are public and accept sanitized content only. Gmail is a secondary channel pending owner connection and address verification; no email automation is active.

Live Ruleset 28352035 currently protects deletion and non-fast-forward only; it does not enforce PR-only or owner approval. Host-002 direct fast-forward Main push remains previously owner-authorized. CODEOWNERS routes review but does not enforce a merge block. A direct Main push bypasses PR.MV review. This is a recorded limitation; it must not be described as a hard security gate.

No LAB PR, Issue, scan result, review request or merge automatically authorizes promotion. Any private promotion requires separate read-before-write in repositories 3, 2 and 1, exact SHA/diff, privacy review, test evidence, independent source/read-back times and append-only receipts in the existing root/NEXT-051. No parallel root, queue, event ledger or register is created.


## Stable LAB Owner Inbox pointer — 2026-12-27T18:50:55Z / 2026-12-27 22:20:55 +03:30

The public read-and-reply channel for Host-002 and future LAB hosts is Owner Inbox Issue #222: https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint-lab/issues/222. PR-specific communication remains in each PR conversation under PR.MV.v1. These are public, non-executable surfaces; only sanitized content is permitted. No private repository write or promotion is implied.


## Public LAB workflow least-privilege correction — 2026-12-27T18:56:45Z / 2026-12-27T22:26:45+03:30

A security audit found that the former public activity workflow had contents:write + pull_request_target and the GPR receiver had issues:write + pull_request_target. Both privileged paths are removed: the activity workflow is now push-only/read-only and cannot update HOST-REGISTRY; the GPR ACK workflow is deleted while GPR remains OFF. Existing receipts remain preserved. Future public host activity receipts are manually appended only after independent GitHub API read-back and source/hash/time verification.

The LAB Host-2 PR scanner now rejects privileged triggers, write token scopes, secrets references, credential persistence and unpinned third-party Actions in changed workflows. It is defense-in-depth, not a merge gate. The live Ruleset still does not require PRs or owner approval; direct fast-forward Main remains previously owner-authorized. This residual risk is explicit and not masked by CODEOWNERS.
