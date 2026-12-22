import tempfile
import unittest
from pathlib import Path

from sidekik.scanner import audit_project
from sidekik.report import render_json, render_markdown


class AuditProjectTests(unittest.TestCase):
    def test_reports_missing_basics(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = audit_project(tmp)
            rule_ids = {finding.rule_id for finding in report.findings}
            self.assertIn("DOC001", rule_ids)
            self.assertIn("TEST001", rule_ids)
            expected = 100 - sum(
                {"critical": 30, "high": 18, "medium": 10, "low": 4}[f.severity]
                for f in report.findings
            )
            self.assertEqual(report.score, max(0, expected))

    def test_detects_possible_secret_without_exposing_value(self):
        secret = "sk_live_1234567890abcdef"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "settings.py").write_text(f'api_key = "{secret}"\n', encoding="utf-8")
            report = audit_project(root)
            matches = [f for f in report.findings if f.rule_id == "SECRET002"]
            self.assertEqual(len(matches), 1)
            self.assertNotIn(secret, matches[0].detail)
            self.assertNotIn(secret, render_markdown(report))
            self.assertNotIn(secret, render_json(report))

    def test_ignores_virtual_environment_and_git_directories(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".venv").mkdir()
            (root / ".venv" / "leak.py").write_text('password = "example-password-123"\n')
            (root / ".git").mkdir()
            (root / ".git" / "config").write_text('password = "example-password-123"\n')
            report = audit_project(root)
            self.assertFalse(any(f.rule_id == "SECRET002" for f in report.findings))

    def test_invalid_path_raises(self):
        with self.assertRaises(ValueError):
            audit_project("/definitely/not/a/real/project/path")


if __name__ == "__main__":
    unittest.main()
