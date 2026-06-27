from __future__ import annotations

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from health.records import add_diagnosis, add_event, add_medication, create_source_record
from health.reporting import ReportValidationError, generate_report
from health.vault import init_vault


class ReportTests(unittest.TestCase):
    def test_report_writes_source_backed_summary(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            vault_path = Path(temporary_directory) / "health-vault"
            self._build_context(vault_path)

            result = generate_report(vault_path)

            self.assertTrue(result.path.is_file())
            text = result.path.read_text(encoding="utf-8")
            self.assertIn("# Health Report", text)
            self.assertIn("Date range: all records", text)
            self.assertIn("source: Clinic note; date: 2026-01-10; evidence: M1", text)
            self.assertIn("source: Home note; date: 2026-01-11; evidence: M5", text)
            self.assertIn("Unconfirmed hypothesis: Migraine", text)
            self.assertIn("Medication history: Example med", text)
            self.assertIn("Questions For Doctor", text)
            self.assertNotIn("You should", text)
            self.assertNotIn("stop taking", text)

    def test_report_date_filters_records(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            vault_path = Path(temporary_directory) / "health-vault"
            self._build_context(vault_path)

            result = generate_report(vault_path, from_date="2026-01-11", to_date="2026-01-11")

            text = result.path.read_text(encoding="utf-8")
            self.assertIn("Date range: 2026-01-11 to 2026-01-11", text)
            self.assertIn("Migraine", text)
            self.assertIn("Chest discomfort after exercise", text)
            self.assertNotIn("Hypertension", text)
            self.assertNotIn("Example med", text)

    def test_report_blocks_invalid_vault(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            vault_path = Path(temporary_directory) / "health-vault"
            init_vault(vault_path)
            bad_record = vault_path / "records" / "events" / "bad.md"
            bad_record.write_text("---\ntype: event\n---\n", encoding="utf-8")

            with self.assertRaises(ReportValidationError):
                generate_report(vault_path)

            self.assertFalse((vault_path / "reports" / "health-report.md").exists())

    def test_cli_report_generates_report(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            vault_path = Path(temporary_directory) / "health-vault"
            self._build_context(vault_path)

            completed = subprocess.run(
                [sys.executable, "-m", "health", "report", str(vault_path), "--from", "2026-01-10", "--to", "2026-01-11"],
                check=False,
                capture_output=True,
                text=True,
            )

            self.assertEqual(completed.returncode, 0, completed.stdout)
            self.assertIn("Generated health report", completed.stdout)
            self.assertTrue((vault_path / "reports" / "health-report.md").is_file())

    def test_cli_report_returns_nonzero_when_invalid(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            vault_path = Path(temporary_directory) / "health-vault"
            init_vault(vault_path)
            bad_record = vault_path / "records" / "events" / "bad.md"
            bad_record.write_text("---\ntype: event\n---\n", encoding="utf-8")

            completed = subprocess.run(
                [sys.executable, "-m", "health", "report", str(vault_path)],
                check=False,
                capture_output=True,
                text=True,
            )

            self.assertEqual(completed.returncode, 1)
            self.assertIn("Report blocked", completed.stdout)

    def _build_context(self, vault_path: Path) -> None:
        init_vault(vault_path)
        create_source_record(
            vault_path,
            source_id="clinic-note-2026-01-10",
            title="Clinic note",
            source_kind="clinic_document",
            date="2026-01-10",
            evidence_tier="M1",
        )
        create_source_record(
            vault_path,
            source_id="home-note-2026-01-11",
            title="Home note",
            source_kind="home_note",
            date="2026-01-11",
            evidence_tier="M5",
        )
        add_diagnosis(
            vault_path,
            condition="Hypertension",
            status="active",
            date="2026-01-10",
            evidence_tier="M1",
            source_id="clinic-note-2026-01-10",
        )
        add_diagnosis(
            vault_path,
            condition="Migraine",
            status="uncertain",
            date="2026-01-11",
            evidence_tier="M5",
            source_id="home-note-2026-01-11",
        )
        add_medication(
            vault_path,
            name="Example med",
            status="active",
            start_date="2026-01-10",
            evidence_tier="M1",
            source_id="clinic-note-2026-01-10",
        )
        add_event(
            vault_path,
            title="Chest discomfort after exercise",
            event_kind="symptom",
            date="2026-01-11",
            evidence_tier="M5",
            source_id="home-note-2026-01-11",
        )


if __name__ == "__main__":
    unittest.main()
