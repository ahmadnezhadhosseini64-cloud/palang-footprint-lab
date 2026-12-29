# Palang Output Openability and Recovery Addendum

- Addendum ID: `PALANG-OUT-OPENABILITY-RECOVERY-20261216-001`
- Version: 1.0.1
- Revision note: 2026-12-29 — aligned the parent pointer to the current fixed Return Dock; recovery semantics unchanged.
- Parent contract: `PALANG-DURABLE-INTERRUPTION-RECOVERY-20261216-001`
- Parent root: `POINT-0/GOLDEN → CURRENT-145 → NEXT-051 → POINT-ESKAN → 0.0`
- Existing mission: `INTAKE-OWNER-DAILY-ENGINE-AUDIT-20261205-001`
- Sole queue: `NEXT-051`
- Existing Connection ID: `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`
- Existing stable event stream: `EVT-0398`
- Existing Return Dock: `PALANG-GOLDEN-FLOURISHING-OWNER-RETURN-DOCK-20261217-003`

This is a sanitized architecture-only mirror. It contains no owner prompt/output payload, private event-ledger rows, credentials, transport receipts, or runtime secrets. It is an additive recovery rule under the existing contract and creates no parallel root, task, queue, ledger, scheduler, automation, event stream, or connection.

## 1. Invariant

An assistant output is not complete merely because it was composed, persisted, a UI indicator appeared, or a send operation was attempted. Composition, durable capture, exact read-back, transport, app openability, owner confirmation, and acknowledgement are separate states. No later state may be inferred from an earlier one.

## 2. Required output states

- `OUT_COMPOSED`: response text composed.
- `OUT_CAPTURED`: full exact response stored under one immutable OUT ID in the existing private custody path.
- `OUT_READBACK_VERIFIED`: exact OUT fetched again by ID and payload digest, byte count, parent IN, timestamps and lineage match.
- `TRANSPORT_ACCEPTED`: only a real sender/transport adapter receipt binds adapter, disposition, exact OUT ID, payload digest, receipt ID and acceptance time.
- `UI_INDICATOR_REPORTED`: a UI status indicator was reported; its internal semantics are not inferred.
- `OPEN_FAILED_REPORTED`: the owner reports that opening the output fails or ejects the user from the app.
- `RECOVERY_REQUIRED / DELIVERY_UNKNOWN`: output remains open and recoverable; it is not marked delivered, read, acknowledged, discarded or complete.
- `OWNER_OPEN_CONFIRMED`: owner explicitly confirms that the identified exact output is open and fully readable.
- `USER_ACKNOWLEDGED`: a separate explicit acknowledgement tied to the exact OUT ID.

## 3. Mandatory handling

- A UI indicator is not an adapter receipt and does not prove that the output opened or was read.
- On an owner-reported open failure, preserve the original OUT ID, payload digest and source. Keep the task/PL state `RECOVERY_REQUIRED / DELIVERY_UNKNOWN`.
- On the next active runtime, fetch the exact original from private RAHM and the paired Mother source; compare exact content, digest, byte count, parent IN and lineage.
- If the pair matches, present the exact original payload again and record any replay as `OUT_REPLAY` linked to the original OUT ID/digest. Do not replace the original or create a new task.
- If a source is missing, mismatched or corrupt, fail closed as `PARTIAL / BLOCKED / RECOVERY_REQUIRED`; never label a summary or memory reconstruction as verbatim recovery.
- Record UI failure as an owner-reported observation. Do not infer server-side task interruption from a client app ejection.
- Keep progress outputs separate from final outputs.

## 4. Replay and transport safety

A replay does not equal a new send. Any actual re-send is a side effect and remains blocked unless an actual transport adapter enforces an idempotency key and returns a verifiable structured receipt for the exact payload. Repository read-back proves persistence only; it does not prove native-app openability or owner reading.

## 5. Acceptance tests

Test indicator-only status; owner-reported open failure; exact source replay by original OUT ID; Mother/RAHM mismatch; missing/corrupt source; owner-open confirmation without ACK; separate explicit ACK; and separate progress/final outputs. A failed gate must stay visible and open.

## 6. Capability boundary

Without an exposed ChatGPT client event or provider transport adapter, the native app's indicator semantics, crash telemetry and message-open event cannot be instrumented here. This addendum governs custody and recovery; it does not claim automatic control over the native app UI or guarantee native-client delivery. It does not checkpoint hidden model reasoning or imply background execution.

## 7. Repository and privacy boundary

Mother and private RAHM retain exact private inputs/outputs and their full ledger records. MASTER and public LAB receive architecture-only and synthetic conformance material. Raw owner prompts, outputs, private ledger rows, tokens, credentials and private transport receipts must not be copied to public LAB.

## 8. State

`ARCHITECTURE_ADDENDUM_PROPOSED / READBACK_PENDING / NOT_PRODUCTION_ACTIVE`.