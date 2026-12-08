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
