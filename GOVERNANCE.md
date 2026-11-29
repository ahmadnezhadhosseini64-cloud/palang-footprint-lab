# Copy3 governance and authority boundary

## Authority
- Project owner: sole final decision-maker and only authority for transfer/promotion.
- Palang Yaar: technical lead, independent reviewer and evidence auditor; technical clearance is not owner approval.
- Copy3 host: independent executor and proposer, not owner, approver, integrator or administrator.

## Repository access
The host receives public read access to this Copy3 repository and works in its own fork or a specifically assigned isolated Copy3 branch. Do not add an incoming host as a write collaborator on the private Core or RAHM repositories. Do not issue shared host credentials.

## Hard deny list
The host has no access to:
- Copy2, Copy1, Core MAIN, MASTER or POINT-0/GOLDEN write surfaces;
- private RAHM or any private owner-side workspace;
- tokens, secrets, GitHub Apps, deploy keys or private evidence;
- settings, collaborator management, permissions, rulesets, workflows administration, webhooks, infrastructure or account administration.

No exception exists for debugging, tests, recovery or emergencies. The host's PR target is Copy3 only.

## Work and control plane
Substantial code, tests and experiments are allowed in the host's own Copy3 work areas. Architecture, governance, policy, security, host-entry, schemas, CI and validators are protected control-plane references. A proposed change to those areas must be placed as a proposal under `proposals/` and cannot become active through the host's PR.

The CI path validator is a policy check, not the security boundary itself. The actual boundary is separate-repository access, no credentials to private systems and owner-controlled transfer.

## Copy3-to-Copy2 transfer
Host Copy3 PR → owner independent review and tests → Palang Yaar exact-SHA security/technical audit and retest → PL receipt → explicit owner transfer authorization → controlled import into a disposable Copy2 branch → Copy2 regression/integration tests → internal Copy2 PR.

No automatic import, remote write, shared token or cross-repository PR to Copy2 is permitted.

## Public-content hygiene
Only approved, sanitized architecture references, public schemas, templates and non-sensitive fixtures belong here. Never publish raw private chat data, RAHM receipts, internal branch names, tokens, private issue payloads or user-private material. Record redactions without reproducing the removed content.
