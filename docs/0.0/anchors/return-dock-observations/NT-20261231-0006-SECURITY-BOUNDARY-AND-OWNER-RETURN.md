# NT-20261231-0006 — Public LAB / private Mother security boundary and owner return

Fixed root: `PALANG-GOLDEN-FLOURISHING-OWNER-RETURN-DOCK-20261217-003`  
Sole queue: `NEXT-051`  
Canonical chain: `POINT-0/GOLDEN → CURRENT-145 → NEXT-051 → POINT-ESKAN → 0.0`  
Append-only. No parallel root, queue, task, mission, ledger, Connection or EVT family is created.

## Independent observation time

Application readback: 2026-12-31T01:54:35Z (UTC).  
Equivalent Tehran time: 2026-12-31T05:24:35+03:30.  
This is an application readback timestamp, not a cryptographic TSA timestamp or owner-device clock.

## Security event — LAB public credential consumer removed

The public LAB workflow `.github/workflows/palang-private-mother-ci.yml`, previously identified as workflow ID `475097405`, consumed the repository secret `PALANG_MOTHER_APP_PRIVATE_KEY` and attempted to mint a GitHub App token scoped to private Mother.

LAB PR #297, titled `security: remove private Mother credential consumer from public LAB`, was merged by squash after the expected PR head was checked.

- PR: https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint-lab/pull/297
- Merge/Main commit: `0aae9bafcc660e2a1e22941871bc3f1c9bb33c22`
- Main branch was independently fetched after merge and returned this exact SHA.
- The deleted workflow path was then fetched from LAB Main and returned HTTP 404.
- The post-merge Host 2 Admission Gate Unit Tests run was observed as successful: run `52881465946`, commit `0aae9bafcc660e2a1e22941871bc3f1c9bb33c22`.
- No claim is made here that the repository secret was deleted, transferred, or exposed. The secret value was not read.
- No successful execution of the removed credential-consuming workflow is asserted.

## Access boundary readback

The available collaborator-permission readbacks returned `none` for the second host on Mother, RAHM and MASTER, and `write` on public LAB. This proves the checked repository collaborator permission results only; it does not prove that every organization, outside collaborator, GitHub App, deploy key, or account-level route has been audited.

The host's LAB write access still permits changes within LAB's allowed repository scope and can disrupt LAB. It must not confer private Mother access, credentials, or authority to issue Mother operations.

## Private Mother writer path — not yet production-enabled

Mother Main contains the existing `.github/workflows/mother-bounded-writer.yml` and `writer/run_mother_writer.py` path. The workflow is owner-actor/ref guarded and intends to create a bounded one-file PR; the writer code restricts the destination to `docs/0.0/anchors/return-dock-observations/NT-*.md`, refuses overwrite, and does not merge.

Important current limitation: this workflow currently requests `permission-contents: write` and `permission-pull-requests: write` from its App token. Therefore it is not accurate to describe the App as read-only. Its effective safety depends on the exact App installation scope, workflow guard, protected Mother Main, and owner-controlled secret. The production transport and Mother-only App installation are not independently verified; do not enable or dispatch this writer until those checks are completed.

## Owner-dependent migration — open, no secret deletion yet

1. Add the already-created private key as a Repository Secret named `PALANG_MOTHER_APP_PRIVATE_KEY` in the private Mother repository, using GitHub Settings directly. Never paste the key into ChatGPT or a public issue/PR.
2. Verify that Mother Repository Variables contains `PALANG_MOTHER_APP_ID` with the App ID expected by the Mother workflow (`6474526`). If the actual App ID differs, use the actual verified App ID; do not blindly replace it.
3. Independently verify the App installation is restricted to the Mother repository only and has only the minimum required permissions. Because the current writer requests Contents: write and Pull requests: write, do not call it read-only.
4. Only after the Mother secret, App ID, installation scope and private workflow boundary are verified, remove `PALANG_MOTHER_APP_PRIVATE_KEY` from public LAB Repository Secrets.
5. Review LAB ruleset `COPY3-LAB-MAIN-PROTECTION` separately. Current recorded owner instruction is to remove only the `pull_request` requirement while retaining deletion and non-fast-forward protections; no ruleset change was made by this security action. Do not silently change this instruction.

## Fixed status

- LAB public Mother-credential consumer: REMOVED FROM LAB MAIN — verified by merge SHA and 404 readback.
- PR #297: MERGED.
- LAB Repository Secret: STILL NOT VERIFIED DELETED; treat as present/inert and do not run a consumer.
- Mother secret migration: OWNER ACTION OPEN.
- Mother App installation scope and permissions: NOT INDEPENDENTLY VERIFIED.
- Mother bounded writer: PRESENT, but production transport/security prerequisites NOT VERIFIED; DO NOT DISPATCH.
- Host direct collaborator access to private Mother/RAHM/MASTER: checked result `none`.
- Host LAB permission: `write`; LAB-only boundary still requires ruleset/workflow review.
- No claim of complete security, no claim that the host cannot alter LAB, and no claim that all GitHub account-level access paths have been audited.

## Continuation instruction

On owner reconnect, resume under this same fixed root and sole queue. First re-read current Main heads, this NT-0006 record, the Mother bounded-writer workflow, the LAB secret migration status if accessible, Mother App installation/permissions, and LAB ruleset. Do not ask the owner to repeat completed work. Do not request a new private key unless rotation is proven necessary. Keep the key value out of chat and public repositories.

