from __future__ import annotations

from contextlib import closing
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

from health.records import add_diagnosis, add_event, add_medication, create_source_record
from health.vault import init_vault


class SQLiteIndexTests(unittest.TestCase):
    def test_validate_rebuilds_sqlite_index_for_valid_vault(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            vault_path = Path(temporary_directory) / "health-vault"
            self._build_context(vault_path)

            completed = subprocess.run(
                [sys.executable, "-m", "health", "validate", str(vault_path)],
                check=False,
                capture_output=True,
                text=True,
            )

            self.assertEqual(completed.returncode, 0, completed.stdout)
            self.assertIn("SQLite index updated", completed.stdout)
            self.assertEqual(self._count(vault_path, "sources"), 1)
            self.assertEqual(self._count(vault_path, "records"), 3)
            self.assertEqual(self._count(vault_path, "diagnoses"), 1)
            self.assertEqual(self._count(vault_path, "medications"), 1)
            self.assertEqual(self._count(vault_path, "events"), 1)

    def test_validate_does_not_rebuild_sqlite_index_for_invalid_vault(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            vault_path = Path(temporary_directory) / "health-vault"
            init_vault(vault_path)
            bad_record = vault_path / "records" / "events" / "bad.md"
            bad_record.write_text("---\ntype: event\n---\n", encoding="utf-8")

            completed = subprocess.run(
                [sys.executable, "-m", "health", "validate", str(vault_path)],
                check=False,
                capture_output=True,
                text=True,
            )

            self.assertEqual(completed.returncode, 1)
            self.assertNotIn("SQLite index updated", completed.stdout)
            self.assertEqual(self._count(vault_path, "records"), 0)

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
        add_diagnosis(
            vault_path,
            condition="Hypertension",
            status="active",
            date="2026-01-10",
            evidence_tier="M1",
            source_id="clinic-note-2026-01-10",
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
            date="2026-01-10",
            evidence_tier="M4",
            source_id="clinic-note-2026-01-10",
        )

    def _count(self, vault_path: Path, table: str) -> int:
        with closing(sqlite3.connect(vault_path / "health.sqlite")) as connection:
            return connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


if __name__ == "__main__":
    unittest.main()
