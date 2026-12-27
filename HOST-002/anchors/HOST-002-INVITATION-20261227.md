# HOST-002 — invitation and admission lifecycle anchor

- Anchor: `PALANG-GOLDEN-FLOURISHING-OWNER-RETURN-DOCK-20261217-003` (continuation; no new root, queue, mission, or event stream)
- Host role: `HOST-002`
- Host tracking ID: `PALANG-HOST-002-66e938b0b97f`
- First experiment ID: `PALANG-EXP-001-9e0a350edc62`
- GitHub account: `mohamadhaanvaziri-wq`
- Repository: `ahmadnezhadhosseini64-cloud/palang-footprint-lab`
- Policy: `HOST-ONBOARDING-POLICY.md`
- Registry: `HOST-REGISTRY.json`

## Independent time anchor and evidence

- Observation timestamp: `2026-12-27T07:29:36+03:30`
- Time source: offset-aware session time read-back.
- GitHub permission read-back: `get_repo_collaborator_permission` for the exact repository and username returned `read`.
- Owner-provided GitHub Settings page showed: `Pending Invite`, `Awaiting mohamadhaanvaziri-wq’s response`, 1 invitation, 0 accepted collaborators.
- Invitation acceptance is therefore **not verified**.
- The permission endpoint's `read` value is recorded as the observed API value while the invitation is pending; it is **not** evidence of the requested Write permission.
- Requested permission under the reusable policy: `write`.
- Write permission verification: **OPEN / NOT VERIFIED**.

## Lifecycle ledger — append evidence as each stage occurs

| Stage | Required evidence | Current state |
|---|---|---|
| 1. Owner selects exact GitHub username | Owner-confirmed username | DONE — `mohamadhaanvaziri-wq` |
| 2. Owner sends collaborator invitation | GitHub Settings invitation row / pending state | DONE — pending invite observed |
| 3. Invitee receives notification/email | Invitee confirmation or notification evidence | NOT VERIFIED |
| 4. Invitee accepts invitation | GitHub acceptance state / collaborator listing | PENDING |
| 5. Membership and permission read-back | Exact permission endpoint returns `write` | OPEN — current read-back is `read` |
| 6. Invitee opens LAB and authenticates as invited account | Host-confirmed access to repository | NOT VERIFIED |
| 7. First controlled branch/commit/PR contribution | Branch, commit SHA, PR URL, checks and review | NOT STARTED |
| 8. Owner reviews and merges under Main rules | Review and merge commit SHA | NOT STARTED |
| 9. Admission closeout | Evidence bundle, timestamps, final permission read-back | NOT STARTED |

## Current decision

Wait for Mohammad Hassan to accept the already-sent invitation. Do not delete, resend, or change the invitation while waiting. Do not describe the host as admitted or Write-enabled yet. Once acceptance is reported, independently re-read collaborator membership and permission. Continue to require the exact result `write` before recording Write as verified.

## Reusable evidence requirements for future hosts

Reuse this same lifecycle and policy for every later host; do not create a parallel admission architecture. For each stage preserve:
- actor and exact GitHub username;
- repository and branch/ref where relevant;
- event/result and status (completed, pending, failed, or not verified);
- independent offset-aware timestamp and source;
- direct GitHub read-back URL or API result where available;
- commit/blob SHA for repository changes, and PR/merge SHA where relevant;
- explicit distinction between owner-reported, host-reported, and independently verified facts.

Public LAB access only. No access to Mother, RAHM/Copy2, MASTER, private ledgers, credentials, or secrets is granted by this process. Follow the existing branch → PR → review → merge practice; do not push directly to `main`.

## Append-only continuation rule

This file is the initial invitation-state anchor for HOST-002. Later acceptance, permission, repository-entry, first-write, PR, review, merge, and closeout evidence must be appended as dated sections or linked immutable evidence. Do not overwrite this initial state or backdate later events.
