# Reusable host onboarding policy — public LAB

This is the single reusable baseline for independent hosts. Future hosts do not require a new gate, task queue, folder sandbox, fork workflow, or policy redesign.

The repository owner invites each host's own GitHub account as a Collaborator with **Write** permission to `ahmadnezhadhosseini64-cloud/palang-footprint-lab`. The host accepts. No Admin permission is required.

Each new host needs only: (1) a distinct stable tracking ID; (2) their own GitHub username; (3) an owner-sent Collaborator invitation and acceptance; and (4) a registry entry recording identity and invitation state.

No task ID, task allowlist, folder restriction, branch prefix, fork, PR manifest, or per-change authorization is required.

Every admitted host may work throughout the entire public LAB repository: inspect, create, modify, delete, test, document, develop projects, create branches and commits, open/review/comment on PRs, and merge eligible PRs under actual GitHub rules. The required operating practice is branch → PR → review → merge; do not push directly to `main`. The live LAB Main ruleset was directly fetched on 2026-12-25: ID 28352035, name COPY3-LAB-MAIN-PROTECTION, active on refs/heads/main; it requires PR-based updates and Code Owner Review, prohibits deletion/non-fast-forward, allows merge/squash/rebase, and reports no configured bypass actor. This read-back confirms Main controls, not Host-002 membership or acceptance.

Security: this policy applies only to public LAB. Mother, RAHM/Copy2, MASTER, private ledgers, owner raw inputs, credentials, and private secrets remain outside host access. Every host uses their own GitHub identity. The read-only PR safety scan checks changed file bytes for common secret patterns and does not execute contributor code. The owner controls repository ownership, invitations, and all private repositories.

Reuse this policy unchanged for future hosts. Add only each host's stable ID, GitHub username, invitation state, and optional first experiment ID to the registry. Do not create a parallel root, queue, event stream, or separate admission architecture.
