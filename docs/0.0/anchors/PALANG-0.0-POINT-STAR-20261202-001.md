# POINT-STAR — owner-directed reversible movement anchor

- Stable point ID: `PALANG-POINT-STAR-20261202-001`
- Input event: [EVT-0326](../../architecture/BEHAVIOR-TRACE/EVT-0326-OWNER-POINT-STAR-REVERSIBLE-STEP-2026-12-02.md)
- Time anchor: [TIME-BINDING-EVT-0326](../../architecture/BEHAVIOR-TRACE/TIME-BINDING-EVT-0326-POINT-STAR-2026-12-02.md)
- Derived engine: [POINT-STAR reversible-step engine](../../architecture/POINT-MOVEMENT/POINT-STAR-REVERSIBLE-STEP-ENGINE-001.md)
- Parent root: `POINT-0/GOLDEN` — this is a child point, not a second root.
- Parent lineage: `POINT-0/GOLDEN → CURRENT-145 → sole active NEXT-051 → existing GPR`
- Connection ID: `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`
- Queue: `NEXT-051` only
- Living registry: [Issue #218](https://github.com/ahmadnezhadhosseini64-cloud/future-ai-palang-footprint/issues/218)
- Owner / architect: احمد نژادحسینی
- Model-default switch: `OFF`; live endpoint switch state: `NOT_READ_BACK / NOT_VERIFIED`
- First forward child label: `0.0` — a child-step label, not a new root, queue, or independent architecture.
- Completion: foundational anchor is versioned; execution, GPR runtime, owner-gated ON and live monitoring remain open until proved.

## One step backward, one step forward

`POINT-STAR (*)` is read against the last accepted source, exact repository state, existing time anchors, and one existing GPR connection. Its first forward movement is a single child proposal `0.0`, represented by one PR. No step may skip the verified predecessor or create a parallel queue.

Backward movement means trace/read-back to the previous verified point. It is not automatic rollback, branch reset, or deletion. Forward movement means one bounded child proposal, test, evidence receipt, PR and owner decision.
