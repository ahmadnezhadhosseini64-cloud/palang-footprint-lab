# Host 2 — Start Here

## Default: use Palang through ordinary ChatGPT

1. Receive the owner-sent invitation in [the named participant workspace](participants/mohammad-hassan-vaziri/INVITATION-MESSAGE.md).
2. Open or continue an ordinary ChatGPT conversation. No GitHub account, GitHub plugin, extension, token, fork, or repository write access is needed for this mode.
3. Use the public-safe Palang architecture and ask questions or work on ordinary tasks.
4. To submit an idea or proposal for technical review, write `pr.mh.v` and include the proposal in plain text.
5. Send the original response to the owner, who relays it to Palang-Yaar. Palang-Yaar collects it, preserves the original text, and performs PL intake.
6. Wait for the result. A proposal is not accepted, merged, or promoted merely because it was submitted.

## Optional: direct code contribution

Only if the owner assigns a bounded code task and the contributor chooses to work directly in GitHub:

1. Fork the public Copy3/Lab repository.
2. Create a branch named `host2/<task-id>`, using the exact task ID assigned through the existing owner-controlled queue and present in `HOST-002/authorized-tasks.json`. No ID in that allowlist means no direct code contribution is currently authorized; do not invent one.
3. Put every changed file under `host2-contributions/<task-id>/`.
4. Add tests and reproducible evidence, limitations, and known failures.
5. Open a pull request from the fork to the public lab's `main` branch.
6. Use the Host 2 PR template and include the required manifest.
7. Wait for the read-only Host 2 gate and technical review. A passing gate means only ready for human review.

## Never

- Request or receive credentials or access to private repositories.
- Include passwords, login codes, API keys, raw owner data, or private ledger contents.
- Modify governance workflows, protections, secrets, root/connection identifiers, or the sole queue.
- Merge, promote, or claim owner approval.

The ChatGPT relay is manual owner-mediated handoff until live GPR transfer and receiver-side evidence are independently proven.
