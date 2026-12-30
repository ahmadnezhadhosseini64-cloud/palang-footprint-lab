"""HEAD-locked four-replica evidence gate.

PASS means all four independently generated EXECUTED receipts are valid and
match the four current Main commit SHAs. It does not perform central acceptance,
write to Mother, allocate EVT-0398, or assert that the central gate is complete.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import re
from typing import Any

from tools.palang_daily_replica.contract import (
    ContractError,
    REPOSITORY_ROLES,
    reconcile_receipts,
    validate_receipt,
)

_SHA40 = re.compile(r"^[0-9a-f]{40}$")
EXPECTED_REPOSITORIES = tuple(sorted(REPOSITORY_ROLES))


class Outcome(str, Enum):
    PASS = "PASS"
    HOLD = "HOLD"
    STALE = "STALE"


@dataclass(frozen=True)
class Acceptance:
    outcome: Outcome
    reasons: tuple[str, ...]
    missing: tuple[str, ...]
    duplicate_repositories: tuple[str, ...]
    stale: tuple[str, ...]
    phase_id: str | None
    valid_receipt_count: int
    reconciliation_state: str
    central_acceptance: str = "NOT_ACCEPTED"
    central_write_performed: bool = False
    evt_0398_allocated: bool = False


def _hold(
    reasons: list[str],
    *,
    missing: tuple[str, ...] = (),
    duplicates: tuple[str, ...] = (),
    phase_id: str | None = None,
    valid_count: int = 0,
    reconciliation_state: str = "NOT_RUN",
) -> Acceptance:
    return Acceptance(
        outcome=Outcome.HOLD,
        reasons=tuple(reasons),
        missing=missing,
        duplicate_repositories=duplicates,
        stale=(),
        phase_id=phase_id,
        valid_receipt_count=valid_count,
        reconciliation_state=reconciliation_state,
    )


def accept(
    receipts: list[dict[str, Any]],
    current_heads: dict[str, str],
) -> Acceptance:
    """Return PASS only for four valid EXECUTED receipts on the exact current HEADs."""
    if not isinstance(receipts, list):
        return _hold(["receipts must be a list of four canonical receipt objects"])
    if not isinstance(current_heads, dict):
        return _hold(["current_heads must be a repository-to-commit mapping"])

    if set(current_heads) != set(EXPECTED_REPOSITORIES):
        return _hold(["current_heads must contain exactly the four registered repositories"])
    if any(not isinstance(current_heads[repo], str) or not _SHA40.fullmatch(current_heads[repo])
           for repo in EXPECTED_REPOSITORIES):
        return _hold(["every current Main head must be a full 40-character Git commit SHA"])

    by_repository: dict[str, dict[str, Any]] = {}
    duplicates: set[str] = set()
    reasons: list[str] = []
    valid_count = 0

    for index, receipt in enumerate(receipts):
        if not isinstance(receipt, dict):
            reasons.append(f"receipt[{index}] is not an object")
            continue
        repository = receipt.get("repository")
        if not isinstance(repository, str) or repository not in REPOSITORY_ROLES:
            reasons.append(f"receipt[{index}] has an unknown or malformed repository identity")
            continue
        if repository in by_repository:
            duplicates.add(repository)
            continue
        try:
            validate_receipt(receipt)
        except (ContractError, TypeError, KeyError, ValueError) as exc:
            reasons.append(f"{repository}: invalid receipt: {exc}")
            continue
        valid_count += 1
        by_repository[repository] = receipt

    missing = tuple(sorted(set(EXPECTED_REPOSITORIES) - set(by_repository)))
    if duplicates:
        reasons.append("duplicate receipt repository identities are not permitted")
    if len(receipts) != 4:
        reasons.append("exactly four receipts are required")
    if missing:
        reasons.append("one or more repository receipts are missing")
    if reasons:
        return _hold(
            reasons,
            missing=missing,
            duplicates=tuple(sorted(duplicates)),
            valid_count=valid_count,
        )

    phases = {receipt.get("phase_id") for receipt in by_repository.values()}
    if len(phases) != 1:
        return _hold(
            ["all four receipts must identify the same A/B/C phase window"],
            valid_count=valid_count,
        )
    phase_id = next(iter(phases))
    if not isinstance(phase_id, str):
        return _hold(["phase identity is malformed"], valid_count=valid_count)

    non_executed = tuple(sorted(
        repo for repo, receipt in by_repository.items()
        if receipt.get("status") != "EXECUTED"
    ))
    if non_executed:
        return _hold(
            ["all four replicas must report EXECUTED; blocked/failed evidence cannot pass"],
            phase_id=phase_id,
            valid_count=valid_count,
        )

    reconciliation = reconcile_receipts(list(by_repository.values()))
    phase_summary = reconciliation.get("phases", {}).get(phase_id, {})
    reconciliation_state = phase_summary.get("state", "NOT_RUN")
    if (
        reconciliation.get("overall_state") == "CONFLICT_UNRESOLVED"
        or reconciliation_state != "FOUR_REPLICA_EVIDENCE_PRESENT_PENDING_CENTRAL_ACCEPTANCE"
    ):
        return _hold(
            ["shared receipt contract reports conflict or incomplete four-replica evidence"],
            phase_id=phase_id,
            valid_count=valid_count,
            reconciliation_state=reconciliation_state,
        )

    stale = tuple(sorted(
        repo for repo, receipt in by_repository.items()
        if receipt.get("source_sha") != current_heads[repo]
    ))
    if stale:
        return Acceptance(
            outcome=Outcome.STALE,
            reasons=tuple(
                f"{repo}: receipt source SHA does not match current Main HEAD"
                for repo in stale
            ),
            missing=(),
            duplicate_repositories=(),
            stale=stale,
            phase_id=phase_id,
            valid_receipt_count=valid_count,
            reconciliation_state=reconciliation_state,
        )

    return Acceptance(
        outcome=Outcome.PASS,
        reasons=(),
        missing=(),
        duplicate_repositories=(),
        stale=(),
        phase_id=phase_id,
        valid_receipt_count=valid_count,
        reconciliation_state=reconciliation_state,
        central_acceptance="NOT_ACCEPTED",
        central_write_performed=False,
        evt_0398_allocated=False,
    )
