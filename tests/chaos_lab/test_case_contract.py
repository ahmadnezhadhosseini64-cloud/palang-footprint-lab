import unittest

from scripts.chaos_lab.case_contract import (
    CaseContractError,
    authorize_case,
    validate_reference_asset,
)

SHA_A = "a" * 64
SHA_B = "b" * 64


def case(**changes):
    value = {
        "case_id": "SYN-001",
        "mode": "ON",
        "data_scope": "SYNTHETIC",
        "execution_target": "DISPOSABLE",
        "hypothesis": "expected behavior holds",
        "expected_outcome": "PASS",
        "actual_outcome": "PASS",
        "write_requested": False,
    }
    value.update(changes)
    return value


def asset(**changes):
    value = {
        "asset_id": "SYN-ASSET-001",
        "original_sha256": SHA_A,
        "current_sha256": SHA_A,
        "reference_locked": True,
        "transform_authorized": False,
    }
    value.update(changes)
    return value


class OnOffCaseTests(unittest.TestCase):
    def test_on_runs_only_synthetic_disposable_without_write(self):
        result = authorize_case(case())
        self.assertEqual(result["status"], "PASS_SYNTHETIC_CASE")
        self.assertTrue(result["execution_allowed"])
        self.assertFalse(result["write_allowed"])
        self.assertFalse(result["promotion_allowed"])

    def test_off_blocks_execution_and_write(self):
        result = authorize_case(case(mode="OFF"))
        self.assertEqual(result["status"], "BLOCKED_OFF")
        self.assertFalse(result["execution_allowed"])
        self.assertFalse(result["write_allowed"])

    def test_private_data_is_rejected(self):
        with self.assertRaises(CaseContractError):
            authorize_case(case(data_scope="PRIVATE"))

    def test_main_target_is_rejected(self):
        with self.assertRaises(CaseContractError):
            authorize_case(case(execution_target="MAIN"))

    def test_write_request_is_blocked(self):
        result = authorize_case(case(write_requested=True))
        self.assertEqual(result["status"], "BLOCKED_WRITE_REQUEST")
        self.assertFalse(result["write_allowed"])

    def test_intentionally_wrong_case_is_preserved_as_expected_failure(self):
        result = authorize_case(case(expected_outcome="FAIL", actual_outcome="FAIL"))
        self.assertEqual(result["status"], "EXPECTED_FAILURE_RECORDED")
        self.assertTrue(result["failure_preserved"])
        self.assertEqual(result["next_action"], "ROOT_CAUSE_AND_REGRESSION_TEST")
        self.assertFalse(result["promotion_allowed"])

    def test_unexpected_result_is_not_pass(self):
        result = authorize_case(case(expected_outcome="PASS", actual_outcome="FAIL"))
        self.assertEqual(result["status"], "UNEXPECTED_RESULT_REQUIRES_EXCAVATION")
        self.assertFalse(result["promotion_allowed"])

    def test_failed_hypothesis_is_never_promoted_to_main(self):
        result = authorize_case(case(actual_outcome="FAIL"))
        self.assertFalse(result["promotion_allowed"])


class ImmutableAssetTests(unittest.TestCase):
    def test_locked_reference_with_same_hash_is_preserved(self):
        result = validate_reference_asset(asset())
        self.assertEqual(result["status"], "REFERENCE_PRESERVED")
        self.assertTrue(result["original_unchanged"])

    def test_unapproved_mutation_of_locked_reference_is_blocked(self):
        result = validate_reference_asset(asset(current_sha256=SHA_B))
        self.assertEqual(result["status"], "BLOCKED_REFERENCE_MUTATION")
        self.assertFalse(result["derivative_allowed"])

    def test_authorized_derivative_must_preserve_parent_and_original(self):
        result = validate_reference_asset(asset(
            current_sha256=SHA_B,
            transform_authorized=True,
            derivative_asset_id="SYN-ASSET-001-D1",
            derivative_parent_sha256=SHA_A,
            original_reference_still_present=True,
        ))
        self.assertEqual(result["status"], "AUTHORIZED_DERIVATIVE_SEPARATE_FROM_REFERENCE")
        self.assertTrue(result["original_unchanged"])
        self.assertFalse(result["promotion_allowed"])

    def test_derivative_without_parent_link_is_blocked(self):
        result = validate_reference_asset(asset(
            current_sha256=SHA_B,
            transform_authorized=True,
            derivative_asset_id="SYN-ASSET-001-D1",
            derivative_parent_sha256=SHA_B,
            original_reference_still_present=True,
        ))
        self.assertEqual(result["status"], "BLOCKED_INVALID_DERIVATIVE_LINEAGE")

    def test_reference_tamper_remains_blocked_even_with_bad_derivative(self):
        result = validate_reference_asset(asset(
            current_sha256=SHA_B,
            transform_authorized=True,
            derivative_asset_id="SYN-ASSET-001",
            derivative_parent_sha256=SHA_A,
            original_reference_still_present=False,
        ))
        self.assertEqual(result["status"], "BLOCKED_INVALID_DERIVATIVE_LINEAGE")

    def test_invalid_digest_is_rejected(self):
        with self.assertRaises(CaseContractError):
            validate_reference_asset(asset(original_sha256="not-a-hash"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
