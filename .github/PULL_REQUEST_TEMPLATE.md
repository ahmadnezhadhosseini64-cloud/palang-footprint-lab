# Host 2 submission

This repository is the only public entry point for an independent host. Submit from a fork and use branch `host2/<task-id>`. Keep every changed file under `host2-contributions/<task-id>/`.

Do not request or assume access to private project repositories, credentials, owner raw inputs, or merge rights. A passing gate means only that the submission is structurally safe to review. It is not owner approval, acceptance, merge, or promotion.

Include the following marker and one-line JSON object in this PR body:

```text
PALANG-HOST2-SUBMISSION-V1
{"schema_version":1,"project_root":"POINT-0/GOLDEN","queue":"NEXT-051","connection_id":"PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001","task_id":"replace-with-task-id","scope":"COPY3_LAB_ONLY","summary":"Short description of the bounded contribution","files":[{"path":"host2-contributions/replace-with-task-id/proposal.md","source_blob":"40-character-git-blob-sha"}],"tests":["Exact command and result"],"evidence":["Exact commit SHA, CI run or reproducible evidence"],"limitations":["Known limitation or unverified condition"],"promotion_request":"REVIEW_ONLY","owner_approval":"NOT_GRANTED"}
```

Required:
- One task only, under the existing `NEXT-051` queue
- Exact changed file list and Git blob SHA values
- Tests and evidence that can be independently reproduced
- Explicit limitations and unverified claims
- No automatic merge or promotion request

The project owner retains final authority. Palang-Yaar reviews the contribution and may reject, request changes, or prepare a sanitized candidate for owner review.
