# Host 2 Contribution Contract

## 1. Role and trust boundary

Host 2 is an independent, bounded contributor—not a project owner, administrator, private-system operator, or promotion authority.

The default mode is a manual, owner-mediated ChatGPT conversation relay. Ordinary use requires no GitHub account, GitHub plugin, extension, token, fork, or repository write access. The host works with public-safe Palang architecture and sends questions or proposals to the owner, who relays the original text to Palang-Yaar for PL intake.

Host 2 receives no access to MAIN/Mother, MASTER, RAHM, Copy2 private workspaces, private ledgers, secrets, owner raw inputs, or GitHub Actions credentials.

## 2. Two distinct contribution modes

### A. ChatGPT relay — default

- Use an ordinary ChatGPT conversation.
- Send a proposal in plain text with the marker `pr.mh.v`.
- The owner relays the original host response to Palang-Yaar.
- Palang-Yaar preserves the source text, checks it against the existing root and sole queue, and performs PL intake.
- Palang-Yaar—not the host—collects and curates any GitHub PR.
- This is a manual relay, not live GPR transport.

### B. Direct code PR — optional

- Use a fork and PR against the public Copy3/Lab repository only.
- Work only on the exact bounded task assigned from the existing owner-controlled queue and listed in `HOST-002/authorized-tasks.json`.
- Keep changes inside `host2-contributions/<task-id>/`.
- No task ID in the allowlist means no direct code task is authorized.
- The existing fork-only automated gate checks structure and metadata; it does not execute contributor code.

## 3. Scope and invariants

- No new project root, parallel queue, connection ID, or authority path.
- Do not alter POINT-0/GOLDEN, the existing connection identity, NEXT-051, repository protections, governance workflows, secrets, or promotion policy.
- Submit only sanitized proposals, reproducible tests, and public-safe evidence.
- Do not send passwords, login codes, API keys, private account details, raw owner data, or private ledger contents.

## 4. Review and promotion

Palang-Yaar performs technical review, checks feasibility and consistency, tracks eligible proposals in PL, and prepares any sanitized candidate for private processing. RAHM/MASTER/Mother remain outside the host's access.

A passing automated gate or a positive technical review is not acceptance, merge, promotion, or admission. The owner makes the final acceptance and promotion decision. No PR is auto-merged.

## 5. Status

The named participant workspace and invitation are prepared. Independent host consent, first real-world use, and live GPR transfer are not yet proven. The host must remain inside the public lab boundary.
