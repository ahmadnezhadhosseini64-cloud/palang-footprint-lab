# Host-002 first-write verification

**Purpose:** prove that Host-002 can create and submit an original change in the public LAB repository. This is a capability check, not a Palang-root promotion, task queue, or permission escalation.

## Current boundary

- Repository: `ahmadnezhadhosseini64-cloud/palang-footprint-lab`
- Required account: `mohamadhaanvaziri-wq`
- Required effective permission: Collaborator / Write.
- Scope: this public repository only.
- Private Mother, RAHM/Copy2, and MASTER remain inaccessible.
- Do not push directly to `main`; use a feature branch and PR.
- Never include passwords, tokens, cookies, OTPs, personal data, or private project payloads.

## Test to perform after the owner invitation is accepted

1. Confirm GitHub is signed in as `mohamadhaanvaziri-wq`.
2. Create a new branch named `host-002/proof-<your-short-unique-suffix>` from the latest `main`.
3. Create a new file at:

   `HOST-002/participants/mohammad-hassan-vaziri/proofs/first-write-proof.md`

4. In that file, write a short original engineering note containing:
   - the exact branch name;
   - the UTC time at which you made the change;
   - the problem or improvement you chose after inspecting LAB;
   - the files you inspected;
   - one small, concrete proposed improvement (do not modify protected Main);
   - validation performed, with `NOT RUN` where no test was executed;
   - confirmation that no private repository or secret was accessed.
5. Commit the file using the GitHub account `mohamadhaanvaziri-wq`.
6. Open a PR from your branch to `main`, titled:

   `host-002: first-write capability proof`

7. Send the PR URL to the owner / Palang-Yaar.

## Acceptance criteria

The test passes only when independent GitHub read-back confirms all of the following:

- the branch exists in this repository;
- the commit exists and its author/account is attributable to `mohamadhaanvaziri-wq`;
- the new file exists on that branch with a readable blob SHA;
- the PR exists, targets `main`, and has the expected head branch;
- no direct push to `main` occurred;
- no test is reported PASS unless it was actually run.

A successful OAuth connection or a read-only repository view is not a pass. A 403, missing branch, missing commit, wrong author, or absent PR is a fail/incomplete result and must be reported exactly.

## If the ChatGPT GitHub connector remains read-only

Use GitHub in Chrome on your own signed-in account to create the branch, file, commit, and PR. This is an accepted write path. Do not send credentials or authentication codes to anyone.

## Evidence to return

Return only the PR URL and a short factual summary. The reviewer will independently fetch the branch, commit, file, and PR before recording admission as complete.
