from __future__ import annotations

from contextlib import closing
from pathlib import Path
import sqlite3
from typing import Any

from .frontmatter import parse_frontmatter
from .schema import SCHEMA_SQL


def rebuild_sqlite_index(vault_path: str | Path) -> None:
    path = Path(vault_path).expanduser().resolve()
    records = _load_records(path)
    database_path = path / "health.sqlite"

    with closing(sqlite3.connect(database_path)) as connection:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(SCHEMA_SQL)
        _clear_index_tables(connection)
        _insert_sources(connection, records)
        _insert_records(connection, path, records)
        connection.commit()


def _load_records(vault_path: Path) -> list[tuple[Path, dict[str, Any]]]:
    loaded = []
    for markdown_path in sorted((vault_path / "records").rglob("*.md")):
        loaded.append((markdown_path, parse_frontmatter(markdown_path)))
    return loaded


def _clear_index_tables(connection: sqlite3.Connection) -> None:
    for table in (
        "doctor_questions",
        "measurements",
        "visits",
        "events",
        "medications",
        "diagnoses",
        "records",
        "sources",
    ):
        connection.execute(f"DELETE FROM {table}")


def _insert_sources(
    connection: sqlite3.Connection,
    records: list[tuple[Path, dict[str, Any]]],
) -> None:
    for _markdown_path, record in records:
        if record.get("type") != "source":
            continue
        connection.execute(
            """
            INSERT INTO sources(
              id, title, source_kind, date, issuer, location, file_ref,
              evidence_tier, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                _value(record, "id"),
                _value(record, "title"),
                _value(record, "source_kind", "other"),
                _value(record, "date"),
                record.get("issuer"),
                record.get("location"),
                record.get("file_ref"),
                _value(record, "evidence_tier"),
                _value(record, "created_at"),
                _value(record, "updated_at"),
            ),
        )


def _insert_records(
    connection: sqlite3.Connection,
    vault_path: Path,
    records: list[tuple[Path, dict[str, Any]]],
) -> None:
    for markdown_path, record in records:
        record_type = record.get("type")
        if record_type == "source":
            continue
        record_id = _value(record, "id")
        connection.execute(
            """
            INSERT INTO records(
              id, type, title, date, evidence_tier, source_id,
              markdown_path, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                record_id,
                _value(record, "type"),
                _value(record, "title"),
                _value(record, "date"),
                _value(record, "evidence_tier"),
                _value(record, "source_id"),
                str(markdown_path.relative_to(vault_path)),
                _value(record, "created_at"),
                _value(record, "updated_at"),
            ),
        )
        _insert_subtype(connection, record_id, record)


def _insert_subtype(connection: sqlite3.Connection, record_id: str, record: dict[str, Any]) -> None:
    record_type = record.get("type")
    if record_type == "diagnosis":
        connection.execute(
            """
            INSERT INTO diagnoses(record_id, condition_name, status, diagnosed_by)
            VALUES (?, ?, ?, ?)
            """,
            (
                record_id,
                _value(record, "condition_name", _value(record, "title")),
                _value(record, "status", "unknown"),
                record.get("diagnosed_by"),
            ),
        )
    elif record_type == "medication":
        connection.execute(
            """
            INSERT INTO medications(
              record_id, medication_name, dose, route, frequency,
              start_date, end_date, status, prescriber
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                record_id,
                _value(record, "medication_name", _value(record, "title")),
                record.get("dose"),
                record.get("route"),
                record.get("frequency"),
                _value(record, "start_date", _value(record, "date")),
                record.get("end_date"),
                _value(record, "status", "unknown"),
                record.get("prescriber"),
            ),
        )
    elif record_type == "event":
        connection.execute(
            """
            INSERT INTO events(record_id, event_kind, end_date, severity, body_system)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                record_id,
                _value(record, "event_kind", "other"),
                record.get("end_date"),
                record.get("severity"),
                record.get("body_system"),
            ),
        )


def _value(record: dict[str, Any], key: str, default: str = "") -> str:
    value = record.get(key)
    if value is None:
        return default
    return str(value)
