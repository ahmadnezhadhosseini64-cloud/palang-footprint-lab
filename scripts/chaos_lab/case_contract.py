"""Fail-closed ON/OFF hypothesis and immutable-asset contract for the public LAB.

Only synthetic/sanitized fixtures and disposable targets may be exercised.
This module does not write to Main, alter source assets, or promote evidence
into another repository role.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any


class CaseContractError(ValueError):
    """Raised when a hypothesis case violates the public LAB contract."""


ALLOWED_SCOPES = {"SYNTHETIC", "SANITIZED"}
ALLOWED_MODES = {"ON", "OFF"}
ALLOWED_TARGETS = {"DISPOSABLE"}
VALID_EXPECTED = {"PASS", "FAIL"}


def authorize_case(case: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(case, dict):
        raise CaseContractError("case must be an object")
    required = ("case_id", "mode", "data_scope", "execution_target", "hypothesis",
                "expected_outcome", "actual_outcome")
    for field in required:
        value = case.get(field)
        if not isinstance(value, str) or not value.strip():
            raise CaseContractError(f"{field} is required")
    if case["mode"] not in ALLOWED_MODES:
        raise CaseContractError("mode must be ON or OFF")
    if case["data_scope"] not in ALLOWED_SCOPES:
        raise CaseContractError("only SYNTHETIC or SANITIZED data is permitted")
    if case["execution_target"] not in ALLOWED_TARGETS:
        raise CaseContractError("only DISPOSABLE execution targets are permitted")
    if case["expected_outcome"] not in VALID_EXPECTED or case["actual_outcome"] not in VALID_EXPECTED:
        raise CaseContractError("expected_outcome and actual_outcome must be PASS or FAIL")

    if case["mode"] == "OFF":
        return {
            "case_id": case["case_id"],
            "status": "BLOCKED_OFF",
            "execution_allowed": False,
            "write_allowed": False,
            "promotion_allowed": False,
            "reason": "OFF_MODE_BLOCKS_EXECUTION_AND_MUTATION",
        }

    if case.get("write_requested") is True:
        return {
            "case_id": case["case_id"],
            "status": "BLOCKED_WRITE_REQUEST",
            "execution_allowed": False,
            "write_allowed": False,
            "promotion_allowed": False,
            "reason": "PUBLIC_LAB_HAS_NO_WRITE_AUTHORITY",
        }

    expected = case["expected_outcome"]
    actual = case["actual_outcome"]
    if expected == actual == "PASS":
        status = "PASS_SYNTHETIC_CASE"
    elif expected == actual == "FAIL":
        status = "EXPECTED_FAILURE_RECORDED"
    else:
        status = "UNEXPECTED_RESULT_REQUIRES_EXCAVATION"

    return {
        "case_id": case["case_id"],
        "status": status,
        "execution_allowed": True,
        "write_allowed": False,
        "promotion_allowed": False,
        "expected_outcome": expected,
        "actual_outcome": actual,
        "failure_preserved": actual == "FAIL",
        "next_action": (
            "ROOT_CAUSE_AND_REGRESSION_TEST"
            if status in {"EXPECTED_FAILURE_RECORDED", "UNEXPECTED_RESULT_REQUIRES_EXCAVATION"}
            else "RETAIN_SYNTHETIC_EVIDENCE"
        ),
        "proof_scope": "PUBLIC_SYNTHETIC_ONLY",
    }


def validate_reference_asset(asset: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(asset, dict):
        raise CaseContractError("asset must be an object")
    asset_id = asset.get("asset_id")
    original_sha = asset.get("original_sha256")
    current_sha = asset.get("current_sha256")
    locked = asset.get("reference_locked")
    authorized = asset.get("transform_authorized", False)
    if not isinstance(asset_id, str) or not asset_id.strip():
        raise CaseContractError("asset_id is required")
    for name, value in (("original_sha256", original_sha), ("current_sha256", current_sha)):
        if not isinstance(value, str) or len(value) != 64 or any(c not in "0123456789abcdef" for c in value):
            raise CaseContractError(f"{name} must be a lowercase SHA-256 digest")
    if not isinstance(locked, bool) or not isinstance(authorized, bool):
        raise CaseContractError("reference_locked and transform_authorized must be booleans")

    if current_sha == original_sha:
        return {
            "asset_id": asset_id,
            "status": "REFERENCE_PRESERVED",
            "original_unchanged": True,
            "derivative_allowed": bool(authorized),
            "promotion_allowed": False,
        }

    if not locked:
        return {
            "asset_id": asset_id,
            "status": "MUTABLE_ASSET_CHANGED",
            "original_unchanged": False,
            "derivative_allowed": False,
            "promotion_allowed": False,
        }

    if not authorized:
        return {
            "asset_id": asset_id,
            "status": "BLOCKED_REFERENCE_MUTATION",
            "original_unchanged": False,
            "derivative_allowed": False,
            "promotion_allowed": False,
        }

    derivative_id = asset.get("derivative_asset_id")
    parent_sha = asset.get("derivative_parent_sha256")
    original_still_present = asset.get("original_reference_still_present") is True
    if (not isinstance(derivative_id, str) or not derivative_id.strip()
            or derivative_id == asset_id or parent_sha != original_sha
            or not original_still_present):
        return {
            "asset_id": asset_id,
            "status": "BLOCKED_INVALID_DERIVATIVE_LINEAGE",
            "original_unchanged": original_still_present,
            "derivative_allowed": False,
            "promotion_allowed": False,
        }

    return {
        "asset_id": asset_id,
        "derivative_asset_id": derivative_id,
        "status": "AUTHORIZED_DERIVATIVE_SEPARATE_FROM_REFERENCE",
        "original_unchanged": True,
        "derivative_allowed": True,
        "promotion_allowed": False,
    }


def load_json(path: str) -> dict[str, Any]:
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise CaseContractError("fixture root must be an object")
    return value


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", required=True)
    parser.add_argument("--asset")
    args = parser.parse_args()
    result = {"case": authorize_case(load_json(args.case))}
    if args.asset:
        result["asset"] = validate_reference_asset(load_json(args.asset))
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
