from __future__ import annotations

from contextlib import closing
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
import sqlite3

from .schema import SCHEMA_SQL


VAULT_DIRECTORIES = (
    "records/diagnoses",
    "records/medications",
    "records/events",
    "records/visits",
    "records/measurements",
    "records/sources",
    "reports",
)


@dataclass(frozen=True)
class InitResult:
    vault_path: Path
    already_initialized: bool


def init_vault(vault_path: str | Path) -> InitResult:
    path = Path(vault_path).expanduser().resolve()
    already_initialized = (path / "config.yml").exists() and (path / "health.sqlite").exists()

    path.mkdir(parents=True, exist_ok=True)
    for directory in VAULT_DIRECTORIES:
        (path / directory).mkdir(parents=True, exist_ok=True)

    _write_config_if_missing(path)
    _initialize_database(path / "health.sqlite")

    return InitResult(vault_path=path, already_initialized=already_initialized)


def _write_config_if_missing(vault_path: Path) -> None:
    config_path = vault_path / "config.yml"
    if config_path.exists():
        return

    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    config_path.write_text(
        "\n".join(
            [
                "name: Personal Health Context Vault",
                "version: 1",
                "storage:",
                "  markdown_records: records",
                "  sqlite_database: health.sqlite",
                "evidence_tiers:",
                "  M1: confirmed by doctor/clinic with document",
                "  M2: official medical document/lab",
                "  M3: doctor message or informal recommendation",
                "  M4: home measurement/self-observation",
                "  M5: patient or AI hypothesis",
                "guardrails:",
                "  diagnose: false",
                "  treatment_recommendations: false",
                "  require_source_date_evidence_in_reports: true",
                f"created_at: {now}",
                "",
            ]
        ),
        encoding="utf-8",
    )


def _initialize_database(database_path: Path) -> None:
    with closing(sqlite3.connect(database_path)) as connection:
        connection.executescript(SCHEMA_SQL)
        connection.execute(
            "INSERT OR IGNORE INTO schema_migrations(version, applied_at) VALUES (?, ?)",
            (1, datetime.now(timezone.utc).replace(microsecond=0).isoformat()),
        )
        connection.commit()
