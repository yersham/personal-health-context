from __future__ import annotations

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from health.records import add_diagnosis, add_event, add_medication, create_source_record
from health.reporting import ReportValidationError, generate_visit_prep
from health.vault import init_vault


class VisitPrepTests(unittest.TestCase):
    def test_visit_prep_writes_source_backed_report(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            vault_path = Path(temporary_directory) / "health-vault"
            self._build_valid_context(vault_path)

            result = generate_visit_prep(vault_path)

            self.assertTrue(result.path.is_file())
            text = result.path.read_text(encoding="utf-8")
            self.assertIn("# Visit Preparation", text)
            self.assertIn("source: Clinic note; date: 2026-01-10; evidence: M1", text)
            self.assertIn("source: Home note; date: 2026-01-11; evidence: M5", text)
            self.assertIn("Unconfirmed hypothesis: Migraine", text)
            self.assertIn("Questions For Doctor", text)
            self.assertIn("Can we clarify whether this unconfirmed item is clinically relevant: Migraine?", text)
            self.assertNotIn("You should", text)
            self.assertNotIn("stop taking", text)

    def test_visit_prep_blocks_invalid_vault(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            vault_path = Path(temporary_directory) / "health-vault"
            init_vault(vault_path)
            bad_record = vault_path / "records" / "events" / "bad.md"
            bad_record.write_text("---\ntype: event\n---\n", encoding="utf-8")

            with self.assertRaises(ReportValidationError):
                generate_visit_prep(vault_path)

            self.assertFalse((vault_path / "reports" / "visit-prep.md").exists())

    def test_cli_visit_prep_generates_report(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            vault_path = Path(temporary_directory) / "health-vault"
            self._build_valid_context(vault_path)

            completed = subprocess.run(
                [sys.executable, "-m", "health", "visit-prep", str(vault_path)],
                check=False,
                capture_output=True,
                text=True,
            )

            self.assertEqual(completed.returncode, 0, completed.stdout)
            self.assertIn("Generated visit preparation report", completed.stdout)
            self.assertTrue((vault_path / "reports" / "visit-prep.md").is_file())

    def test_cli_visit_prep_returns_nonzero_when_invalid(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            vault_path = Path(temporary_directory) / "health-vault"
            init_vault(vault_path)
            bad_record = vault_path / "records" / "events" / "bad.md"
            bad_record.write_text("---\ntype: event\n---\n", encoding="utf-8")

            completed = subprocess.run(
                [sys.executable, "-m", "health", "visit-prep", str(vault_path)],
                check=False,
                capture_output=True,
                text=True,
            )

            self.assertEqual(completed.returncode, 1)
            self.assertIn("Visit prep blocked", completed.stdout)

    def _build_valid_context(self, vault_path: Path) -> None:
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
