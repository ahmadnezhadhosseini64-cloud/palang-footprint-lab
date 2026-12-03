# Copy3 — Read-only inherited host contract

**Authority:** derived from POINT-0/GOLDEN. This is a limited reference packet, not a clone of the canonical repository and not a new root.
**Source:** private RAHM owner baseline and the POINT-0/GOLDEN three-surface boundary.
**Intended use:** public read-only reference for external hosts assigned work in Copy3.

## Inherited invariants

- The only governing root is `POINT-0/GOLDEN`; all work remains attached to its existing lineage and the sole active queue `NEXT-051`.
- The owner is the final authority for admission, mission scope, acceptance, and promotion.
- Copy3 is the only external-host work surface. **Public proposal submission is open:** any contributor may submit a PR without prior owner admission or a Message 1/Message 2 exchange. This does not grant contributor PL access, private-repository access, secrets or canonical write permissions.
- **Assigned host execution is separately owner-gated:** a host asked to perform a bounded mission must complete Message 1, receive an owner-approved Message 2, work only in its own fork/allowlisted Copy3 paths, and return a PR.
- Copy1, Copy2, canonical MAIN/MASTER, Core, and private RAHM are not host workspaces. No credentials or access are granted to them.
- RAHM is private and owner-only. It is used by Palang and the owner for internal continuity, evidence, experiments, validation, and recovery.
- No automatic Copy3/Fork → Copy2/MAIN/MASTER/RAHM transfer or promotion exists.

## Read-only reference rule

This file and the protected Copy3 control plane are reference-only for an external host. The canonical upstream copy is read through public GitHub access; the host receives no upstream write credential. A fork is an isolated proposal workspace, not authority to alter the upstream reference. PR CI rejects changes to protected reference/control paths.

Protected paths for host proposals:
- `.github/workflows/`
- `workspace/host-entry-gateway/reference/`
- `workspace/tests/`
- `workspace/host-entry-gateway/gateway.py`

The path guard is a CI check, not a substitute for branch protection or repository permissions. The owner must independently enforce PR-only updates, force-push blocking, deletion restriction, and no host bypass on the intake branch.

## Mission contract

Every mission must bind exact POINT-0/GOLDEN source identity, this packet's SHA, Copy3 repository/base SHA, fork/branch, allowed writable paths, forbidden paths, tests, and owner stop/review conditions. Identity declarations are not authentication. Message 1 is identity/capability intake only and must state `DECLARED_NOT_AUTHENTICATED` and `work_started=false`. Message 2 is withheld until owner review and acceptance. This is required for an assigned execution mission, not for an ordinary public proposal PR.

## Evidence and closure

A completed proposal needs exact 40-character commit SHA, executed test commands and exit codes, CI evidence on the exact PR head, independent read-back, known limitations, and recovery/rollback information. Missing proof means OPEN / NOT VERIFIED.

## Security limitation

A public reference can be read by anyone. The host cannot be individually authenticated merely because it reads this file. Provider-level permissions and branch rules remain the security boundary; prompt text alone is not access control.
