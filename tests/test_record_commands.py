from __future__ import annotations

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from health.frontmatter import parse_frontmatter
from health.records import create_source_record
from health.validation import validate_vault
from health.vault import init_vault


class RecordCommandTests(unittest.TestCase):
    def test_add_source_creates_valid_source_record(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            vault_path = Path(temporary_directory) / "health-vault"
            init_vault(vault_path)

            completed = self._run_cli(
                "add-source",
                str(vault_path),
                "--id",
                "home-note-2026-01-10",
                "--title",
                "Home note",
                "--kind",
                "home_note",
                "--date",
                "2026-01-10",
                "--evidence",
                "M4",
            )

            self.assertEqual(completed.returncode, 0, completed.stderr)
            self.assertIn("Added source record", completed.stdout)
            record_path = vault_path / "records" / "sources" / "home-note-2026-01-10.md"
            self.assertTrue(record_path.is_file())
            fields = parse_frontmatter(record_path)
            self.assertEqual(fields["type"], "source")
            self.assertEqual(fields["source_kind"], "home_note")
            self.assertTrue(validate_vault(vault_path).is_valid)

    def test_cli_flow_add_source_add_event_validate_succeeds(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            vault_path = Path(temporary_directory) / "health-vault"
            init_vault(vault_path)

            source_completed = self._run_cli(
                "add-source",
                str(vault_path),
                "--id",
                "home-note-2026-01-10",
                "--title",
                "Home note",
                "--kind",
                "home_note",
                "--date",
                "2026-01-10",
                "--evidence",
                "M4",
            )
            event_completed = self._run_cli(
                "add-event",
                str(vault_path),
                "--title",
                "Chest discomfort after exercise",
                "--kind",
                "symptom",
                "--date",
                "2026-01-10",
                "--evidence",
                "M4",
                "--source",
                "home-note-2026-01-10",
            )
            validate_completed = self._run_cli("validate", str(vault_path))

            self.assertEqual(source_completed.returncode, 0, source_completed.stderr)
            self.assertEqual(event_completed.returncode, 0, event_completed.stderr)
            self.assertEqual(validate_completed.returncode, 0, validate_completed.stdout)
            self.assertIn("Health vault valid", validate_completed.stdout)

    def test_add_source_rejects_invalid_evidence_without_writing_file(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            vault_path = Path(temporary_directory) / "health-vault"
            init_vault(vault_path)

            completed = self._run_cli(
                "add-source",
                str(vault_path),
                "--id",
                "bad-source",
                "--title",
                "Bad source",
                "--kind",
                "home_note",
                "--date",
                "2026-01-10",
                "--evidence",
                "M9",
            )

            self.assertEqual(completed.returncode, 1)
            self.assertIn("Could not add source record", completed.stdout)
            self.assertNotIn("Traceback", completed.stderr)
            self.assertFalse((vault_path / "records" / "sources" / "bad-source.md").exists())

    def test_add_event_rejects_invalid_date_without_writing_file(self) -> None:
        with self._vault_with_source() as vault_path:
            completed = self._run_cli(
                "add-event",
                str(vault_path),
                "--title",
                "Bad event",
                "--kind",
                "symptom",
                "--date",
                "2026/01/10",
                "--evidence",
                "M4",
                "--source",
                "clinic-note-2026-01-10",
            )

            self.assertEqual(completed.returncode, 1)
            self.assertIn("date must be YYYY-MM-DD", completed.stdout)
            self.assertNotIn("Traceback", completed.stderr)
            self.assertFalse((vault_path / "records" / "events" / "event-2026/01/10-bad-event.md").exists())

    def test_add_medication_rejects_invalid_end_date_without_writing_file(self) -> None:
        with self._vault_with_source() as vault_path:
            completed = self._run_cli(
                "add-medication",
                str(vault_path),
                "--name",
                "Example med",
                "--status",
                "stopped",
                "--start-date",
                "2026-01-10",
                "--end-date",
                "January 11",
                "--evidence",
                "M2",
                "--source",
                "clinic-note-2026-01-10",
            )

            self.assertEqual(completed.returncode, 1)
            self.assertIn("end_date must be YYYY-MM-DD", completed.stdout)
            self.assertNotIn("Traceback", completed.stderr)
            self.assertFalse((vault_path / "records" / "medications" / "medication-2026-01-10-example-med.md").exists())

    def test_add_diagnosis_rejects_missing_source_without_writing_file(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            vault_path = Path(temporary_directory) / "health-vault"
            init_vault(vault_path)

            completed = self._run_cli(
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
                "missing-source",
            )

            self.assertEqual(completed.returncode, 1)
            self.assertIn("source_id does not resolve: missing-source", completed.stdout)
            self.assertFalse((vault_path / "records" / "diagnoses" / "diagnosis-2026-01-10-hypertension.md").exists())

    def test_add_medication_rejects_missing_source_without_writing_file(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            vault_path = Path(temporary_directory) / "health-vault"
            init_vault(vault_path)

            completed = self._run_cli(
                "add-medication",
                str(vault_path),
                "--name",
                "Example med",
                "--status",
                "active",
                "--start-date",
                "2026-01-10",
                "--evidence",
                "M2",
                "--source",
                "missing-source",
            )

            self.assertEqual(completed.returncode, 1)
            self.assertIn("source_id does not resolve: missing-source", completed.stdout)
            self.assertFalse((vault_path / "records" / "medications" / "medication-2026-01-10-example-med.md").exists())

    def test_add_event_rejects_missing_source_without_writing_file(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            vault_path = Path(temporary_directory) / "health-vault"
            init_vault(vault_path)

            completed = self._run_cli(
                "add-event",
                str(vault_path),
                "--title",
                "Chest discomfort after exercise",
                "--kind",
                "symptom",
                "--date",
                "2026-01-10",
                "--evidence",
                "M4",
                "--source",
                "missing-source",
            )

            self.assertEqual(completed.returncode, 1)
            self.assertIn("source_id does not resolve: missing-source", completed.stdout)
            self.assertFalse(
                (
                    vault_path
                    / "records"
                    / "events"
                    / "event-2026-01-10-chest-discomfort-after-exercise.md"
                ).exists()
            )

    def test_add_diagnosis_creates_valid_record(self) -> None:
        with self._vault_with_source() as vault_path:
            completed = self._run_cli(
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

            self.assertEqual(completed.returncode, 0, completed.stderr)
            self.assertIn("Added diagnosis record", completed.stdout)
            record_path = vault_path / "records" / "diagnoses" / "diagnosis-2026-01-10-hypertension.md"
            self.assertTrue(record_path.is_file())
            fields = parse_frontmatter(record_path)
            self.assertEqual(fields["type"], "diagnosis")
            self.assertEqual(fields["condition_name"], "Hypertension")
            self.assertTrue(validate_vault(vault_path).is_valid)

    def test_add_m5_diagnosis_is_labeled_as_unconfirmed_hypothesis(self) -> None:
        with self._vault_with_source() as vault_path:
            completed = self._run_cli(
                "add-diagnosis",
                str(vault_path),
                "--condition",
                "Migraine",
                "--status",
                "uncertain",
                "--date",
                "2026-01-10",
                "--evidence",
                "M5",
                "--source",
                "clinic-note-2026-01-10",
            )

            self.assertEqual(completed.returncode, 0, completed.stderr)
            self.assertIn("unconfirmed diagnosis hypothesis", completed.stdout)
            self.assertNotIn("added confirmed diagnosis", completed.stdout.lower())

    def test_add_medication_creates_valid_history_record_without_advice(self) -> None:
        with self._vault_with_source() as vault_path:
            completed = self._run_cli(
                "add-medication",
                str(vault_path),
                "--name",
                "Example med",
                "--status",
                "active",
                "--start-date",
                "2026-01-10",
                "--evidence",
                "M2",
                "--source",
                "clinic-note-2026-01-10",
                "--dose",
                "10 mg",
                "--frequency",
                "once daily",
            )

            self.assertEqual(completed.returncode, 0, completed.stderr)
            self.assertIn("Added medication history record", completed.stdout)
            output = completed.stdout.lower()
            self.assertNotIn("should", output)
            self.assertNotIn("stop", output)
            self.assertNotIn("change", output)
            record_path = vault_path / "records" / "medications" / "medication-2026-01-10-example-med.md"
            self.assertTrue(record_path.is_file())
            self.assertTrue(validate_vault(vault_path).is_valid)

    def test_add_event_creates_valid_record_without_diagnosis_inference(self) -> None:
        with self._vault_with_source() as vault_path:
            completed = self._run_cli(
                "add-event",
                str(vault_path),
                "--title",
                "Chest discomfort after exercise",
                "--kind",
                "symptom",
                "--date",
                "2026-01-10",
                "--evidence",
                "M4",
                "--source",
                "clinic-note-2026-01-10",
            )

            self.assertEqual(completed.returncode, 0, completed.stderr)
            self.assertIn("Added event record", completed.stdout)
            self.assertNotIn("diagnos", completed.stdout.lower())
            record_path = (
                vault_path
                / "records"
                / "events"
                / "event-2026-01-10-chest-discomfort-after-exercise.md"
            )
            self.assertTrue(record_path.is_file())
            self.assertTrue(validate_vault(vault_path).is_valid)

    def _run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-m", "health", *args],
            check=False,
            capture_output=True,
            text=True,
        )

    def _vault_with_source(self):
        return VaultWithSource()


class VaultWithSource:
    def __enter__(self) -> Path:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.vault_path = Path(self.temporary_directory.name) / "health-vault"
        init_vault(self.vault_path)
        create_source_record(
            self.vault_path,
            source_id="clinic-note-2026-01-10",
            title="Clinic note",
            source_kind="clinic_document",
            date="2026-01-10",
            evidence_tier="M1",
        )
        return self.vault_path

    def __exit__(self, exc_type, exc_value, traceback) -> None:
        self.temporary_directory.cleanup()


if __name__ == "__main__":
    unittest.main()
