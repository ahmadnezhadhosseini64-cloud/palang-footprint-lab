#!/usr/bin/env python3
"""Read-only Copy3 readiness check for the owner-directed host-entry path."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
required = [
    "docs/0.0/anchors/PALANG-ROOT-COMMON-OWNER-PL-BIRTH-20261202-001.md",
    "docs/architecture/BEHAVIOR-OBSERVATORY/PALANG-HUMAN-ICEBERG-MODEL-001.md",
    "docs/architecture/RESEARCH-INTAKE/AI-HUMAN-INTERACTION-RESEARCH-WATCHLIST-001.md",
    "docs/architecture/COPY3-OPEN-PROPOSAL-INTAKE-AND-PALANG-FIRST-TRIAGE-001.md",
    "tests/test_copy3_host_readiness.py",
]
missing = [item for item in required if not (ROOT / item).is_file()]
if missing:
    print("COPY3_READINESS=FAIL")
    print("MISSING_FILES=", missing)
    sys.exit(1)
root = (ROOT / required[0]).read_text()
intake = (ROOT / required[3]).read_text()
assert "POINT-0/GOLDEN" in root and "NEXT-051" in root
assert "Any person or AI host may submit" in intake
assert "Palang Yaar, not the submitter" in intake
assert "The owner alone decides" in intake
print("COPY3_READINESS=PASS")
print("COPY3_PUBLIC_PROPOSAL_INTAKE=OPEN")
print("PALANG_FIRST_PASS_TRIAGE=REQUIRED")
print("PRIVATE_PL_ACCESS_FOR_SUBMITTER=NOT_GRANTED")
print("MAIN_PROMOTION=OWNER_ONLY")
print("LIVE_GPR=NOT_VERIFIED")
