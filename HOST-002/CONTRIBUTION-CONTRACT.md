# Host 2 Contribution Contract

## 1. Trust boundary

Host 2 is an independent contributor, not a project owner, administrator, or private-system operator.

Host 2 receives access only to the public Copy3/Lab repository through a fork and pull request. No access is granted to the private evidence workspace, the canonical Mother repository, the MASTER repository, private ledgers, secrets, owner raw inputs, or GitHub Actions credentials.

## 2. Scope

- One bounded task at a time, tracked under the existing `POINT-0/GOLDEN → NEXT-051` chain.
- No new project root, parallel queue, connection ID, or authority path.
- All submitted files must remain under `host2-contributions/<task-id>/`.
- Only sanitized proposals, reproducible tests, and public-safe evidence are allowed.
- Governance workflows, receiver scripts, repository settings, secrets, and protected branches are outside Host 2 scope.

## 3. Required submission evidence

Every proposal must include:
- exact task ID and the existing connection ID;
- exact file list and Git blob SHA for each changed file;
- test commands and results;
- reproducible evidence, such as exact commit SHA and CI run;
- limitations, failures, and anything not independently verified.

Do not state that a task is complete, merged, accepted, or promoted unless the corresponding repository evidence exists.

## 4. Automated gate

The fork-only `pull_request_target` gate runs from the trusted Copy3 base branch. It:
- requires a fork rather than a same-repository branch;
- binds the branch name to the task ID;
- checks the project root, sole queue, and existing connection ID;
- confines files to the task sandbox;
- verifies the exact changed-path set and Git blob SHAs;
- rejects private/secret paths and common credential patterns;
- requires tests, evidence, and limitations;
- rejects any claim of owner approval or automatic promotion.

The gate inspects Git objects and metadata only. It does not execute contributor code and has no write permission.

## 5. Review and promotion

A passing gate is not acceptance. Palang-Yaar performs technical review, checks the work against the architecture and evidence requirements, and prepares any eligible sanitized candidate. The owner makes the final acceptance and promotion decision. No PR is auto-merged.

## 6. Status

The Host 2 entry package is being prepared. No independent host has yet been admitted or verified. The first host must use this contract and remain inside the public lab boundary.
