# NT-20261229-0051 — Sanitized daily-engine learning and C handoff

- Parent: existing shared Palang root and fixed Return Dock `PALANG-GOLDEN-FLOURISHING-OWNER-RETURN-DOCK-20261217-003`.
- Observer time: 2026-12-29T20:12:35+03:30 / 2026-12-29T16:42:35Z; runtime observation, not cryptographic TSA.
- The owner clarified a reusable architecture rule: every recurring workflow phase must have two durable destinations—an exact, same-cycle handoff to its successor and an append-only record at the existing fixed recovery point. A blocker must not terminate the workflow at a chat report.
- When a canonical event ledger is fail-closed by identity conflicts, do not fabricate or advance a sequence. Preserve the gate and record a source-linked blocker observation under the existing fixed recovery point, with actual work, source versions, test evidence, retry condition and next action.
- A phase marked HOLD may still perform independent useful engineering/audit work. The next phase must not consume a missing or stale predecessor, but it must continue its own assigned work and leave a durable handoff for the following cycle.
- Distinguish documentation merges from code merges, candidate tests from Main tests, and scheduler execution from successful mission completion.
- Current daily cycle is not complete: A/B same-day canonical handoff receipts are absent; C's 29-Dec evening task is to inspect and improve the end-to-end capture path from input through output/receipt to fixed-point recovery. The result must be a tested code correction or a precise reproducible root-cause map.
- Private run IDs, source payloads, private ledger rows, exact private code hashes, credentials, billing details and personal certificate documents are intentionally omitted. Public LAB receives only this reusable architecture rule and sanitized status.
- This is a child observation under the existing fixed point, not a new root, queue, task, mission, scheduler, automation, event family or ledger.
OPEN_END = TRUE. Append-only.


## Append-only learning update — missing second-destination integration

- Observer time: 2026-12-29T20:16:12+03:30 / 2026-12-29T16:46:12Z; runtime observation, not cryptographic TSA.
- Source inspection found a reusable architectural gap: a phase runner may store detailed execution/IN-OUT evidence in an internal ledger and produce a local output file, yet still fail to write a durable observation to the fixed recovery point or deliver a verifiable reference to the next phase.
- The inspected workflow also lacked a visible schedule-to-runner invocation and had read-only repository permissions. A separate authorized cross-repository write capability is required for a real second destination; absent permission must fail closed and be recorded as an owner dependency.
- Required contract: same-cycle predecessor validation; idempotent fixed-point append; exact parent/source SHA/payload digest/byte count/timestamps; independent Main read-back; explicit next-phase handoff; no synthetic sequence advancement when the canonical event ledger is fail-closed.
- C's current task is to verify all callers and implement/test the smallest safe writer or provide the precise permission blocker and reproducible test plan. No code PASS or merge is claimed by this architecture note.
- Private run IDs, source hashes, ledger rows, credentials, personal certificate documents and private code details remain excluded from MASTER and public LAB.
- OPEN_END = TRUE. Append-only.
