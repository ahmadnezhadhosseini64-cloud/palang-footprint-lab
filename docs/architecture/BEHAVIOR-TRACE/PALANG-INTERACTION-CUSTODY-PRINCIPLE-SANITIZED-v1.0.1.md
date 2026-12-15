# Palang Interaction Custody Principle — public sanitized v1.0.1

## Scope

This document is a public-safe statement of the interaction-custody architecture. It contains no owner conversations, private event payloads, private ledger rows, credentials, private hashes or runtime secrets.

## Required private custody

For each project interaction that is actually processed by an authorized Palang workflow:

- Preserve the original input and actual response as separate records; do not replace exact source with a summary.
- Assign independent record/event identities and parent links.
- Capture separate UTC processing/capture timestamps and derive any local-time equivalent from the same UTC instant. Never invent a client-send time that the source does not expose.
- Store SHA-256 and exact UTF-8 byte counts for payloads.
- Keep the full-fidelity append-only event stream in its authorized private repository, with a matching owner-facing reference where required.
- Fetch records back from their destinations and verify exact content/digests before marking them verified.
- Record incomplete responses, disconnects, failed writes and failed reads as explicit OPEN/BLOCKED/FAILED states; never silently drop or fabricate a missing event.
- Keep corrections append-only and preserve prior source versions.

## Repository and privacy boundary

The public lab may contain only sanitized rules, metadata, synthetic fixtures and test evidence. Raw owner input/output, private event rows, private payload hashes, credentials and secrets remain outside the public repository. Private execution and owner approval boundaries are unchanged.

## Runtime honesty

This policy does not prove a universal native chat capture hook, deployed worker, background monitor or production integration. Such capabilities remain unverified until an authorized producer is actually connected and independent execution/read-back evidence exists.

## Continuity model

A reconnect resumes from one confirmed stable pointer and one canonical private ledger. It does not create a parallel root, task, queue or duplicate ledger. The public mirror is reference-only and carries no owner write authority.
