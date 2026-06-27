from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
from typing import Any

from .frontmatter import FrontmatterError, parse_frontmatter


EVIDENCE_TIERS = {"M1", "M2", "M3", "M4", "M5"}
RECORD_TYPES = {
    "diagnosis",
    "event",
    "measurement",
    "medication",
    "source",
    "visit",
}
DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")


@dataclass(frozen=True)
class ValidationIssue:
    path: Path
    message: str


@dataclass(frozen=True)
class ValidationResult:
    vault_path: Path
    record_count: int
    issues: tuple[ValidationIssue, ...]

    @property
    def is_valid(self) -> bool:
        return not self.issues


def validate_vault(vault_path: str | Path) -> ValidationResult:
    path = Path(vault_path).expanduser().resolve()
    records_path = path / "records"
    if not records_path.exists():
        return ValidationResult(
            vault_path=path,
            record_count=0,
            issues=(ValidationIssue(records_path, "records directory does not exist"),),
        )

    records: list[tuple[Path, dict[str, Any]]] = []
    issues: list[ValidationIssue] = []

    for markdown_path in sorted(records_path.rglob("*.md")):
        try:
            frontmatter = parse_frontmatter(markdown_path)
        except FrontmatterError as error:
            issues.append(ValidationIssue(markdown_path, str(error)))
            continue
        records.append((markdown_path, frontmatter))
        issues.extend(_validate_required_fields(markdown_path, frontmatter))

    source_ids = _collect_source_ids(records)
    for markdown_path, frontmatter in records:
        record_type = frontmatter.get("type")
        source_id = frontmatter.get("source_id")
        if record_type != "source" and source_id and source_id not in source_ids:
            issues.append(
                ValidationIssue(markdown_path, f"source_id does not resolve: {source_id}")
            )

    return ValidationResult(
        vault_path=path,
        record_count=len(records),
        issues=tuple(issues),
    )


def _validate_required_fields(path: Path, frontmatter: dict[str, Any]) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    record_type = frontmatter.get("type")
    evidence_tier = frontmatter.get("evidence_tier")
    date = frontmatter.get("date")

    if not frontmatter.get("id"):
        issues.append(ValidationIssue(path, "missing required field: id"))

    if not record_type:
        issues.append(ValidationIssue(path, "missing required field: type"))
    elif record_type not in RECORD_TYPES:
        issues.append(ValidationIssue(path, f"unknown record type: {record_type}"))

    if not frontmatter.get("title"):
        issues.append(ValidationIssue(path, "missing required field: title"))

    if not evidence_tier:
        issues.append(ValidationIssue(path, "missing required field: evidence_tier"))
    elif evidence_tier not in EVIDENCE_TIERS:
        issues.append(ValidationIssue(path, f"unknown evidence_tier: {evidence_tier}"))

    if not date:
        issues.append(ValidationIssue(path, "missing required field: date"))
    elif not isinstance(date, str) or not DATE_PATTERN.match(date):
        issues.append(ValidationIssue(path, f"invalid date, expected YYYY-MM-DD: {date}"))

    if record_type != "source" and not frontmatter.get("source_id"):
        issues.append(ValidationIssue(path, "missing required field: source_id"))

    return issues


def _collect_source_ids(records: list[tuple[Path, dict[str, Any]]]) -> set[str]:
    source_ids: set[str] = set()
    for _path, frontmatter in records:
        if frontmatter.get("type") != "source":
            continue
        source_id = frontmatter.get("id")
        if isinstance(source_id, str) and source_id:
            source_ids.add(source_id)
    return source_ids
