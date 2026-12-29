# Public LAB cryptographic-time pilot

Status: STAGED FOR OWNER REVIEW — NOT ACTIVE.
Scope: public synthetic anchor only.
Fixed anchor: `docs/0.0/anchors/NEXT-051-TIME-ANCHOR-PUBLIC.md`.
Queue: NEXT-051.

## What the pilot does

- Hashes the public-safe fixed anchor with SHA-256.
- Uses Cosign keyless OIDC signing; no long-lived private signing key.
- Requests Sigstore's RFC 3161 signed timestamp when supported by the current Sigstore signing configuration.
- Records transparency-log inclusion and verifies the bundle with a required signed-timestamp threshold.
- Uploads the verification bundle and SHA-256 manifest as a 90-day workflow artifact. The artifact expiry does not erase the public transparency-log entry.
- Uses contents:read and job-scoped id-token:write only. It never writes to the repository, uses no secrets, and does not activate GPR.

## Safety gate

The current LAB Ruleset 28352035 does not require PR or approval, and Host-002 retains write access. Therefore the signer job is owner-actor/main-ref gated and the workflow must not be treated as an active trusted service until the owner enables required PR and approving review and the live Ruleset is re-read. PR validation has no id-token permission and cannot create timestamps.

## Verification

Expected signer identity:
`https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint-lab/.github/workflows/palang-public-anchor-attestation.yml@refs/heads/main`

Issuer:
`https://token.actions.githubusercontent.com`

Verification must require `--timestamp-threshold=1`. A successful workflow run is not enough: preserve and independently verify the bundle, timestamp, transparency inclusion and source blob.

No private payload, private hash, private source SHA, private run/job identifier or credential may be copied into this public pilot.
OPEN_END = TRUE
