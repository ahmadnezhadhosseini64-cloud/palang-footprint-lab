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
