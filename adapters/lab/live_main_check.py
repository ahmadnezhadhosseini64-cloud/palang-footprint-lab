"""Live, read-only integration check against the current public LAB Main."""
from __future__ import annotations

import json
import os
import sys

from adapters.lab.adapter import AdapterError, LabAdapter
from adapters.lab.github_transport import GitHubReadOnlyTransport


def main() -> int:
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise AdapterError("GITHUB_TOKEN is required for the bounded live Main read")
    adapter = LabAdapter(GitHubReadOnlyTransport(token=token))
    plan = adapter.plan()
    result = adapter.verify(plan, expected_blobs=plan.contract_blobs)
    if not result.verified:
        print(json.dumps({
            "status": "FAIL",
            "repository": plan.repository,
            "head": plan.head,
            "reasons": list(result.reasons),
        }, sort_keys=True))
        return 1
    receipt = adapter.emit_receipt(plan, expected_blobs=plan.contract_blobs)
    print(json.dumps({
        "status": "PASS",
        "observation_type": receipt.observation_type,
        "repository": receipt.repository,
        "source_head": receipt.source_head,
        "contract_blobs": dict(sorted(receipt.contract_blobs.items())),
        "observation_sha256": receipt.sha256(),
        "phase_execution": receipt.phase_execution,
        "canonical_phase_receipt": receipt.canonical_phase_receipt,
        "central_acceptance": receipt.central_acceptance,
    }, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except AdapterError as exc:
        print(json.dumps({"status": "ERROR", "reason": str(exc)}, sort_keys=True), file=sys.stderr)
        raise SystemExit(2)
