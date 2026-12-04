# OWNER ↔ PALANG-YAAR — 0.0 Offline Recovery Addendum

- **Stable addendum ID:** `OWNER-PALANG-ACCESS-RECOVERY-0.0-20261204-001`
- **Parent principle:** `PALANG-0.0-OWNER-DELIVERY-ONE-OWNER-TWO-PATHS-ONE-CONNECTION-20261204-001` — one owner, two independently authorized paths, one shared connection.
- **Parent MAIN anchor:** [MAIN PR #235](https://github.com/ahmadnezhadhosseini64-cloud/future-ai-palang-footprint/pull/235)
- **Private recovery checkpoint:** [RAHM PR #36](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint/pull/36)
- **Canonical root:** `POINT-0/GOLDEN`
- **Current chain:** `POINT-0/GOLDEN → CURRENT-145 → sole NEXT-051 → existing GPR`
- **Existing shared Connection ID:** `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`
- **Owner / final authority:** احمد نژادحسینی
- **Coordinator:** Palang Yaar (current assistant role; not a separate host)
- **Independent execution identity:** HOST-001 remains a distinct identity and is not impersonated by Palang Yaar.
- **State:** PINNED AS A PROPOSAL ON EXISTING 0.0 LINEAGE; owner ON/OFF decision pending.

## 1. Single connection rule

This is the outage/recovery implementation addendum to the existing one-owner/two-paths/one-connection principle, not a competing contract or a second switch. The parent principle remains authoritative for direction-specific OUT/IN authorization and shared ON/OFF/ERROR_OFF semantics.

The owner access point, every continuation point, and the emergency/recovery package all resolve to the **same existing logical connection**:

`OWNER ↔ PALANG-YAAR`

Use only the existing Connection ID above. Do not create a second connection, bridge, root, queue, ledger, or task family. Repeated interactions continue through the same connection and existing NEXT-051/GPR path.

This pin is a continuity rule and a recovery reference; it does not claim that a live network channel remains available during a physical internet outage.

## 2. Outage and recovery behavior

- When the network is unavailable, the live transport is unreachable; do not claim a live connection, background work, delivery, or ACK.
- The owner keeps this pin and the recovery instructions available offline. The offline package preserves the exact resume location and instructions; it cannot transmit while there is no network.
- On reconnect, re-read this pin, the existing private RAHM ledger anchor, the latest exact Worker receipt, and the live repository/PR heads before continuing.
- Continue the same interaction IDs, task lineage, and ledger. Do not create replacement IDs, duplicate tasks, timestamps, receipts, or ACKs.
- A sent or prepared message is not an ACK. Unconfirmed delivery remains `DELIVERY_UNKNOWN` until independently resolved.
- A transport outage alone is not an owner ON/OFF command. Do not infer the owner's switch decision from silence or loss of internet.
- If the connection enters an actual `ERROR` state, fail closed for both directions and preserve all receipts. Restore `ON` only after the owner's explicit command and the required exact-SHA read-back/recovery checks.

## 3. Responsibility contract

**Owner supplies:** ideas, scenarios (possible or impossible), constraints, priorities, and final decisions — including the authoritative ON/OFF command.

**Palang Yaar owns:** converting owner intent into an executable path; coordinating the four repository lanes; inspecting source and dependencies; implementing only in authorized proposal/work lanes; testing exact revisions; removing blockers; preserving failures; recovery; independent read-back; and delivering one consolidated owner packet.

**HOST-001:** remains an independent execution identity. A simulated workflow is never an independent-host receipt. No host may approve, merge, promote, or decide the owner's ON/OFF state.

## 4. Four-repository binding

This same sanitized pin is attached to the existing proposal lanes; it does not authorize default-branch writes or merges.

| Repository | Role | Existing proposal lane |
|---|---|---|
| MAIN — `future-ai-palang-footprint` | Mother/owner decision reference | PR #234 |
| RAHM / Copy2 — `palang-footprint` (private) | Private evidence, execution, validation and recovery | PR #36 |
| MASTER — `future-ai-palang-footprint-master` | Sanitized common reference and training mirror | PR #10 |
| Copy3 — `palang-footprint-lab` | Public proposal/intake and independent-host experiment lane | PR #7 |

The common root remains POINT-0/GOLDEN. Repository roles and private/public boundaries remain intact. Raw private IN/OUT payloads, private ledger content, credentials, and secrets must never be copied into public mirrors.

## 5. Owner packet — one consolidated delivery

Every owner handoff under this 0.0 point must be delivered as one package, not scattered repo-by-repo messages. The package contains:

1. **Current root and connection:** exact root/chain, the one existing Connection ID, and the observed transport/connection state.
2. **Four-repository read-back:** each repo's role, branch, exact HEAD SHA, changed paths, matching blob SHA, PR state, and whether the content is only proposed or actually merged.
3. **Execution evidence:** exact tested SHA, commands/workflows, PASS/FAIL results, CI state, independent read-back, and durable IN/OUT receipts where they exist.
4. **Open work and blockers:** what is done, open, failed, deferred, or not run; why it is blocked; smallest reversible next action; recovery path.
5. **A/B/C continuity:** status and evidence for the existing A/B/C tasks, preserving their current identities and quota/compensation rules. No new queue or replacement task is created.
6. **Palang Yaar's technical conclusion:** recommended next executable step, risks, proof still missing, and rollback/recovery.
7. **Owner-only decisions:** explicit ON/OFF or merge/promotion decisions, each separated from Palang Yaar's recommendation. No decision is presumed.

## 6. Decision and promotion boundary

- Until the owner issues an explicit ON/OFF instruction, the switch decision is `PENDING_OWNER_DECISION`; this document does not set it to ON or OFF.
- All four repository changes remain proposals until their exact branch/PR state is read back.
- No merge, promotion, protected default-branch write, host admission, credential/permission change, or production activation is authorized by this pin.
- A PR being open, a document being present, or a test passing does not equal owner approval or completion.

## 7. Offline resume command

After connectivity returns, the owner can send this short command:

```text
Resume OWNER-PALANG-ACCESS-RECOVERY-0.0-20261204-001.
Keep POINT-0/GOLDEN → CURRENT-145 → NEXT-051 and the existing Connection ID.
Read the latest live four-repository heads and the private RAHM ledger/Worker receipt.
Continue the same interaction and task lineage; do not create a new root, queue, connection, ID, receipt, or ACK.
Prepare one consolidated owner packet and wait for my ON/OFF and merge decisions.
```

## 8. Proof status at pin creation

This pin defines the common rule and the owner handoff contract. It does **not** by itself prove a live outage detector, persistent transport, independent HOST-001 session, cross-repository byte identity, exact-head CI, live IN/OUT delivery, or recovery after a real disconnect. Each capability remains OPEN until its own exact-SHA evidence and independent read-back are attached.

**Closure rule:** Keep this pin open/reopenable under the existing 0.0 lineage. Corrections are additive; historical receipts are never rewritten to conceal earlier states.
