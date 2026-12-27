# Host-002 first-write verification — current state

The first-write capability check is complete:
- Account: `mohamadhaanvaziri-wq`
- Branch: `host-002/first-write-proof-20261227`
- Original commit: `fa009a245d862710a8efc174d07c368a84a20167`
- Proof file: `HOST-002/participants/mohammad-hassan-vaziri/proofs/first-write-proof.md`
- Proof blob: `defc5d9918e52f4302cd63ce2591c8733c95e9cd`
- PR #197 authored by Host-002; final head `3ba7fdfdca4fd1e58e89d0e64b0af91b75954e6c`.
- Merge commit / Main read-back: `5ecdd7542370ce63dda8245c56808cbd36f69beb`; merger `ahmadnezhadhosseini64-cloud`; merge time `2026-12-27T07:50:49Z`.
- Application/unit tests: `NOT RUN`.

Separately, owner authorized Host-002 direct fast-forward Main pushes. Current Ruleset ID `28352035` is active with deletion/non-fast-forward only, no PR requirement and no bypass actors. Direct Main push is allowed but has not yet been observed from Host-002. The existing `HOST-REGISTRY.json` workflow records future Main pushes and PR lifecycle events.

## Post-merge attribution distinction — 2026-12-27

LAB PR #198 (`palang: reconcile Host-002 PR #197 post-merge state`) was created by the owner account, all eight commits list the owner account as author and committer, and the owner account merged it as `8bbae94fba55ce5f2852155b069ffa13ef61066d`. Its branch name contains `palang-yar`, but that is not independent authentication; classify the execution agent as `OWNER_ACCOUNT_EXECUTOR_UNRESOLVED`, with the branch/PR label retained only as a self-declared claim. PR #197 remains the Host-002 first-write proof.

Attribution workflow status: Main-push run `52150111166` succeeded and independently read back Main. PR-lifecycle receiver runs `52150111639`, `52150226589`, `52150339285`, `52150345986` and `52150431603` ended in `startup_failure` before jobs/steps. This is a pre-step infrastructure failure; no PR-lifecycle receipt was produced by those attempts. Keep this control NOT YET VERIFIED until a visible-step run succeeds.

The existing `authorized-tasks.json` records a Host-002-session observation that GitHub connector write capability was seen. Preserve it as a session-level observation; it has not been independently reverified from the owner's session. GitHub Collaborator Write is separately proven by permission API read-back and PR #197.
