import unittest

from public_data_redaction_gate import (
    IMMUTABLE_REFERENCE_PATH,
    PrivacyGateError,
    scan_public_text,
    validate_changed_content,
    validate_reference_blob,
)


class PublicDataRedactionGateTests(unittest.TestCase):
    def test_masked_national_id_is_allowed(self):
        self.assertEqual(scan_public_text("sample.md", "کد ملی: ****"), [])

    def test_unmasked_national_id_after_label_is_rejected(self):
        findings = scan_public_text("sample.md", "کد ملی: ۱۲۳۴۵۶۷۸۹۰")
        self.assertIn("UNMASKED_SENSITIVE_LABEL_VALUE", findings)

    def test_masked_mobile_is_allowed(self):
        self.assertEqual(scan_public_text("sample.md", "شماره موبایل: ****"), [])

    def test_unmasked_iran_mobile_is_rejected(self):
        findings = scan_public_text("sample.md", "شماره موبایل: ۰۹۱۲۳۴۵۶۷۸۹")
        self.assertIn("UNMASKED_IRAN_MOBILE", findings)

    def test_unmasked_email_is_rejected(self):
        findings = scan_public_text("sample.md", "ایمیل: ahmad@example.com")
        self.assertIn("UNMASKED_EMAIL", findings)

    def test_unmasked_iban_is_rejected(self):
        findings = scan_public_text("sample.md", "IBAN: DE89370400440532013000")
        self.assertIn("UNMASKED_IBAN", findings)

    def test_unmasked_home_address_is_rejected(self):
        findings = scan_public_text("sample.md", "Home address: 12 Example Street")
        self.assertIn("UNMASKED_SENSITIVE_LABEL_VALUE", findings)

    def test_masked_id_does_not_hide_unmasked_address_on_same_line(self):
        findings = scan_public_text("sample.md", "National ID: ****; Home address: Berlin Mitte")
        self.assertIn("UNMASKED_SENSITIVE_LABEL_VALUE", findings)

    def test_expected_reference_blob_is_required(self):
        validate_reference_blob("80edcdfab2e0ae29b4a908412958f7d13b38c13a")
        with self.assertRaisesRegex(PrivacyGateError, "REFERENCE_00_BASELINE_BLOB_MISMATCH"):
            validate_reference_blob("0000000000000000000000000000000000000000")

    def test_api_token_is_rejected(self):
        findings = scan_public_text("sample.md", "token ghp_" + "A" * 36)
        self.assertIn("POSSIBLE_SECRET_OR_TOKEN", findings)

    def test_public_certificate_placeholders_do_not_trigger(self):
        text = (
            "نام و نام خانوادگی: احمد نژادحسینی\n"
            "کد ملی: ............................\n"
            "Official Email: ....................\n"
            "Telephone: ....................\n"
            "شماره پرسنلی: ۱۴۰۰\n"
        )
        self.assertEqual(scan_public_text("REFERENCE-00-fixture.md", text), [])

    def test_immutable_reference_path_is_rejected_even_when_content_is_safe(self):
        with self.assertRaisesRegex(PrivacyGateError, "IMMUTABLE_REFERENCE_PATH_MODIFIED"):
            validate_changed_content([IMMUTABLE_REFERENCE_PATH], {IMMUTABLE_REFERENCE_PATH: b"safe"})

    def test_safe_successor_file_is_accepted(self):
        result = validate_changed_content(
            ["certificate/REVISION-01.md"],
            {"certificate/REVISION-01.md": "کد ملی: ****\n".encode("utf-8")},
        )
        self.assertEqual(result["status"], "PUBLIC_DATA_REDACTION_GATE_PASS")
        self.assertTrue(result["immutable_reference_unchanged"])

    def test_unmasked_contact_data_fails(self):
        with self.assertRaisesRegex(PrivacyGateError, "PUBLIC_DATA_REDACTION_REQUIRED"):
            validate_changed_content(
                ["certificate/proposal.md"],
                {"certificate/proposal.md": "شماره موبایل: 09123456789".encode("utf-8")},
            )


if __name__ == "__main__":
    unittest.main()
