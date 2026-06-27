from __future__ import annotations

from pathlib import Path
import subprocess
import sys
import tempfile
import textwrap
import unittest

from health.validation import validate_vault
from health.vault import init_vault


class ValidationTests(unittest.TestCase):
    def test_empty_initialized_vault_is_valid(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            vault_path = Path(temporary_directory) / "health-vault"
            init_vault(vault_path)

            result = validate_vault(vault_path)

            self.assertTrue(result.is_valid)
            self.assertEqual(result.record_count, 0)

    def test_valid_source_and_event_are_valid(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            vault_path = Path(temporary_directory) / "health-vault"
            init_vault(vault_path)
            _write_record(
                vault_path / "records" / "sources" / "home-note-2026-01-10.md",
                {
                    "id": "home-note-2026-01-10",
                    "type": "source",
                    "title": "Home note",
                    "date": "2026-01-10",
                    "evidence_tier": "M4",
                },
            )
            _write_record(
                vault_path / "records" / "events" / "event-2026-01-10.md",
                {
                    "id": "event-2026-01-10",
                    "type": "event",
                    "title": "Chest discomfort after exercise",
                    "date": "2026-01-10",
                    "evidence_tier": "M4",
                    "source_id": "home-note-2026-01-10",
                },
            )

            result = validate_vault(vault_path)

            self.assertTrue(result.is_valid, result.issues)

    def test_missing_type_is_invalid(self) -> None:
        result = self._validate_single_event({"date": "2026-01-10", "evidence_tier": "M4", "source_id": "source-1"})

        self.assert_issue(result, "missing required field: type")

    def test_missing_id_is_invalid(self) -> None:
        result = self._validate_single_event(
            {"type": "event", "title": "Event 1", "date": "2026-01-10", "evidence_tier": "M4"},
            include_defaults=False,
        )

        self.assert_issue(result, "missing required field: id")

    def test_missing_title_is_invalid(self) -> None:
        result = self._validate_single_event(
            {
                "id": "event-1",
                "type": "event",
                "date": "2026-01-10",
                "evidence_tier": "M4",
                "source_id": "source-1",
            },
            include_defaults=False,
        )

        self.assert_issue(result, "missing required field: title")

    def test_missing_evidence_is_invalid(self) -> None:
        result = self._validate_single_event({"type": "event", "date": "2026-01-10", "source_id": "source-1"})

        self.assert_issue(result, "missing required field: evidence_tier")

    def test_missing_source_id_is_invalid_for_non_source_record(self) -> None:
        result = self._validate_single_event({"type": "event", "evidence_tier": "M4"})

        self.assert_issue(result, "missing required field: source_id")

    def test_unknown_evidence_tier_is_invalid(self) -> None:
        result = self._validate_single_event(
            {"type": "event", "evidence_tier": "M9", "source_id": "source-1"}
        )

        self.assert_issue(result, "unknown evidence_tier: M9")

    def test_broken_source_reference_is_invalid(self) -> None:
        result = self._validate_single_event(
            {"type": "event", "date": "2026-01-10", "evidence_tier": "M4", "source_id": "missing-source"}
        )

        self.assert_issue(result, "source_id does not resolve: missing-source")

    def test_missing_date_is_invalid(self) -> None:
        result = self._validate_single_event(
            {"type": "event", "evidence_tier": "M4", "source_id": "source-1"}
        )

        self.assert_issue(result, "missing required field: date")

    def test_cli_returns_nonzero_for_invalid_vault(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            vault_path = Path(temporary_directory) / "health-vault"
            init_vault(vault_path)
            _write_record(vault_path / "records" / "events" / "bad.md", {"type": "event"})

            completed = subprocess.run(
                [sys.executable, "-m", "health", "validate", str(vault_path)],
                check=False,
                capture_output=True,
                text=True,
            )

            self.assertEqual(completed.returncode, 1)
            self.assertIn("Health vault invalid", completed.stdout)

    def _validate_single_event(self, fields: dict[str, str], include_defaults: bool = True):
        with tempfile.TemporaryDirectory() as temporary_directory:
            vault_path = Path(temporary_directory) / "health-vault"
            init_vault(vault_path)
            if include_defaults:
                fields.setdefault("id", "event-1")
                fields.setdefault("title", "Event 1")
            _write_record(vault_path / "records" / "events" / "event-1.md", fields)
            return validate_vault(vault_path)

    def assert_issue(self, result, expected_message: str) -> None:
        messages = [issue.message for issue in result.issues]
        self.assertIn(expected_message, messages)


def _write_record(path: Path, fields: dict[str, str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    frontmatter = "\n".join(f"{key}: {value}" for key, value in fields.items())
    path.write_text(
        textwrap.dedent(
            f"""\
            ---
            {frontmatter}
            ---

            Test record.
            """
        ),
        encoding="utf-8",
    )


if __name__ == "__main__":
    unittest.main()
