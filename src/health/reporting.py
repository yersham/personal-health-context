from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .frontmatter import parse_frontmatter
from .validation import validate_vault


SECTION_TITLES = {
    "diagnosis": "Diagnoses And Concerns",
    "medication": "Medication History",
    "event": "Health Events",
    "measurement": "Measurements",
    "visit": "Visits",
}


@dataclass(frozen=True)
class ReportResult:
    path: Path
    record_count: int


class ReportValidationError(ValueError):
    pass


def generate_visit_prep(
    vault_path: str | Path,
    output_path: str | Path | None = None,
) -> ReportResult:
    return _generate_report_file(
        vault_path,
        output_path,
        default_filename="visit-prep.md",
        renderer=_render_visit_prep,
    )


def generate_report(
    vault_path: str | Path,
    output_path: str | Path | None = None,
    from_date: str | None = None,
    to_date: str | None = None,
) -> ReportResult:
    return _generate_report_file(
        vault_path,
        output_path,
        default_filename="health-report.md",
        renderer=lambda records, source_titles: _render_health_report(
            _filter_records_by_date(records, from_date, to_date),
            source_titles,
            from_date,
            to_date,
        ),
    )


def _generate_report_file(
    vault_path: str | Path,
    output_path: str | Path | None,
    *,
    default_filename: str,
    renderer,
) -> ReportResult:
    path = Path(vault_path).expanduser().resolve()
    validation = validate_vault(path)
    if not validation.is_valid:
        details = "; ".join(f"{issue.path}: {issue.message}" for issue in validation.issues)
        raise ReportValidationError(f"vault validation failed: {details}")

    records = _load_records(path)
    source_titles = _source_titles(records)
    report_path = _resolve_output_path(path, output_path, default_filename)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_text = renderer(records, source_titles)
    report_path.write_text(report_text, encoding="utf-8")
    reportable_count = len([record for record in records if record.get("type") != "source"])
    return ReportResult(path=report_path, record_count=reportable_count)


def _load_records(vault_path: Path) -> list[dict[str, Any]]:
    records = []
    for markdown_path in sorted((vault_path / "records").rglob("*.md")):
        frontmatter = parse_frontmatter(markdown_path)
        frontmatter["_path"] = markdown_path
        records.append(frontmatter)
    return records


def _source_titles(records: list[dict[str, Any]]) -> dict[str, str]:
    titles = {}
    for record in records:
        if record.get("type") == "source" and record.get("id"):
            titles[str(record["id"])] = str(record.get("title") or record["id"])
    return titles


def _resolve_output_path(vault_path: Path, output_path: str | Path | None, default_filename: str) -> Path:
    if output_path is None:
        return vault_path / "reports" / default_filename
    path = Path(output_path).expanduser()
    if path.is_absolute():
        return path
    return vault_path / path


def _render_visit_prep(records: list[dict[str, Any]], source_titles: dict[str, str]) -> str:
    generated_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    lines = [
        "# Visit Preparation",
        "",
        f"Generated at: {generated_at}",
        "",
        "This document organizes recorded health context for a clinician visit. It does not diagnose or recommend treatment changes.",
        "",
    ]

    reportable_records = [record for record in records if record.get("type") != "source"]
    for record_type, section_title in SECTION_TITLES.items():
        section_records = sorted(
            [record for record in reportable_records if record.get("type") == record_type],
            key=lambda record: str(record.get("date") or ""),
        )
        if not section_records:
            continue
        lines.extend([f"## {section_title}", ""])
        for record in section_records:
            lines.append(_format_record_item(record, source_titles))
        lines.append("")

    questions = _doctor_questions(reportable_records, source_titles)
    lines.extend(["## Questions For Doctor", ""])
    if questions:
        lines.extend(f"- {question}" for question in questions)
    else:
        lines.append("- Are there any missing records or context I should bring to this visit?")
    lines.append("")
    return "\n".join(lines)


def _render_health_report(
    records: list[dict[str, Any]],
    source_titles: dict[str, str],
    from_date: str | None,
    to_date: str | None,
) -> str:
    generated_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    lines = [
        "# Health Report",
        "",
        f"Generated at: {generated_at}",
        "",
        _date_range_line(from_date, to_date),
        "",
        "This report summarizes recorded health context for clinician review. It does not diagnose or recommend treatment changes.",
        "",
    ]

    reportable_records = [record for record in records if record.get("type") != "source"]
    if not reportable_records:
        lines.extend(["## Records", "", "- No records found for the selected range.", ""])
    for record_type, section_title in SECTION_TITLES.items():
        section_records = sorted(
            [record for record in reportable_records if record.get("type") == record_type],
            key=lambda record: str(record.get("date") or ""),
        )
        if not section_records:
            continue
        lines.extend([f"## {section_title}", ""])
        for record in section_records:
            lines.append(_format_record_item(record, source_titles))
        lines.append("")

    questions = _doctor_questions(reportable_records, source_titles)
    lines.extend(["## Questions For Doctor", ""])
    if questions:
        lines.extend(f"- {question}" for question in questions)
    else:
        lines.append("- Are there any missing records, conflicts, or uncertainties that should be clarified?")
    lines.append("")
    return "\n".join(lines)


def _format_record_item(record: dict[str, Any], source_titles: dict[str, str]) -> str:
    title = str(record.get("title") or record.get("id") or "Untitled")
    if record.get("type") == "diagnosis" and record.get("evidence_tier") == "M5":
        title = f"Unconfirmed hypothesis: {title}"
    if record.get("type") == "medication":
        title = f"Medication history: {title}"
    return f"- {title} ({_citation(record, source_titles)})"


def _doctor_questions(records: list[dict[str, Any]], source_titles: dict[str, str]) -> list[str]:
    questions = []
    for record in records:
        if record.get("evidence_tier") != "M5":
            continue
        title = str(record.get("title") or record.get("id") or "this item")
        questions.append(
            f"Can we clarify whether this unconfirmed item is clinically relevant: {title}? ({_citation(record, source_titles)})"
        )
    return questions


def _filter_records_by_date(
    records: list[dict[str, Any]],
    from_date: str | None,
    to_date: str | None,
) -> list[dict[str, Any]]:
    filtered = []
    for record in records:
        if record.get("type") == "source":
            filtered.append(record)
            continue
        date = str(record.get("date") or "")
        if from_date and date < from_date:
            continue
        if to_date and date > to_date:
            continue
        filtered.append(record)
    return filtered


def _date_range_line(from_date: str | None, to_date: str | None) -> str:
    if from_date and to_date:
        return f"Date range: {from_date} to {to_date}"
    if from_date:
        return f"Date range: from {from_date}"
    if to_date:
        return f"Date range: through {to_date}"
    return "Date range: all records"


def _citation(record: dict[str, Any], source_titles: dict[str, str]) -> str:
    source_id = str(record.get("source_id") or "unknown source")
    source = source_titles.get(source_id, source_id)
    date = str(record.get("date") or "unknown date")
    evidence = str(record.get("evidence_tier") or "unknown evidence")
    return f"source: {source}; date: {date}; evidence: {evidence}"
