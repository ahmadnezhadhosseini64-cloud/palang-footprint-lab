# Copy3 portable verification fixture — immutable asset identity

This public fixture contains only the sanitized verifier source, synthetic-image tests, and dependency range copied byte-for-byte from Mother. It contains no owner image bytes, private Library identifiers, raw IN/OUT payloads, or RAHM credentials.

Source Mother commit: `3a0a713fd299cbab5888c364f74af4cde05daa89` (merge of Mother PR #297).
Source blobs:
- verifier: `ec066240c33491aeeafe35f84b194a27904bec0c`
- tests: `1b015315e2d24560aeb88f512caab2b833bb0282`
- dependency: `e16ec25387f98bef6c14f888917b9fb8c592dc9e`

The public workflow runs synthetic regression fixtures on the standard public GitHub-hosted runner. This avoids dependence on the private RAHM runner allocation and does not require the owner to pay for private Actions usage.

The workflow result proves only the verifier's synthetic test behavior on the exact public PR SHA. It does not prove access to, transfer of, or preservation of the canonical owner image. The original remains in its owner-controlled source custody; no substitute is created.
