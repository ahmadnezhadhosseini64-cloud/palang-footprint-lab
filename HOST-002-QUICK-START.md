# Host-002 — simple start guide (phone + ChatGPT)

Welcome, Mohammad Hassan.

You do not need to install the GitHub mobile app just to read the public project. Chrome is enough. The GitHub app is optional. Your own GitHub account is required for writing.

## A. Sign in to your own GitHub account

1. Open https://github.com/login in Chrome.
2. Sign in with your own GitHub username/email and your own password, Google/Apple sign-in, or passkey.
3. If GitHub asks for a fingerprint, passkey, email code or two-factor code, complete it yourself on your phone.
4. Do not send your password, passkey, fingerprint, OTP or recovery code to Ahmad or any GPT.
5. After sign-in, open your GitHub profile and copy the exact username shown in the profile URL. It is the text after `github.com/`. Send only that public username to Ahmad so he can invite the correct account.

The text “Mohammad hassan vaziri.wq” is not yet a verified GitHub username. Please copy the exact profile handle rather than guessing.

## B. Open the public Palang LAB

Open this link:
https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint-lab

You can read it without an invitation because it is public.

Start with these files:
1. `README.md`
2. `HOST-002-QUICK-START.md` (this guide)
3. `HOST-002-ARCHITECTURE-MAP.md` (what exists, source tests and limits)
4. `HOST-002-GPT-STARTER-PROMPT.md`
5. `HOST-ONBOARDING-POLICY.md`
6. `docs/0.0/anchors/PALANG-COMMON-ROOT-RECONCILIATION-20261212-001.md`
7. `docs/0.0/anchors/PALANG-0.0-CONTINUITY-RESUME-PROTOCOL-20261214-001.md`
8. Re-read the common-root addendum whenever Ahmad sends a new instruction or you resume after a disconnect. Its latest append-only section defines how to compare the four source versions and record independent read-back.

## C. Connect GitHub to your own ChatGPT account

The owner says the GitHub connection has been enabled in ChatGPT. You still need to authorize your own GitHub account:

1. Open ChatGPT using your own account.
2. Open Settings → Apps (or Connectors) → GitHub.
3. Choose Connect. If a GitHub sign-in page appears, sign in to your own GitHub account.
4. Review the requested access and approve only if it is the official GitHub connection and the repository scope is appropriate.
5. If GitHub offers repository selection, select the public `palang-footprint-lab` only. Do not request or use access to the owner's private repositories.
6. Return to ChatGPT and ask your GPT to read the LAB README and the Host-002 quick-start. Confirm it can actually open the files.

A successful OAuth login proves account authorization only. It does not prove Collaborator Write access, and a connected GitHub app may expose read-only functions depending on its permissions.

## D. Get permission to write

Ahmad must invite your exact GitHub username to this repository as a Collaborator with **Write** permission:

https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint-lab

When the invitation arrives:
1. Open the GitHub notification or invitation email while signed in to the correct account.
2. Accept the invitation yourself.
3. Reopen the LAB repository.
4. Confirm that you can create a branch or propose a change. If you cannot, tell Ahmad what message GitHub shows; do not try to bypass the restriction.

You are being invited to the public LAB only. The three private repositories (Mother, RAHM and MASTER) are not part of this invitation.

## E. How to work with your GPT

Use the starter prompt in `HOST-002-GPT-STARTER-PROMPT.md`. Ask your GPT to:
- read the public LAB and explain its architecture in simple language;
- help you design your own independent project in a separate LAB folder;
- create a feature branch and PR instead of pushing directly to main;
- keep tests and evidence with each change;
- recover from the latest README, common-root addendum, continuity protocol and your open PRs after an internet/app disconnect. When a new owner update arrives, compare source commit timestamps and SHAs, preserve the prior record, and ask the owner before changing Palang's canonical root.

If your ChatGPT GitHub connection can only read, use GitHub in Chrome to create the branch and PR. Never assume a write succeeded unless GitHub shows the commit/PR and it can be read back.

## F. What you can and cannot access

**You can:** read the public LAB; after invitation, collaborate across the LAB repository; create branches, commits, files, tests and PRs; develop your own public/synthetic project there.

**You cannot:** access the owner's three private repositories, private event ledger, raw owner messages, secrets, credentials or production systems. Do not upload private or personal data to public LAB.

**Main rule:** work in a branch → open a PR → provide evidence → wait for review/merge. Your own project stays separate from Palang's canonical root unless Ahmad explicitly approves promotion.
