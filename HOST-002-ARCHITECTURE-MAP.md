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
