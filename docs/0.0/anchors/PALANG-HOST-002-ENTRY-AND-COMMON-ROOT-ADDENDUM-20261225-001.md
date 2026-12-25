# PALANG Host-002 entry and common-root recovery addendum

- Stable child record: `PALANG-HOST-002-ENTRY-AND-COMMON-ROOT-ADDENDUM-20261225-001`
- Parent: existing `POINT-0/GOLDEN → CURRENT-145 → sole NEXT-051 → POINT-ESKAN → 0.0`
- Existing Return Dock: `PALANG-GOLDEN-FLOURISHING-OWNER-RETURN-DOCK-20261217-003`
- Existing Connection: `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`
- Existing event stream: `EVT-0398` (this addendum does not allocate a new event revision).
- Owner / final authority: Ahmad Nezhad Hosseini. Palang-Yaar is the bounded engineering and continuity executor.
- Record class: append-only child navigation, host-entry and recovery contract; not a new root, queue, mission, task, scheduler, automation, ledger or connection.
- Independent time observation: `2026-12-25T04:08:00Z` / `2026-12-25T07:38:00+03:30` (Asia/Tehran). This is an application time-source observation plus GitHub source read-back, not a cryptographic TSA timestamp.
- Owner-device send time: not exposed to the repository integration; do not infer it.

## 1. Four-repository roles — do not collapse the privacy boundary

| Role | Repository | Visibility | Host-002 permission |
|---|---|---|---|
| Mother / Copy1 | `ahmadnezhadhosseini64-cloud/future-ai-palang-footprint` | Private | None |
| RAHM / Copy2 | `ahmadnezhadhosseini64-cloud/palang-footprint` | Private | None |
| MASTER | `ahmadnezhadhosseini64-cloud/future-ai-palang-footprint-master` | Private | None |
| LAB / Copy3 | `ahmadnezhadhosseini64-cloud/palang-footprint-lab` | Public | Collaborator Write invitation intended; account identity and acceptance still pending |

Host-002 receives access only to the public LAB. The phrase “four-repository architecture” means the architecture is coordinated across four repositories; it does not mean Host-002 is invited into all four. No private repository, raw owner INPUT/OUTPUT, full-fidelity RAHM JSONL, private ledger hash/rows, credentials, secrets, production adapter, or owner-only material may be exposed to Host-002.

The current LAB registry identifies the host display name as Mohammad Hassan Vaziri, with stable Host ID `PALANG-HOST-002-66e938b0b97f` and first experiment `PALANG-EXP-001-9e0a350edc62`. The GitHub username is still null; invitation is pending; acceptance is not verified. Do not guess the username from a display name or email-like text.

## 2. LAB contribution authority

The existing `HOST-ONBOARDING-POLICY.md` grants each admitted host repository-wide Collaborator **Write** permission on the public LAB. It is not Admin permission and does not extend to private repositories. It allows work across LAB paths, branches, commits and PRs, subject to GitHub's actual repository controls.

Operational rule: create a feature branch, make a focused change, open a PR against `main`, include tests/evidence and wait for review/merge. Do not push directly to `main`. The owner retains repository ownership and final authority. The PR safety workflow is intended to scan changed content without executing untrusted contributor code. A read-only safety scan is not a full security audit.

The linked GitHub integration in ChatGPT is a separate OAuth/app authorization from GitHub Collaborator membership. Both are required for the intended connected workflow:
1. The host signs into their own GitHub account and authorizes the ChatGPT GitHub/Codex connection.
2. The owner invites that exact GitHub username as a Collaborator with Write permission to LAB.
3. The host accepts the invitation.
4. Read/write capability is tested against LAB only. If the ChatGPT connection exposes read-only access, use GitHub's own web/mobile UI for branch/PR actions; never infer write capability from a successful read.

Never request, store, or send a password, Google/Apple password, passkey, fingerprint, OTP, recovery code, or session cookie to the owner, Palang-Yaar, or another GPT. The account owner performs all authentication prompts on their own device.

## 3. Host-002 public entry package

In LAB, the human-facing entry instructions and reusable GPT-6-family starter prompt are:
- `HOST-002-QUICK-START.md`
- `HOST-002-GPT-STARTER-PROMPT.md`
- `HOST-ONBOARDING-POLICY.md`
- `HOST-REGISTRY.json`

The public README must link to the quick start. These documents contain no private owner payload or credential. The host can read the public LAB without a Collaborator invitation; Write operations require the actual invitation and acceptance.

## 4. How Host-002 may start an independent project

Host-002 may propose and develop a separate project inside public LAB after reading the common-root and continuity contracts. Each independent project should begin in its own clearly named folder and include:
- a concise README with purpose, scope, non-goals and owner/maintainer;
- a small architecture and data-flow description;
- explicit public/synthetic-only data classification;
- tests and reproducible validation steps;
- a changelog or decision record;
- a PR against LAB `main`.

A new LAB project does not become a new Palang root, queue, mission, scheduler, event stream or connection. It remains a child project in the public proposal lane unless the Palang owner explicitly promotes it through the existing route. No automatic promotion to RAHM, MASTER or Mother is granted.

## 5. Recovery and continuation after disconnect

At every new GPT/session, Host-002 should:
1. Read this addendum and the LAB quick-start.
2. Read `docs/0.0/anchors/PALANG-COMMON-ROOT-RECONCILIATION-20261212-001.md`.
3. Read `docs/0.0/anchors/PALANG-0.0-CONTINUITY-RESUME-PROTOCOL-20261214-001.md`.
4. Read the existing Return Dock pointer and identify the current single chain and sole NEXT-051.
5. Inspect current `main`, open PRs and relevant files from live source; never rely on a chat summary or stale SHA.
6. Resume only the host's own LAB project/PR. Do not claim access to private RAHM cursor or private P0 evidence.
7. For Palang-level proposals, open a LAB PR and explicitly label it as a proposal; the owner/Palang-Yaar decides whether it is eligible for the existing promotion route.

The owner does not have to re-explain the project after disconnection. The host GPT must recover from the public root/protocol and its own LAB PR history, then state any unavailable private state as “not accessible” rather than guessing.

## 6. Current blockers and honest status

- GitHub username for Host-002: `NOT PROVIDED / NOT VERIFIED`.
- Collaborator invitation: `PENDING OWNER ACTION`.
- Invitation acceptance: `NOT VERIFIED`.
- ChatGPT OAuth: the owner reports that the GitHub connection was enabled in the ChatGPT app; the host must authorize their own GitHub account and verify which repository/actions are exposed.
- LAB main protection: policy requires PR-based work, but live branch-protection settings could not be independently read by this integration; do not claim a live protection-rule read-back.
- Private RAHM P0: remains outside Host-002 access and is not closed by this addendum.

## 7. Permanent continuation instruction

This record is an append-only child under the existing root and Return Dock. Future changes to the common-root/host contract must be proposed as a versioned child or an append-only correction, reviewed through the established four-repository PR route where appropriate, and verified by exact blob SHA read-back from each target `main`. Preserve the existing root, queue, connection, event stream and all historical records. Never treat a documentation merge as proof of host admission, CI PASS, private execution, delivery, ACK or P0 closure.


## Append-only timestamp precision correction — 2026-12-25

The initial observation line above was minute-rounded. The exact time-source result returned at capture was:
- Asia/Tehran: `2026-12-25T07:38:26+03:30`
- UTC: `2026-12-25T04:08:26Z`
- Europe/Berlin: `2026-12-25T05:08:26+01:00`

This correction supersedes only the rounded seconds in the initial observation line; it does not change the recorded source state, repository contents, root identity, event cursor or any prior history. The time is an application time-source observation, not a cryptographic TSA signature.


## Append-only continuation and future common-root intake — 2026-12-25

This section extends the existing Host-002/common-root child record. It does not create or replace a root, mission, connection, queue, event stream, or Return Dock.

### Time and source authority

- Capture clock (UTC): `2026-12-25T04:30:30.473Z`
- Derived Asia/Tehran: `2026-12-25T08:00:30.473+03:30`
- Derived Europe/Berlin: `2026-12-25T05:30:30.473+01:00`
- The four Main source heads read at the beginning of this capture were:
  - Mother: `685214ad58958d610558eb0a65f2a92922387dab` (GitHub committer time `2026-12-25T04:11:06Z`)
  - RAHM / Copy2: `1fef27fa54c39b1da907c1ab0e82f4038740235a` (GitHub committer time `2026-12-25T04:11:09Z`)
  - MASTER: `85ee7b0e0b233d929700bf706c38cda72d706bc7` (GitHub committer time `2026-12-25T04:11:13Z`)
  - LAB / Copy3: `f8bbaa57c3c6818343256f2a343cc5aa454d174d` (GitHub committer time `2026-12-25T04:13:45Z`)
- These are source-head observations, not the final post-merge heads for this update. The post-merge heads and file blob hashes must be appended after merge and direct Main read-back.
- UTC is canonical. Tehran and Berlin values are derived offsets for operator convenience.
- The capture clock is an application/runtime clock observation, not a cryptographic TSA signature. GitHub commit timestamps establish source-change ordering; they do not prove when a human read the source.

### Permanent readiness for future common-root updates

The common-root intake is **OPEN / READY TO RECEIVE**. Any future owner instruction, Host-002 proposal, LAB PR, or change in one of the four repositories must be reconciled against the existing root before work resumes.

Required intake procedure:

1. Identify the existing canonical root and Return Dock; preserve the chain `POINT-0/GOLDEN → CURRENT-145 → NEXT-051 → POINT-ESKAN → 0.0` and the sole NEXT-051 queue.
2. Read the latest default-branch commit from each of the four repositories and record its SHA and GitHub committer timestamp.
3. Read the existing common-root addendum and relevant Return Dock / continuity protocol from each applicable Main. Record the exact file blob SHA and byte count.
4. Compare the four repositories by content and version. Classify each source as current, ahead, behind, divergent, or inaccessible. Never choose a winner from a chat summary or a timestamp alone.
5. Preserve every owner INPUT, Palang-Yaar OUTPUT, partial result, failure, and prior receipt append-only. Do not overwrite or silently normalize historical evidence.
6. Apply only the smallest owner-authorized change. Use feature branches and PRs; do not bypass review, branch policy, or permissions.
7. For a common-root change, use the existing four-repository PR route where the content belongs in all four. A LAB-only host guide or synthetic project remains LAB-only unless the owner explicitly directs promotion.
8. After merge, independently fetch each target Main, verify merge commit SHA, file blob SHA, exact content equality, and byte count. Record source-change time separately from read-back observation time.
9. If a disconnect occurs mid-operation, resume from the latest live Main heads and open PRs. Check whether each write/PR/merge already happened before retrying. Never duplicate a merge or claim an unverified operation.
10. Leave an explicit open item for every inaccessible source, failed runner, missing human approval, or unresolved conflict. A documentation merge is not a test PASS, runtime execution, host admission, delivery ACK, or P0 closure.

### Host-002 GPT continuation contract

The Host-002 GPT must:
- Treat the live LAB Main and this common-root addendum as its public recovery authority.
- Read the latest common-root state and the host's own open PRs before continuing after any disconnect.
- Compare version identifiers, source timestamps, blob SHAs, and read-back timestamps; explain newer/older/divergent states instead of silently selecting one.
- Accept owner updates and Host-002 proposals as new inputs, preserve exact source text and provenance, and route any Palang-root change for owner review.
- Keep Host-002's independent project in its own clearly named LAB child folder.
- Never access or infer the contents of Mother, RAHM, or MASTER. It may read only the public/sanitized common-root material deliberately published to LAB.
- Never self-authorize private access, merge authority, root changes, queue changes, or promotion. Host-002 may open PRs; the authorized owner/reviewer decides merge and promotion.
- If the GitHub connector cannot write, use the browser only as an explicitly user-operated fallback; report exactly what was and was not committed.

### Admission state remains separate

The Host-002 GitHub username is still unverified, the LAB Collaborator Write invitation still requires owner action and host acceptance, and the host's OAuth scope must be tested from the host's own account. The common-root readiness record does not imply that these steps have occurred.

### Post-merge evidence slot

Append the following after the four Main updates and direct read-back; do not fill it with estimates:

- Four final Main commit SHAs and GitHub committer timestamps.
- Four common-root addendum blob SHAs and byte counts.
- Exact content-equality result across the four files.
- Independent read-back observation time (UTC, with derived Tehran/Berlin).
- PR numbers, merge SHAs, and any source that did not merge or could not be read.


### First-pass four-Main merge and independent read-back receipt — 2026-12-25

The append-only future-intake update was merged successfully through ordinary PR merges. The following exact merge commits were returned by GitHub:

| Repository | PR | Merge commit | GitHub committer time |
|---|---:|---|---|
| Mother | #380 | `561aed81d4b8f9f0bcaa2a5027f0906ac859ab31` | `2026-12-25T04:31:30Z` |
| RAHM / Copy2 | #172 | `8f54e534e35da1a923473e16f8529f76efdba1f4` | `2026-12-25T04:31:33Z` |
| MASTER | #115 | `61747f48c5abe3c56511be977f57a4bca19e4b72` | `2026-12-25T04:31:37Z` |
| LAB / Copy3 | #165 | `244dd048c933b47e3c8da1c1fa6049b12c1ff7f0` | `2026-12-25T04:31:40Z` |

Independent direct Main read-back observation:
- UTC: `2026-12-25T04:31:51.142Z`
- Asia/Tehran (derived): `2026-12-25T08:01:51.142+03:30`
- Europe/Berlin (derived): `2026-12-25T05:31:51.142+01:00`

At that read-back, all four Main copies of this addendum had identical content, identical blob SHA `7a9956faeb73a32567ee8f63764de426dc780643`, and identical byte count `13665`. The four Main heads and GitHub committer timestamps at that read-back were:
- Mother: `561aed81d4b8f9f0bcaa2a5027f0906ac859ab31` — `2026-12-25T04:31:30Z`
- RAHM / Copy2: `8f54e534e35da1a923473e16f8529f76efdba1f4` — `2026-12-25T04:31:33Z`
- MASTER: `61747f48c5abe3c56511be977f57a4bca19e4b72` — `2026-12-25T04:31:37Z`
- LAB / Copy3: `244dd048c933b47e3c8da1c1fa6049b12c1ff7f0` — `2026-12-25T04:31:40Z`

The Host-002 GPT starter prompt and phone quick-start were also fetched from LAB Main after merge. Both contained the new future-update and disconnect-recovery instructions. This is a source/read-back receipt; it does not assert a new CI PASS, host admission, or private P0 closure.

The time is an application/runtime clock observation, not a cryptographic TSA signature. UTC is canonical; regional timestamps are derived.
