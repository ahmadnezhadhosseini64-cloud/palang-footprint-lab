# ثبت‌های محلیِ عمومی که هنوز به Main نرسیده‌اند
# Registered Pending Main Reconciliation — LAB sanitized projection

- Repository role: `PUBLIC_SYNTHETIC`
- Fixed common Return Dock: `PALANG-GOLDEN-FLOURISHING-OWNER-RETURN-DOCK-20261217-003`
- Sole work queue: `NEXT-051`
- State: `OPEN_END = TRUE`; append-only.
- Independent observation time: 2026-12-29T15:14:05+03:30 / 2026-12-29T11:44:05Z. Application/Git-versioned observation; not a cryptographic TSA.
- LAB Main at observation: `1fb5253a85036b5f599d3b9f58b20d2f94af8b37`.

## Authority and purpose

The Mother Return Dock is the single canonical owner-facing cross-repository register. This file is only the public, role-local navigation/status projection for LAB-originated public and synthetic changes. It is not a second canonical inventory, queue, mission, task, ledger or root.

The fixed Return Dock contains the shared rule: every LAB change that does not reach Main, every failed/incomplete registration or edit, every blocked change, and every open/closed-unmerged PR must remain recorded at the fixed point until exact Main read-back or a supported terminal disposition exists.

## Mandatory handling

For every LAB candidate or failed action, preserve the public PR/Issue/branch/path, exact candidate head SHA, exact current LAB Main SHA, base ref, comparison/merge-base and ahead/behind/divergence, changed paths and blob SHAs, source-change time and independent read-back time, public checks/log evidence, exact blocker and next safe action.

On every owner reconnection and each active LAB work session:
1. Re-read live LAB Main, this projection, the fixed Return Dock and the canonical Mother register.
2. Refresh each open PR/head/base/check state. A previous PR state or SHA is not current evidence.
3. Reconcile stale/diverged candidates with current Main using normal history-preserving updates. Never force-push, bypass protection, or merge an untested/stale candidate.
4. When a blocker is removed, return to that same entry, excavate the exact candidate, run required checks, and merge the still-needed safe delta by normal PR when eligible.
5. After a merge or edit, fetch Main and each changed file again. A candidate is not MAIN_VERIFIED until its exact file/blob is independently read back.
6. If LAB cannot accept the change, preserve the precise reason and retry condition in the Mother canonical register; keep this local item open.

## Current LAB open candidates — observation snapshot

Both PRs below target `main`, but both are substantially behind the current Main and must not be merged as-is. The exact candidate heads and runs below were read from GitHub during this observation.

| PR | State | Candidate head | Base at PR | Current comparison to Main | Last update UTC |
|---|---|---|---|---|---|
| [#239 — public timestamp pilot](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint-lab/pull/239) | OPEN / DRAFT / NOT MERGED | `cc79ed885c4a9f3996e75e066d037a38ad7a9b0c` | `8d8c8a74f00aeb83f8c8e68f1eaeff21dc9f357f` | DIVERGED; 6 ahead / 28 behind | 2026-12-28T00:42:08Z |
| [#240 — scoped public OIDC policy](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint-lab/pull/240) | OPEN / DRAFT / NOT MERGED | `25d21fd0be2bb3d8a1b660736b79b309560e98cc` | `8d8c8a74f00aeb83f8c8e68f1eaeff21dc9f357f` | DIVERGED; 4 ahead / 28 behind | 2026-12-28T00:30:00Z |

### Public check evidence and disposition

- PR #239: runner-probe run `52196811622` SUCCESS; Host-2 admission tests `52196811637` SUCCESS; public anchor timestamp run `52196811698` SUCCESS; public safety scan `52196811633` FAILURE. The timestamp-specific check was reported `skipped`. These results apply only to the exact old head above. State: `OPEN_CANDIDATE / DIVERGED / MIXED_CHECKS`. Next safe action: inspect the failed scan, reconcile the branch to current Main without history rewrite, then rerun the complete required checks on the new exact head.
- PR #240: runner probe `52194788942` SUCCESS; Host-2 admission tests `52194788959` SUCCESS; public safety scan `52194788955` SUCCESS. These results apply only to the exact old head above. State: `OPEN_CANDIDATE / DIVERGED / CHECKS_PASSED_ON_STALE_HEAD`. Next safe action: reconcile to current Main, inspect the exact diff and rerun required checks on the new exact head before considering merge.
- Neither PR is merged or accepted in Main. A previous green check on a stale head does not establish current-head acceptance.

## LAB Main Ruleset — external owner dependency pointer

The live Ruleset `COPY3-LAB-MAIN-PROTECTION` ID `28352035` was directly read at this observation. It is active for `refs/heads/main`, but its only rules are `deletion` and `non_fast_forward`; required PR/approval controls are absent and no bypass actor is configured. This is a known owner-side Settings dependency and is tracked in the private Mother canonical Return Dock. Do not put private account/owner details here.

## Privacy boundary

LAB is public. This file may contain only public LAB PRs, public branch/head information, public test results and sanitized policy. Never place private repository identifiers, private PR numbers, private branches/SHAs, owner conversation payloads, private ledger rows, private runner logs, credentials or private source diffs here. The full cross-repository register and owner-only external-action details remain in private Mother.

This file is a missing role-local public projection under the existing fixed point. It creates no separate tracker, queue or root.
