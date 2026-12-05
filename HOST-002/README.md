# HOST-002 — First Independent Host Entry

This is the public, bounded entry point for the owner-selected independent Host 2.

## Simple ChatGPT relay — default mode

Ordinary use does **not** require a GitHub account, GitHub plugin, extension, token, fork, or repository write permission.

The owner sends the host-specific invitation from [the named participant workspace](participants/mohammad-hassan-vaziri/INVITATION-MESSAGE.md). The host uses the public Palang architecture in an ordinary ChatGPT conversation. Questions and proposals are copied by the owner to Palang-Yaar for PL intake. The marker `pr.mh.v` asks Palang-Yaar to collect a proposal; it is not a GitHub command.

The participant's isolated public workspace is [Mohammad Hassan Vaziri](participants/mohammad-hassan-vaziri/README.md).

This first relay is owner-mediated and manual. It must not be described as live GPR transport. Live GPR requires sender/receiver execution, receiver ACK, destination read-back, idempotent retry, and recovery evidence.

## Optional direct code-contribution mode

A contributor who independently wants to submit code may use the existing fork-and-PR process in [the contribution contract](CONTRIBUTION-CONTRACT.md) and [the submission steps](START-HERE.md). This is optional and is not required for ordinary ChatGPT use or for sending a `pr.mh.v` proposal.

The fork-only gate still requires an exact owner-authorized task ID in `authorized-tasks.json`. Its current list is empty. Do not invent a task ID.

## Authority and boundaries

- The only public work surface is Copy3/Lab.
- No access is granted to MAIN/Mother, MASTER, RAHM, Copy2 private workspaces, private ledgers, secrets, owner raw inputs, or GitHub Actions credentials.
- Host 2 cannot alter root identity, the existing connection identity, the sole NEXT-051 queue, repository protections, or promotion policy.
- Palang-Yaar performs technical review and PR collection. The owner retains final acceptance and promotion authority.
- A passing gate or proposal review is not itself acceptance, merge, promotion, or independent-host admission.

## Current state

- Public Copy3/Lab entry: prepared
- Named participant workspace: prepared
- ChatGPT relay invitation and intake convention: prepared
- Independent host identity/consent: awaiting the host's reply
- Real-world Host-2 use test: not yet performed
- Live GPR transport: OFF / NOT VERIFIED
- Private-repository access: not granted
- Automatic merge or promotion: disabled

This entry remains subordinate to the existing POINT-0/GOLDEN root and sole NEXT-051 queue. No new root, queue, or connection ID is created.
