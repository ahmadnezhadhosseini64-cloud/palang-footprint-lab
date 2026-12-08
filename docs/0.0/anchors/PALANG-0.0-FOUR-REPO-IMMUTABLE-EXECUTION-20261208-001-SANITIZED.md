# Sanitized four-repository immutable execution receipt

- Anchor ID: `PALANG-0.0-FOUR-REPO-IMMUTABLE-EXECUTION-20261208-001`
- Parent: `POINT-0/GOLDEN → CURRENT-145 → sole NEXT-051 → existing GPR`
- Existing Connection ID: `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPR-GPR-TASKENGINE-001`
- Policy ID: `PALANG-ASSET-IDENTITY-LOCK-20261208-001`
- Status: **FOUR REPOSITORY MAIN READ-BACK COMPLETE / LIVE GPR AND ORIGINAL BINARY MIRROR OPEN**

## Promotion receipts

| Role | Repository | Merged PRs | Latest merge receipt |
|---|---|---:|---|
| Mother / MAIN | `future-ai-palang-footprint` | #297, #298, #299 | `93c0d86bf2fc37adec01b0162ce78afc23f4f320` |
| RAHM / Copy2 | `palang-footprint` | #68, #69, #70 | `30b311a622b93af23cb1354e312273714d3b10ef` |
| MASTER | `future-ai-palang-footprint-master` | #42, #43 | `5eed5ca4ea5a0bc8d65a1e103194eeac6f57c616` |
| Copy3 / Lab | `palang-footprint-lab` | #29, #30, #31 | `95ceaec39ee3122e4866034b946b45d5b95c9844` |

README read-back from all four default main branches found the same policy ID. Mother and RAHM carry byte-identical verifier, tests and dependency blobs:
- verifier: `ec066240c33491aeeafe35f84b194a27904bec0c`
- tests: `1b015315e2d24560aeb88f512caab2b833bb0282`
- requirements: `e16ec25387f98bef6c14f888917b9fb8c592dc9e`

## Executed tests

- Copy3 public runner `48012592062`, exact candidate SHA `21da0104260191e1dbe956676253614b861b98e1`: 9/9 synthetic image identity tests PASS; Python 3.12.16; Pillow 12.3.0; py_compile PASS.
- Copy3 portable RAHM runtime run `47806150048`, exact Copy2 source candidate `04f6949016c0c7b9f49c435f9005bf54b7155d92`: exact core blobs verified; 59/59 synthetic regression tests PASS using fake in-memory persistence.
- Private RAHM Actions jobs on PR #68 had runner-allocation failures with no executable steps. They are TEST NOT RUN, not test assertion failures and not PASS. The public free-runner route avoids dependence on paid private Actions without pretending to satisfy a required private hosted check.

## Immutable original-image boundary

Canonical reference: `PALANG-IMAGE-REF-0.0-0001`. The owner-designated PNG fingerprint is recorded in Mother; exact-original verification requires the binary SHA-256, byte count, consistent format/MIME/extension and actual destination read-back. The separate WebP comparison specimen returned PIXEL_MISMATCH and is not a replacement.

The original binary has not been stored and independently read back as a Git blob in all four repositories. It remains in owner-controlled source custody. If exact bytes cannot be retrieved, report `ORIGINAL UNAVAILABLE`; never generate a substitute. A derivative receives a separate asset ID and digest.

## IN/OUT and delivery boundary

The current interaction has separate private IN/OUT custody events `EVT-0379` and `EVT-0380`, each with an independent custody time binding. Raw payloads remain in private RAHM only. Owner client-send and assistant UI emission times are UNKNOWN / NOT EXPOSED; custody timestamps are not substituted for them. This is manual capture of this bounded interaction, not proof of universal automatic ChatGPT capture. User-visible delivery ACK is not claimed.

## Process deviation disclosure

The sanitized policy document was initially added to MASTER main through a direct Contents API commit before its Reference Index pointer was promoted by PR #42. No private payload, owner binary, credentials or Library identifiers were exposed. This was a route deviation from PR-only promotion and is disclosed in the Mother canonical anchor.

GPR remains **OFF / NOT VERIFIED**. Live two-way transport, receiver ACK, destination read-back across live endpoints, interruption recovery, ChatGPT producer capture and user-visible ACK remain open. No new root, queue or Connection ID is created.


## Append-only canonical source read-back — EVT-0381

The owner-controlled original PNG was materialized read-only from its Library source and fingerprinted. SHA-256 `6cef33d6e6bfaeca6b5f1ccedd2d190c26aa03f1ca5fe832181d6ab12f32184`; 2,563,462 bytes; PNG; 1536 × 1024. It matches the canonical Mother manifest. No image transformation or write-back occurred.

This proves exact bytes in owner Library custody only. The original binary is not yet stored and read back as a Git blob in all four repositories. The separate WebP remains a comparison specimen, not a replacement. GPR remains OFF / NOT VERIFIED. Private raw IN/OUT and Library identifiers remain excluded from this mirror.


## Append-only independent clean-workspace repeat — EVT-0382

Copy3 run `48013962420` on exact candidate `6fffa5eacdd28a2e192e2bf05e93d86f30b5a60c` completed two separate public hosted-runner jobs. The primary job passed 9/9 synthetic tests and compile; the independent clean-workspace job repeated the same 9/9 tests and compile successfully. Copy3 PR #34 merged at `2340cbd19aef81acf8c6eb174d4ad36657540ba1`.

This is reproducibility evidence for synthetic fixtures only. It does not prove original-binary transfer or live GPR. Raw IN/OUT remains private to RAHM.


## Owner authority and continuation receipt — EVT-0383 (2026-12-08)

- Owner IN `EVT-0383` authorizes Palang-Yaar to carry out routine technical investigation, implementation, testing, evidence capture, Library custody and PR-based propagation across the four designated repositories, following the ordered route Copy3/Lab → private RAHM → sanitized MASTER → canonical Mother.
- The full owner payload is retained only in owner Library custody and private RAHM. This public Lab receipt contains no verbatim owner text, private Library identifiers or secrets.
- Independent custody time: `2026-12-08T08:35:51Z / 2026-12-08T12:05:51+03:30`. Payload SHA-256: `381dec1249850ce18abc48b001ad925bbcfe1242889328d1f18c79088329e203`.
- Scope is bounded by the existing POINT-0/GOLDEN → CURRENT-145 → sole NEXT-051 chain and existing connection; no new root, queue or connection is created. Protected-branch rules and external approvals remain in force; no bypass or false merge claim is permitted.
- This grants execution authority within available connected tools and sessions. It does not create background monitoring or automatic ChatGPT capture. Live GPR, delivery ACK and user-visible ACK remain unverified until separately evidenced.
- Status: owner IN captured in Library; this sanitized Lab receipt is proposed for PR promotion and requires merge/read-back evidence.


## Sanitized assistant OUT receipt — EVT-0384 (2026-12-08)

- Assistant OUT `EVT-0384` is stored in owner Library and private RAHM with an independent time binding. Full OUT text and raw payload are not copied to public Lab.
- Custody time: `2026-12-08T08:39:24Z / 2026-12-08T12:09:24+03:30`. Payload SHA-256: `ed9eaf1a8c8c01cf311491efd1bbc509e45d4b02b93f452cd639b0a1ad1ef398`.
- RAHM private PR #76 merged at `6041c26d3b328503eb33cd011cb10ed0b9cf8e89`; it carries the verbatim OUT, independent time binding and README index.
- Related owner IN `EVT-0383` completed its ordered promotion: Lab PR #36, RAHM PR #75, MASTER PR #47, Mother PR #304; all four are merged and their receipts are recorded in the Mother canonical anchor.
- Assistant UI emission time and user-visible ACK remain UNKNOWN / NOT EXPOSED. GPR remains OFF / NOT VERIFIED. No background monitoring or automatic capture is claimed.
