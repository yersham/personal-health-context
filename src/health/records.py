from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
import re
from typing import Any

from .frontmatter import FrontmatterError, parse_frontmatter
from .validation import DATE_PATTERN, EVIDENCE_TIERS


RECORD_DIRECTORIES = {
    "diagnosis": "diagnoses",
    "event": "events",
    "medication": "medications",
    "source": "sources",
}


@dataclass(frozen=True)
class RecordWriteResult:
    record_id: str
    path: Path


class RecordInputError(ValueError):
    pass


def add_diagnosis(
    vault_path: str | Path,
    *,
    condition: str,
    status: str,
    date: str,
    evidence_tier: str,
    source_id: str,
    diagnosed_by: str | None = None,
    notes: str | None = None,
) -> RecordWriteResult:
    _validate_common_inputs("diagnosis", date, evidence_tier, source_id)
    _validate_source_exists(vault_path, source_id)
    title = condition
    record_id = _build_record_id("diagnosis", condition, date)
    fields = _base_fields(record_id, "diagnosis", title, date, evidence_tier, source_id)
    fields.update(
        {
            "condition_name": condition,
            "status": status,
            "diagnosed_by": diagnosed_by,
            "notes": notes,
        }
    )
    return write_record(vault_path, "diagnosis", fields, notes)


def add_medication(
    vault_path: str | Path,
    *,
    name: str,
    status: str,
    start_date: str,
    evidence_tier: str,
    source_id: str,
    dose: str | None = None,
    route: str | None = None,
    frequency: str | None = None,
    end_date: str | None = None,
    prescriber: str | None = None,
    notes: str | None = None,
) -> RecordWriteResult:
    _validate_common_inputs("medication", start_date, evidence_tier, source_id)
    if end_date is not None:
        _validate_date("end_date", end_date)
    _validate_source_exists(vault_path, source_id)
    record_id = _build_record_id("medication", name, start_date)
    fields = _base_fields(record_id, "medication", name, start_date, evidence_tier, source_id)
    fields.update(
        {
            "medication_name": name,
            "dose": dose,
            "route": route,
            "frequency": frequency,
            "start_date": start_date,
            "end_date": end_date,
            "status": status,
            "prescriber": prescriber,
            "notes": notes,
        }
    )
    return write_record(vault_path, "medication", fields, notes)


def add_event(
    vault_path: str | Path,
    *,
    title: str,
    event_kind: str,
    date: str,
    evidence_tier: str,
    source_id: str,
    severity: str | None = None,
    body_system: str | None = None,
    end_date: str | None = None,
    notes: str | None = None,
) -> RecordWriteResult:
    _validate_common_inputs("event", date, evidence_tier, source_id)
    if end_date is not None:
        _validate_date("end_date", end_date)
    _validate_source_exists(vault_path, source_id)
    record_id = _build_record_id("event", title, date)
    fields = _base_fields(record_id, "event", title, date, evidence_tier, source_id)
    fields.update(
        {
            "event_kind": event_kind,
            "end_date": end_date,
            "severity": severity,
            "body_system": body_system,
            "notes": notes,
        }
    )
    return write_record(vault_path, "event", fields, notes)


def create_source_record(
    vault_path: str | Path,
    *,
    source_id: str,
    title: str,
    source_kind: str,
    date: str,
    evidence_tier: str,
    issuer: str | None = None,
    location: str | None = None,
    file_ref: str | None = None,
    notes: str | None = None,
) -> RecordWriteResult:
    _validate_date("date", date)
    _validate_evidence_tier(evidence_tier)
    fields = {
        "id": source_id,
        "type": "source",
        "title": title,
        "source_kind": source_kind,
        "date": date,
        "evidence_tier": evidence_tier,
        "issuer": issuer,
        "location": location,
        "file_ref": file_ref,
        "created_at": _now(),
        "updated_at": _now(),
    }
    return write_record(vault_path, "source", fields, notes)


def write_record(
    vault_path: str | Path,
    record_type: str,
    fields: dict[str, Any],
    body: str | None,
) -> RecordWriteResult:
    path = Path(vault_path).expanduser().resolve()
    directory_name = RECORD_DIRECTORIES[record_type]
    record_id = str(fields["id"])
    record_path = path / "records" / directory_name / f"{record_id}.md"
    record_path.parent.mkdir(parents=True, exist_ok=True)
    if record_path.exists():
        raise FileExistsError(f"record already exists: {record_path}")

    record_path.write_text(_render_markdown(fields, body), encoding="utf-8")
    return RecordWriteResult(record_id=record_id, path=record_path)


def _validate_common_inputs(
    record_type: str,
    date: str,
    evidence_tier: str,
    source_id: str,
) -> None:
    _validate_date("date", date)
    _validate_evidence_tier(evidence_tier)
    if not source_id:
        raise RecordInputError(f"{record_type} records require source_id")


def _validate_date(field_name: str, date: str) -> None:
    if not DATE_PATTERN.match(date):
        raise RecordInputError(f"{field_name} must be YYYY-MM-DD: {date}")


def _validate_evidence_tier(evidence_tier: str) -> None:
    if evidence_tier not in EVIDENCE_TIERS:
        allowed = ", ".join(sorted(EVIDENCE_TIERS))
        raise RecordInputError(f"evidence_tier must be one of {allowed}: {evidence_tier}")


def _validate_source_exists(vault_path: str | Path, source_id: str) -> None:
    source_path = Path(vault_path).expanduser().resolve() / "records" / "sources" / f"{source_id}.md"
    if not source_path.exists():
        raise RecordInputError(f"source_id does not resolve: {source_id}")
    try:
        frontmatter = parse_frontmatter(source_path)
    except FrontmatterError as error:
        raise RecordInputError(f"source record is invalid: {source_id}: {error}") from error
    if frontmatter.get("type") != "source" or frontmatter.get("id") != source_id:
        raise RecordInputError(f"source record does not match source_id: {source_id}")


def _base_fields(
    record_id: str,
    record_type: str,
    title: str,
    date: str,
    evidence_tier: str,
    source_id: str,
) -> dict[str, Any]:
    now = _now()
    return {
        "id": record_id,
        "type": record_type,
        "title": title,
        "date": date,
        "evidence_tier": evidence_tier,
        "source_id": source_id,
        "created_at": now,
        "updated_at": now,
        "tags": [],
    }


def _render_markdown(fields: dict[str, Any], body: str | None) -> str:
    lines = ["---"]
    for key, value in fields.items():
        lines.append(f"{key}: {_format_yaml_value(value)}")
    lines.extend(["---", ""])
    if body:
        lines.extend([body.strip(), ""])
    return "\n".join(lines)


def _format_yaml_value(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, list):
        return "[" + ", ".join(_format_yaml_value(item) for item in value) + "]"
    if isinstance(value, bool):
        return "true" if value else "false"
    text = str(value)
    if not text:
        return '""'
    if re.search(r"[:#\[\]\n]|^\s|\s$", text):
        return '"' + text.replace('"', '\\"') + '"'
    return text


def _build_record_id(record_type: str, title: str, date: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    slug = slug or "record"
    return f"{record_type}-{date}-{slug}"


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()
