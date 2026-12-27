# Reusable host onboarding policy — public LAB

This is the single reusable baseline for independent hosts. Future hosts do not require a new gate, task queue, folder sandbox, fork workflow, or policy redesign.

The repository owner invites each host's own GitHub account as a Collaborator with **Write** permission to `ahmadnezhadhosseini64-cloud/palang-footprint-lab`. The host accepts. No Admin permission is required.

Each new host needs only: (1) a distinct stable tracking ID; (2) their own GitHub username; (3) an owner-sent Collaborator invitation and acceptance; and (4) a registry entry recording identity and invitation state.

No task ID, task allowlist, folder restriction, branch prefix, fork, PR manifest, or per-change authorization is required.

Every admitted host may work throughout the entire public LAB repository: inspect, create, modify, delete, test, document, develop projects, create branches and commits, open/review/comment on PRs, and merge eligible PRs under actual GitHub rules. The required operating practice is branch → PR → review → merge; do not push directly to `main`. The live LAB Main ruleset was directly fetched on 2026-12-25: ID 28352035, name COPY3-LAB-MAIN-PROTECTION, active on refs/heads/main; it requires PR-based updates and Code Owner Review, prohibits deletion/non-fast-forward, allows merge/squash/rebase, and reports no configured bypass actor. This read-back confirms Main controls, not Host-002 membership or acceptance.

Security: this policy applies only to public LAB. Mother, RAHM/Copy2, MASTER, private ledgers, owner raw inputs, credentials, and private secrets remain outside host access. Every host uses their own GitHub identity. The read-only PR safety scan checks changed file bytes for common secret patterns and does not execute contributor code. The owner controls repository ownership, invitations, and all private repositories.

Reuse this policy unchanged for future hosts. Add only each host's stable ID, GitHub username, invitation state, and optional first experiment ID to the registry. Do not create a parallel root, queue, event stream, or separate admission architecture.


## Personal-account invitation mechanics and permission verification

This LAB repository is owned by a GitHub **personal user account** (owner type `User`), not an organization. For a personal-account repository, GitHub documents the invitation flow as: Settings → Collaborators → Add people → choose the exact account → **Add NAME to REPOSITORY**. The documented flow does not include an organization-style role picker. After the invitee accepts, they become a collaborator. GitHub's personal-repository permission model says collaborators can pull (read) and push (write). Therefore, sending the collaborator invitation through the observed Add-people flow is the correct route; the absence of a Write dropdown is not a missing step.

Official references:
- Invitation flow: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/repository-access-and-collaboration/inviting-collaborators-to-a-personal-repository
- Personal-repository permission model: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/repository-access-and-collaboration/permission-levels-for-a-personal-account-repository

### Do not confuse the two permission APIs

- `GET /repos/{owner}/{repo}/invitations` lists open invitations for an authenticated repository administrator. The invitation object includes a `permissions` field that identifies the access level associated with that pending invitation. The endpoint requires the relevant repository administration read permission.
- `GET /repos/{owner}/{repo}/collaborators/{username}/permission` checks the effective permission/role of a collaborator. It is not a read of the pending invitation object. A result from this endpoint must not be used by itself to claim the pending invitation was assigned `read` or `write`.

Official API references:
- Invitations and the invitation `permissions` field: https://docs.github.com/en/rest/collaborators/invitations
- Effective collaborator permission endpoint: https://docs.github.com/en/rest/collaborators/collaborators#get-repository-permissions-for-a-user

### Admission evidence sequence

1. Owner sends the invitation and verifies the exact username appears as **Pending Invite / Awaiting response**.
2. Invitee accepts while signed in as the exact invited GitHub account, using GitHub notifications or the invitation email.
3. Re-read active collaborator membership and effective permission; expect `write` for a personal-repository collaborator.
4. Independently verify a real branch/commit/PR made by the invitee's own GitHub identity.
5. Keep GitHub-to-ChatGPT OAuth separate from repository membership; neither proves the other.

Do not mark acceptance, effective Write, or admission complete before the corresponding read-back. If the pending invitation object cannot be read, record its `permissions` metadata as `NOT_DIRECTLY_READ`; rely on the documented personal-repository collaborator model for the expected post-acceptance permission, then verify the effective `write` result after acceptance.


## Why no Write dropdown is required for a personal-repository collaborator

The current LAB owner is a personal GitHub user account (`owner.type = User`), not an organization. GitHub's official personal-repository guide documents the exact UI flow used by the owner: Settings → Collaborators → Add people → select the exact username → **Add NAME to REPOSITORY**. It does not include an organization-style role picker.

The official Collaborators REST API reference further distinguishes the repository types: the `permission` body parameter for `Add a repository collaborator` is **only valid on organization-owned repositories**, and its documented default is `push`. For personal-account repositories, GitHub defines the collaborator permission model directly: collaborators can pull (read) and push (write). Therefore, for this LAB personal repository, the owner does not have a separate Write dropdown to select; accepting the collaborator invitation is the step that activates collaborator access, and the expected permission is repository-wide Write (Push), not Admin.

Official references:
- Personal repository invitation flow: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/repository-access-and-collaboration/inviting-collaborators-to-a-personal-repository
- Personal repository collaborator capabilities: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/repository-access-and-collaboration/permission-levels-for-a-personal-account-repository
- Add collaborator API; `permission` applies only to organization-owned repositories and defaults to `push`: https://docs.github.com/en/rest/collaborators/collaborators#add-a-repository-collaborator
- Pending invitation object and its own `permissions` field: https://docs.github.com/en/rest/collaborators/invitations
- Effective collaborator permission API: https://docs.github.com/en/rest/collaborators/collaborators#get-repository-permissions-for-a-user

### Admission verification is still mandatory

The owner-visible `Pending Invite / Awaiting response` state proves that the invitation was created and is awaiting the invitee; it does not prove that the invitee accepted or that Write is active. The invitation object's `permissions` field is a separate API field and has not been directly read through the current GitHub connector. After acceptance, verify the accepted collaborator entry and the effective permission, then complete the first-write branch/commit/PR proof. Do not infer successful admission from public read access or from an OAuth connection.
