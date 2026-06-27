from __future__ import annotations

from contextlib import closing
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest


class EndToEndAcceptanceTests(unittest.TestCase):
    def test_full_mvp_cli_flow(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            vault_path = Path(temporary_directory) / "health-vault"

            self._run("init", str(vault_path))
            self._run(
                "add-source",
                str(vault_path),
                "--id",
                "clinic-note-2026-01-10",
                "--title",
                "Clinic note",
                "--kind",
                "clinic_document",
                "--date",
                "2026-01-10",
                "--evidence",
                "M1",
            )
            self._run(
                "add-source",
                str(vault_path),
                "--id",
                "home-note-2026-01-11",
                "--title",
                "Home note",
                "--kind",
                "home_note",
                "--date",
                "2026-01-11",
                "--evidence",
                "M5",
            )
            self._run(
                "add-diagnosis",
                str(vault_path),
                "--condition",
                "Hypertension",
                "--status",
                "active",
                "--date",
                "2026-01-10",
                "--evidence",
                "M1",
                "--source",
                "clinic-note-2026-01-10",
            )
            m5_diagnosis = self._run(
                "add-diagnosis",
                str(vault_path),
                "--condition",
                "Migraine",
                "--status",
                "uncertain",
                "--date",
                "2026-01-11",
                "--evidence",
                "M5",
                "--source",
                "home-note-2026-01-11",
            )
            self.assertIn("unconfirmed diagnosis hypothesis", m5_diagnosis.stdout)
            self._run(
                "add-medication",
                str(vault_path),
                "--name",
                "Example med",
                "--status",
                "active",
                "--start-date",
                "2026-01-10",
                "--evidence",
                "M1",
                "--source",
                "clinic-note-2026-01-10",
            )
            self._run(
                "add-event",
                str(vault_path),
                "--title",
                "Chest discomfort after exercise",
                "--kind",
                "symptom",
                "--date",
                "2026-01-11",
                "--evidence",
                "M5",
                "--source",
                "home-note-2026-01-11",
            )

            validate = self._run("validate", str(vault_path))
            self.assertIn("SQLite index updated", validate.stdout)
            self._run("visit-prep", str(vault_path))
            self._run("report", str(vault_path), "--from", "2026-01-10", "--to", "2026-01-11")

            self.assertTrue((vault_path / "reports" / "visit-prep.md").is_file())
            self.assertTrue((vault_path / "reports" / "health-report.md").is_file())
            self.assertEqual(self._count(vault_path, "sources"), 2)
            self.assertEqual(self._count(vault_path, "records"), 4)
            self.assertEqual(self._count(vault_path, "diagnoses"), 2)
            self.assertEqual(self._count(vault_path, "medications"), 1)
            self.assertEqual(self._count(vault_path, "events"), 1)

            report_text = (vault_path / "reports" / "health-report.md").read_text(encoding="utf-8")
            visit_text = (vault_path / "reports" / "visit-prep.md").read_text(encoding="utf-8")
            for text in (report_text, visit_text):
                self.assertIn("source: Clinic note; date: 2026-01-10; evidence: M1", text)
                self.assertIn("source: Home note; date: 2026-01-11; evidence: M5", text)
                self.assertIn("Unconfirmed hypothesis: Migraine", text)
                self.assertIn("Can we clarify whether this unconfirmed item is clinically relevant", text)
                self.assertNotIn("You should", text)
                self.assertNotIn("stop taking", text)
                self.assertNotIn("start taking", text)

    def _run(self, *args: str) -> subprocess.CompletedProcess[str]:
        completed = subprocess.run(
            [sys.executable, "-m", "health", *args],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        return completed

    def _count(self, vault_path: Path, table: str) -> int:
        with closing(sqlite3.connect(vault_path / "health.sqlite")) as connection:
            return connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


if __name__ == "__main__":
    unittest.main()
