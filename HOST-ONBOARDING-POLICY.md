# Reusable host onboarding policy — public LAB

Each host uses their own GitHub identity as a Collaborator in `ahmadnezhadhosseini64-cloud/palang-footprint-lab`. Host-002 (`mohamadhaanvaziri-wq`) has effective `write` verified. Future hosts receive distinct IDs, usernames and registry entries.

An admitted host may work throughout the entire public LAB: inspect, create, modify, delete, test, document, develop projects, create branches/commits, open/review/comment on PRs and merge eligible PRs under actual GitHub rules. No Task ID, allowlist, folder restriction, branch prefix, fork, PR manifest or per-change approval is required for ordinary work. `authorized-tasks.json` is non-blocking, not an allowlist.

## Main policy — live Ruleset
Ruleset `COPY3-LAB-MAIN-PROTECTION` ID `28352035` is active on Main. Live rules: `deletion` and `non_fast_forward` only; no PR requirement and no bypass actors. Owner explicitly authorizes Host-002 to make normal direct fast-forward Main pushes. Main deletion and force/non-fast-forward updates remain prohibited. Branch/PR is recommended for work that benefits from review. Future hosts must receive separate direct-Main authorization; otherwise use branch/PR.

## Privacy
This policy applies only to public LAB. Mother, RAHM/Copy2, MASTER, private ledgers, raw owner INPUT/OUTPUT, credentials, tokens and private secrets remain outside host access. Never copy private hashes, private PR/branch identifiers, production adapters or private CI evidence into LAB.

## Attribution — one existing register
`HOST-REGISTRY.json` is the single host/activity register. A trusted workflow records Main pushes and PR lifecycle events: actor, pusher, PR author, merger, commit author/committer logins, branch/ref, exact SHAs, source times and workflow run URL. It checks out trusted Main only and never executes contributor code.

Host-002 is identified by `mohamadhaanvaziri-wq`; owner actions by `ahmadnezhadhosseini64-cloud`. Palang-Yaar uses the owner connection and is not a separate GitHub identity; its changes must include `Executor: Palang-Yaar`. Owner manual changes should include `Executor: Owner`. Without a marker, owner-account activity is unresolved, never guessed.

Future hosts remain LAB-only and use their own identity. Keep one reusable onboarding policy; no parallel queues or ledgers.
