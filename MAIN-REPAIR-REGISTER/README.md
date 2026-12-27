# Main Repair Register

**Purpose:** Public-safe, append-only parking point for LAB changes that are intended for `main` but could not yet be merged or verified. This is not a new project root, queue, or mission.

**Canonical return point:** `PALANG-GOLDEN-FLOURISHING-OWNER-RETURN-DOCK-20261217-003`  
**Canonical file:** `docs/0.0/anchors/PALANG-GOLDEN-FLOURISHING-OWNER-RETURN-DOCK-20261217-003.md`  
**Main at this register's base:** `20a765efbff8e05526e07931a9d59cd83dcff2b4`  
**Anchor blob on Main:** `d1b8fe1197b046ae28291c95e98a0e826fea642d`

## Register rules

- Append one numbered record for every blocked or incomplete LAB Main-bound item. Do not overwrite or delete history.
- Current operational status comes from live GitHub PR state and exact Main read-back, not historical PR descriptions.
- A merged PR is a resolved publication record; a closed-unmerged PR is a retired proposal, not an active blocker.
- Before a retry or re-promotion, compare the proposed work with current Main and validate the exact new head.
- Keep public records synthetic/sanitized. No private RAHM rows, private owner payloads, credentials, or private logs.

## Current snapshot — 2026-12-27

- PR #206 published the open-ended Golden Flourishing return-point update to LAB Main by squash.
- GitHub-reported merge time: `2026-12-27T08:14:54Z`.
- Main commit: `20a765efbff8e05526e07931a9d59cd83dcff2b4`; anchor blob: `d1b8fe1197b046ae28291c95e98a0e826fea642d`.
- The PR safety scan and hosted-runner diagnostic probe completed successfully. No application/unit tests are claimed for this documentation-only update.
- The previous retirement pass closed 22 stale unmerged PRs; branches/commits were retained. No open LAB PRs were returned at the last live search before this register branch was created.

## Open records

**None confirmed at this snapshot.** Recheck live Main and open PRs at every update. Add a numbered record here as soon as any Main-bound item is blocked by checks, permissions, review, runner availability, or a required owner decision.

## Resolved records

### LAB-MAIN-REPAIR-20261227-001 — Golden return point published
- **Status:** RESOLVED / MERGED.
- **Source PR:** #206 — https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint-lab/pull/206
- **Merged Main:** `20a765efbff8e05526e07931a9d59cd83dcff2b4`.
- **Read-back:** the existing canonical anchor was fetched from Main; `OPEN_END = TRUE` confirmed.


## Additive independent current-state reconciliation — 2026-12-27

**Independent observer time:** `2026-12-27T12:15:29+03:30` (Asia/Tehran) / `2026-12-27T08:45:29Z` (UTC) / `2026-12-27T09:45:29+01:00` (Europe/Berlin). This is an application time observation, not a cryptographic TSA timestamp.  
**Main at observation:** `15ae4fd7f919520a281894445ad7e19cf0155bb1` (GitHub source commit time `2026-12-27T08:40:10Z`).  
**Main Repair Register blob before this append:** `67ecd8c567bf3b9d0956138b066c5fc19949154a`.  
**Open PR search after retiring duplicate PR #209:** 0 PR(s) returned by GitHub.

### LAB-MAIN-REPAIR-20261227-001 — Golden return point published
- Remains `RESOLVED / MERGED` by PR #206 at `2026-12-27T08:14:54Z`, Main SHA `20a765efbff8e05526e07931a9d59cd83dcff2b4`; anchor blob `d1b8fe1197b046ae28291c95e98a0e826fea642d`.
- The Main Repair Register folder itself was subsequently published by PR #207. Current Main contains this file at `MAIN-REPAIR-REGISTER/README.md`.
- Duplicate PR #209, which proposed a second path for the same register, is `CLOSED / UNMERGED`; no merge was performed and its branch/commit remain retained. Further updates go into this existing Main register only.
- PR safety scan/runner evidence for #206 passed; the folder is documentation-only. No application/unit tests are claimed.

### Current LAB disposition
- No open PRs were returned by GitHub at this observation.
- No current blocked Main-bound LAB PR is confirmed. Recheck live Main and open PRs at every update.
- Public-only/synthetic evidence boundary continues. This folder does not grant Host-002 access to private repositories.
- `OPEN_END = TRUE`: keep this register append-only and available for future blocked items.


## Latest live LAB Main reconciliation — 2026-12-27T12:25:18+03:30

**Observer time:** `2026-12-27T12:25:18+03:30` / `2026-12-27T08:55:18Z` / `2026-12-27T09:55:18+01:00` (application-time observation, not TSA).  
**Current LAB Main:** `029480184ba7d3851b8bc7df26f5be99b613dcf7`; source commit time `2026-12-27T08:46:53Z`.  
**Register blob on current Main:** `8d22fee60c16f7a2cbb4ce346476c63898760086`.  
**Golden Return Dock blob on current Main:** `d1b8fe1197b046ae28291c95e98a0e826fea642d`; `OPEN_END = TRUE`.

### Live PR and repair status

- Open PR search returned **0** results at this observation.
- PR #210 is merged and retained as publication history.
- PR #209 remains closed/unmerged duplicate history; no branch or commit is claimed deleted.
- No currently open LAB PR is confirmed as blocked. Re-scan on every continuation because this result is time-bound.
- The one canonical folder remains `MAIN-REPAIR-REGISTER/README.md`; add future blocked Main-bound work there only.

### Public-only restriction

Keep LAB content synthetic/sanitized. No private RAHM event rows, owner raw inputs, private hashes, private CI logs or credentials. Host-002 scope remains LAB only.

### Disposition

Documentation-only status refresh. No application test or private-engineering validation is claimed. Keep this register OPEN_END / append-only and use the exact current Main SHA as the next comparison base.



---

## Owner authorization — HOST-002 direct Main contribution boundary — 2026-12-27

**Independent observer sample:** 2026-12-27T11:15:38.632Z / 2026-12-27T14:45:38.632+03:30 / 2026-12-27T12:15:38.632+01:00. Application/runtime observation, not an external cryptographic TSA timestamp. GitHub source commit time and post-merge read-back time must be recorded separately.

### Owner decision
- Owner explicitly authorizes GitHub account `mohamadhaanvaziri-wq` (HOST-002) to make direct commits/pushes to the public LAB repository's `main` without requiring a separate owner approval for each change.
- The authorization is limited to this public LAB repository. It does not grant access to Mother, private RAHM, or private operational data; it does not transfer repository ownership or Admin authority.
- Deletion of `refs/heads/main` must remain prohibited. Force pushes / non-fast-forward updates must remain prohibited. Preserve the active deletion and non-fast-forward protections.
- All contributions must remain attributable through GitHub account, author, committer, commit SHA, source branch/ref, source/merge timestamps and direct Main read-back. Record PR actor and merger separately when a PR is used.
- The public LAB workspace remains sanitized; no private RAHM ledger rows, owner-private payloads, private CI logs, credentials or secrets may be copied into LAB.

### Exact implementation state — do not overstate
- The currently read Ruleset `COPY3-LAB-MAIN-PROTECTION` (ID `28352035`) is active on `refs/heads/main`; it currently includes a `pull_request` rule and therefore still requires PR-based promotion. It also has deletion and non-fast-forward protections, and no bypass actors.
- The owner authorization is recorded, but the Ruleset change that removes only the PR requirement has **NOT YET BEEN APPLIED**. The available GitHub connection in this execution supports Ruleset GET/read-back only, not Ruleset mutation. Therefore direct push to Main is **AUTHORIZED BY OWNER / NOT YET ENABLED BY GITHUB SETTINGS**.
- Required settings outcome: remove the `pull_request` requirement from this Main Ruleset while retaining `deletion` and `non_fast_forward`. Do not add a bypass actor and do not weaken either retained protection. After the change, re-read the exact Ruleset and test the effective permission without attempting to delete or force-update Main.

### Open-ended continuation
This owner directive is appended under the existing Main Repair Register and existing Golden Return Dock. It creates no new root, queue, mission, task, connection, ledger, or event sequence. Keep `OPEN_END = TRUE`. Any failure to apply the GitHub Ruleset change remains an explicit external/settings blocker until independently read back.


## Post-merge verification — HOST-002 owner authorization — 2026-12-27

**Independent observer/read-back time:** 2026-12-27T11:18:14.711Z / 2026-12-27T14:48:14.711+03:30 / 2026-12-27T12:18:14.711+01:00. Application/runtime observation, not an external cryptographic TSA.

- Authorization publication PR #212 is CLOSED / MERGED. Merge SHA and current LAB Main at verification: `bdf36c6a6a0e4a0b67987e9d1e8ebe02d72a3147`; GitHub source commit time: `2026-12-27T11:17:56Z`.
- Direct fetch from Main confirmed this Main Repair Register blob: `2d2dcc9673ac454bdd76e0fe14f3030528e20d2f`.
- Direct fetch from Main confirmed the existing Golden Return Dock blob: `3bcd768d5e4c5afa4e22522c96871d32a91c13e4`; `OPEN_END = TRUE`.
- The owner authorization is present on Main. The Ruleset mutation is still pending and direct Main push is not yet enabled. Public LAB remains sanitized; no private data is copied here.
