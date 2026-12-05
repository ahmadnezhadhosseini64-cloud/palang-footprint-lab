# Host 2 — Start Here

1. Fork the public Copy3/Lab repository.
2. Create a branch named `host2/<task-id>`, using the exact task ID assigned through the existing owner-controlled queue and present in `HOST-002/authorized-tasks.json`. No ID in that allowlist means no task is currently authorized; do not invent one.
3. Put every changed file under `host2-contributions/<task-id>/`.
4. Add tests and reproducible evidence. Include limitations and known failures.
5. Open a pull request from your fork to the public lab's `main` branch.
6. Use the Host 2 PR template. Include the marker `PALANG-HOST2-SUBMISSION-V1` followed by the required one-line JSON manifest.
7. Wait for the read-only Host 2 gate. If it fails, correct the specific structural issue and update the PR.
8. A passing gate means only that the proposal is ready for human review. Do not merge or claim acceptance.

Never include credentials, raw owner data, private repository links, or private ledger contents. Do not attempt to modify governance workflows or request private access.
