# Two-message host entry protocol

## Message 1 — identity only; do not start work

Return a factual receipt containing:
- declared provider/host name and exact model/version exposed by the platform;
- platform/interface and current session identifier;
- actual tools/connectors available now;
- network and execution limits;
- repository access actually tested (none/read/fork/branch/PR);
- memory/context available in this session versus unavailable;
- explicit unknowns and untested capabilities;
- confirmation that Copy3 is the only permitted repository and Copy2/Core/RAHM are inaccessible.

Do not guess identity, invent tools, claim persistent memory or background work, request private credentials, or edit files before Message 2.

## Message 2 — one bounded mission

Only after Message 1 is assessed, the owner/authorized dispatcher supplies:
- task_id and parent POINT-0/GOLDEN / 0.0 reference;
- snapshot_id and snapshot version;
- exact Copy3 repository, fork and branch;
- single objective, permitted work areas and input classification;
- acceptance tests, expected evidence and stop condition;
- proposal PR target (Copy3 only).

A host may then perform substantial scoped work inside its own Copy3 workspace.

## Required return receipt

Include host_id, session_id, task_id, receipt_id; repository/fork/branch; exact commit SHA; source snapshot ID; changed paths; tests and exact commands; run URLs and exit codes; read-back result; failures/no-change/limitations; rollback pointer; blocker owner and resume condition; one status: DONE WITH EVIDENCE, FEASIBLE AND QUEUED, or REQUIRES EXTERNAL ACTION.

No SHA, test run or independent read-back means NOT VERIFIED. A host's identity claim is a declaration, not provider authentication.
