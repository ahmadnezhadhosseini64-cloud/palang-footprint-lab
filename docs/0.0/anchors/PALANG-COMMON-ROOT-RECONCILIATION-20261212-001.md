# PALANG — Common Root Reconciliation (public LAB view)

- Identity: `PALANG-COMMON-ROOT-RECONCILIATION-20261212-001`
- Chain: `POINT-0/GOLDEN → CURRENT-145 → NEXT-051 → POINT-ESKAN → 0.0`
- Mission: `GOLDEN-0.0-UNIVERSAL-DELIVERY-20261203-001`
- Task: `INTAKE-OWNER-DAILY-ENGINE-AUDIT-20261205-001`
- Sole queue: `NEXT-051`
- Connection: `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`

## Four-repository isolation
| Repository | Visibility | Sole role |
|---|---|---|
| Mother `future-ai-palang-footprint` | Private | Owner authority, canonical common root, return point, decisions and recovery register |
| RAHM / Copy2 `palang-footprint` | Private | Production implementation, tests, operational schedule/automations, full-fidelity event custody and execution evidence |
| MASTER `future-ai-palang-footprint-master` | Private | Sanitized architecture/reference mirror |
| LAB / Copy3 `palang-footprint-lab` | Public | Synthetic models, public tests, sanitized examples and host workspace |

Mother is owner-facing authority; RAHM is the private operational source; MASTER is a private sanitized reference; LAB is public synthetic/host workspace only. Shared point ID/path does not imply byte-identical copies.

## Propagation
Common authority/architecture originates in Mother; production implementation and full-fidelity evidence stay in RAHM; MASTER receives sanitized reusable reference; LAB receives public-safe contracts, synthetic models/tests and host material only. Read each destination's live Main before writing; record source commit time, destination SHA/blob SHA and independent read-back. Never copy private Main/branch/PR identifiers, ledger hashes/rows, raw owner INPUT/OUTPUT, credentials, production adapters or private CI evidence into LAB.

## Host workspace and attribution
Host-002 is `mohamadhaanvaziri-wq`, Host ID `PALANG-HOST-002-66e938b0b97f`; effective Write is verified for the entire public LAB only. Future hosts use distinct identities and registry entries.

`HOST-REGISTRY.json` is the single public host/activity register. It records actor, pusher, PR author, merger, commit author/committer, branch and SHAs. Palang-Yaar uses the owner-authorized GitHub connection, not a separate identity; its commits/PRs must carry `Executor: Palang-Yaar`. Owner manual changes should carry `Executor: Owner`. Without a marker, owner-account activity remains unresolved.

## Main controls
Live Ruleset `COPY3-LAB-MAIN-PROTECTION` ID `28352035` is active on Main with `deletion` and `non_fast_forward` only; no PR requirement and no bypass actors. Direct fast-forward Main push is owner-authorized for Host-002. Future hosts need separate authorization; otherwise use branch/PR.

## Daily engine boundary
LAB task-engine/scheduler files are synthetic models and fixtures only, not the live A/B/C operational schedule or production scheduler. Live engine, schedule, automations and canonical ledger remain private in RAHM. LAB tests validate public synthetic behavior only.

Keep the existing chain and sole NEXT-051 queue. Re-read sources, preserve failures and append evidence to existing records. No parallel root, queue, ledger or event stream.

`OPEN_END = TRUE`
