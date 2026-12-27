# Host-002 architecture tour — public LAB scope

This is a public sanitized map of LAB only, not private production evidence.

## Four repositories
- Mother — private canonical owner root and decision authority.
- RAHM / Copy2 — private production implementation, operational schedule/automations, full-fidelity ledger and execution evidence.
- MASTER — private sanitized architecture/reference mirror.
- LAB / Copy3 — public synthetic models, tests, sanitized examples and host workspace.

Host-002 and future hosts receive LAB-only access.

## Host-002 live state
- GitHub: `mohamadhaanvaziri-wq`; Host ID `PALANG-HOST-002-66e938b0b97f`.
- Effective Collaborator Write verified.
- First account-attributed branch/commit/PR: PR #197, merged.
- Owner authorization for direct Main contribution: active; Ruleset permits normal fast-forward pushes and retains deletion/non-fast-forward protection.
- Direct Host-002 Main push: not yet observed.
- Full LAB workspace; no task allowlist, folder sandbox, fork, branch prefix or per-change approval.
- Activity receipts use existing `HOST-REGISTRY.json`.

## Public synthetic components
- Host safety scan: `HOST-ONBOARDING-POLICY.md`, `.github/workflows/host2-pr-gate.yml`.
- Task lifecycle model: `task_engine_model/task_lifecycle.py`.
- Scheduler model: `task_engine_model/daily_scheduler.py`, `config/palang_daily_schedule.json`.
- Portable model: `portable/copy2-delivery-gate/`.

LAB schedule values are test fixtures, not the live A/B/C operational schedule. Live operational engine, schedule, automations and canonical ledger remain private in RAHM. LAB tests do not prove production execution, delivery or ACK.

## Main and attribution
Live Ruleset `COPY3-LAB-MAIN-PROTECTION` ID `28352035`: active; deletion/non-fast-forward only; no PR requirement; no bypass actors. Host-002 direct Main push is owner-authorized. Future hosts need separate authorization.

Host-002 is identified by authenticated GitHub login `mohamadhaanvaziri-wq`. GitHub actor, PR author, merger and commit author/committer are the attribution evidence. `Executor:` markers are self-declared claims, not authentication. Owner-account activity remains `OWNER_ACCOUNT_EXECUTOR_UNRESOLVED` because Palang-Yaar shares the owner connection. The workflow checks out trusted Main only and never executes contributor code. Main-push receipt path has one verified run; PR-lifecycle receiver is still unverified due pre-step startup failures.


## Owner-facing message bridge and numbered repository authority — 2026-12-27T18:43:16Z / 2026-12-27 22:13:16 +03:30

Repository numbering: 1 Mother (sole owner repository and first owner INPUT destination); 2 MASTER (private curated architecture); 3 RAHM/Copy2 (private execution and full-fidelity ledger); 4 LAB/Copy3 (public think-tank, synthetic test lab and host workspace). The safe promotion route is 4 discovery → 3 implementation → 2 architecture curation → 1 owner verification and common-root anchoring. Host-002 has access only to 4.

Every LAB PR uses PR.MV.v1 from .github/PULL_REQUEST_TEMPLATE.md and requests owner review through .github/CODEOWNERS. The owner reads it as untrusted public content and replies in the PR conversation; opening it never runs code. Non-PR questions use .github/ISSUE_TEMPLATE.md and are answered in the same public issue thread. Full contract: HOST-002/OWNER-INBOX-PROTOCOL.md.

The live Ruleset still only blocks deletion and non-fast-forward. It does not enforce PR-only or owner approval; direct fast-forward Main pushes by Host-002 remain previously owner-authorized. CODEOWNERS is notification/routing, not an enforcement boundary. No automatic transfer from LAB to any private repository exists.
