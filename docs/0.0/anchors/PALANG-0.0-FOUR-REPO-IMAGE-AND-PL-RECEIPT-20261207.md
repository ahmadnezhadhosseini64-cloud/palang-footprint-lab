# Public-safe four-repository receipt — immutable image and EVT-0369

- Receipt ID: PALANG-LAB-PUBLIC-RECEIPT-IMAGE-EVT0369-20261207-001
- Canonical root: POINT-0/GOLDEN → CURRENT-145 → sole NEXT-051.
- Existing Connection ID: PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001.
- Immutable image reference: PALANG-IMAGE-REF-0.0-0001.
- Original PNG SHA-256: `6cef33d6e6bfaeca6b5f1cc6edd2d190c26aa03f1ca5fe832181d6ab12f32184`.

## Receipts

- RAHM / Copy2 image custody PR #61 merged at `e72cd4e10538753ebdd853ea2c532a2c33bf6e7c`.
- RAHM / Copy2 owner continuation PR #62 merged at `4113319233707cee20bf3ad3a41e6e1094239e09`.
- MASTER image mirror PR #30 merged at `e8afda46dec4005eda29d1b90717951bbad57749`.
- MASTER EVT-0369 mirror PR #32 merged at `7351c2e584637ca00edac39ddee0dd91a9587df1`.
- MASTER Mother-receipt correction PR #33 merged at `c5b5eb924646326a83a7fa1905597edd0cedf0a4`.
- Mother image and owner-IN registration PR #289 merged at `432752c736f484d08254a3e56f178cc86f34ae99`.
- Mother current owner-continuation PR #292 merged at `b8433a532d811b73c83304d180e56e13e733cb0e`; seven changed destinations were independently fetched from Mother main after merge.

## Exact source image custody

The original generated PNG and the owner's persistent Library copy were independently materialized and compared byte-for-byte. Both were 2,563,462 bytes and both had SHA-256 `6cef33d6e6bfaeca6b5f1cc6edd2d190c26aa03f1ca5fe832181d6ab12f32184`; byte comparison returned `BYTE_FOR_BYTE_IDENTICAL`.

This proves the original file and Library copy are identical. It does **not** prove the PNG binary has been committed to a GitHub repository. GitHub binary-copy remains OPEN.

## Current gates

- This public Lab proposal remains OPEN / UNMERGED. Active ruleset `COPY3-LAB-MAIN-PROTECTION` requires Code Owner review, and the current PR has no review. There is no bypass authority; the PR is not to be self-merged.
- RAHM hosted jobs with runner allocation failure and zero steps are NOT RUN, not PASS. No CI pass is asserted for the RAHM image/event commits.
- No live GPR, transport, destination ACK, user ACK or production activation is inferred. GPR remains OFF / NOT VERIFIED.
- No raw owner text, credentials, private Library identifiers or private evidence are exposed in Lab.

This is a public-safe pointer/receipt only, not a promotion or four-repository main synchronization claim.
