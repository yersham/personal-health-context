from __future__ import annotations

from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import unittest

from health.schema import EXPECTED_TABLES
from health.vault import VAULT_DIRECTORIES, init_vault


class InitVaultTests(unittest.TestCase):
    def test_init_creates_vault_structure_and_database_schema(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            vault_path = Path(temporary_directory) / "health-vault"

            result = init_vault(vault_path)

            self.assertFalse(result.already_initialized)
            self.assertTrue((vault_path / "config.yml").is_file())
            self.assertTrue((vault_path / "health.sqlite").is_file())
            for directory in VAULT_DIRECTORIES:
                self.assertTrue((vault_path / directory).is_dir(), directory)

            with closing(sqlite3.connect(vault_path / "health.sqlite")) as connection:
                rows = connection.execute(
                    "SELECT name FROM sqlite_master WHERE type = 'table'"
                ).fetchall()

            table_names = {row[0] for row in rows}
            self.assertTrue(EXPECTED_TABLES.issubset(table_names))

    def test_init_is_idempotent_and_preserves_existing_files(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            vault_path = Path(temporary_directory) / "health-vault"
            init_vault(vault_path)
            marker_path = vault_path / "records" / "events" / "marker.md"
            marker_path.write_text("existing record\n", encoding="utf-8")

            result = init_vault(vault_path)

            self.assertTrue(result.already_initialized)
            self.assertEqual(marker_path.read_text(encoding="utf-8"), "existing record\n")


if __name__ == "__main__":
    unittest.main()
