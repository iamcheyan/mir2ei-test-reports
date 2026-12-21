import importlib.util
from pathlib import Path
import unittest

SCANNER = Path(__file__).parents[1] / "tools" / "privacy_scan.py"
spec = importlib.util.spec_from_file_location("privacy_scan", SCANNER)
privacy_scan = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(privacy_scan)


class PrivacyScanRegressionTests(unittest.TestCase):
    def setUp(self):
        privacy_scan.private_identifiers = lambda: ["synthetic" + "marker", "b" + "ox"]

    def test_identifier_substrings_in_ordinary_control_names_are_allowed(self):
        for name in ("ChatTextBox", "UsernameBox", "BoxModel", "ésyntheticmarkerz"):
            with self.subTest(name=name):
                self.assertFalse(privacy_scan.findings("README.md", name.encode()))

    def test_complete_private_identifier_is_still_blocked(self):
        sample = "synthetic" + "marker"
        for text in ("owner: " + sample, "owner: (" + "b" + "ox)"):
            findings = privacy_scan.findings("README.md", text.encode())
            self.assertIn("local-personal-identifier", [kind for kind, _ in findings])

    def test_sensitive_samples_remain_blocked(self):
        cases = (
            (("pass" + "word = '" + "secret-value-123'"), "credential-assignment"),
            (("ghp" + "_ABCDEFGHIJKLMNOPQRSTUVWXYZ123456"), "provider-token"),
            (("-----BEGIN " + "PRIVATE KEY-----"), "private-key"),
        )
        for text, category in cases:
            with self.subTest(category=category):
                findings = privacy_scan.findings("README.md", text.encode())
                self.assertIn(category, [kind for kind, _ in findings])

    def test_safe_report_fixture_passes(self):
        text = (
            "Zircon M01 r24 report\n"
            "HUD input focus and Escape restore movement.\n"
            "Source branch and anonymized test role are recorded.\n"
        )
        self.assertEqual([], privacy_scan.findings("README.md", text.encode()))


if __name__ == "__main__":
    unittest.main()
