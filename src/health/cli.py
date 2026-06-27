from __future__ import annotations

import argparse

from .index import rebuild_sqlite_index
from .reporting import ReportValidationError, generate_report, generate_visit_prep
from .records import RecordInputError, add_diagnosis, add_event, add_medication, create_source_record
from .validation import validate_vault
from .vault import init_vault


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="health",
        description="Local-first personal health context CLI.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_parser = subparsers.add_parser("init", help="Initialize a local health vault.")
    init_parser.add_argument("vault_path", help="Path to the health vault directory.")
    init_parser.set_defaults(handler=handle_init)

    validate_parser = subparsers.add_parser("validate", help="Validate a local health vault.")
    validate_parser.add_argument("vault_path", help="Path to the health vault directory.")
    validate_parser.set_defaults(handler=handle_validate)

    source_parser = subparsers.add_parser("add-source", help="Add a source record.")
    source_parser.add_argument("vault_path", help="Path to the health vault directory.")
    source_parser.add_argument("--id", required=True, dest="source_id", help="Stable source id.")
    source_parser.add_argument("--title", required=True, help="Source title.")
    source_parser.add_argument("--kind", required=True, dest="source_kind", help="Source kind.")
    source_parser.add_argument("--date", required=True, help="Source date, YYYY-MM-DD.")
    source_parser.add_argument("--evidence", required=True, dest="evidence_tier", help="Evidence tier M1-M5.")
    source_parser.add_argument("--issuer", help="Issuer as recorded.")
    source_parser.add_argument("--location", help="Location as recorded.")
    source_parser.add_argument("--file-ref", help="Local file reference.")
    source_parser.add_argument("--notes", help="Optional notes.")
    source_parser.set_defaults(handler=handle_add_source)

    diagnosis_parser = subparsers.add_parser("add-diagnosis", help="Add a diagnosis record.")
    diagnosis_parser.add_argument("vault_path", help="Path to the health vault directory.")
    diagnosis_parser.add_argument("--condition", required=True, help="Condition name.")
    diagnosis_parser.add_argument("--status", required=True, help="Diagnosis status.")
    diagnosis_parser.add_argument("--date", required=True, help="Record date, YYYY-MM-DD.")
    diagnosis_parser.add_argument("--evidence", required=True, dest="evidence_tier", help="Evidence tier M1-M5.")
    diagnosis_parser.add_argument("--source", required=True, dest="source_id", help="Source record id.")
    diagnosis_parser.add_argument("--diagnosed-by", help="Clinician or clinic that recorded the diagnosis.")
    diagnosis_parser.add_argument("--notes", help="Optional notes.")
    diagnosis_parser.set_defaults(handler=handle_add_diagnosis)

    medication_parser = subparsers.add_parser("add-medication", help="Add a medication record.")
    medication_parser.add_argument("vault_path", help="Path to the health vault directory.")
    medication_parser.add_argument("--name", required=True, help="Medication name.")
    medication_parser.add_argument("--status", required=True, help="Medication status.")
    medication_parser.add_argument("--start-date", required=True, help="Start date, YYYY-MM-DD.")
    medication_parser.add_argument("--evidence", required=True, dest="evidence_tier", help="Evidence tier M1-M5.")
    medication_parser.add_argument("--source", required=True, dest="source_id", help="Source record id.")
    medication_parser.add_argument("--dose", help="Dose as recorded.")
    medication_parser.add_argument("--route", help="Route as recorded.")
    medication_parser.add_argument("--frequency", help="Frequency as recorded.")
    medication_parser.add_argument("--end-date", help="End date, YYYY-MM-DD.")
    medication_parser.add_argument("--prescriber", help="Prescriber as recorded.")
    medication_parser.add_argument("--notes", help="Optional notes.")
    medication_parser.set_defaults(handler=handle_add_medication)

    event_parser = subparsers.add_parser("add-event", help="Add a health event record.")
    event_parser.add_argument("vault_path", help="Path to the health vault directory.")
    event_parser.add_argument("--title", required=True, help="Event title.")
    event_parser.add_argument("--kind", required=True, dest="event_kind", help="Event kind.")
    event_parser.add_argument("--date", required=True, help="Record date, YYYY-MM-DD.")
    event_parser.add_argument("--evidence", required=True, dest="evidence_tier", help="Evidence tier M1-M5.")
    event_parser.add_argument("--source", required=True, dest="source_id", help="Source record id.")
    event_parser.add_argument("--severity", help="Severity as recorded.")
    event_parser.add_argument("--body-system", help="Body system as recorded.")
    event_parser.add_argument("--end-date", help="End date, YYYY-MM-DD.")
    event_parser.add_argument("--notes", help="Optional notes.")
    event_parser.set_defaults(handler=handle_add_event)

    visit_prep_parser = subparsers.add_parser("visit-prep", help="Generate a doctor visit preparation report.")
    visit_prep_parser.add_argument("vault_path", help="Path to the health vault directory.")
    visit_prep_parser.add_argument("--output", help="Output Markdown path. Relative paths are inside the vault.")
    visit_prep_parser.set_defaults(handler=handle_visit_prep)

    report_parser = subparsers.add_parser("report", help="Generate a doctor-facing health report.")
    report_parser.add_argument("vault_path", help="Path to the health vault directory.")
    report_parser.add_argument("--from", dest="from_date", help="Include records on or after this date, YYYY-MM-DD.")
    report_parser.add_argument("--to", dest="to_date", help="Include records on or before this date, YYYY-MM-DD.")
    report_parser.add_argument("--output", help="Output Markdown path. Relative paths are inside the vault.")
    report_parser.set_defaults(handler=handle_report)

    return parser


def handle_init(args: argparse.Namespace) -> int:
    result = init_vault(args.vault_path)
    status = "already initialized" if result.already_initialized else "initialized"
    print(f"Health vault {status}: {result.vault_path}")
    return 0


def handle_validate(args: argparse.Namespace) -> int:
    result = validate_vault(args.vault_path)
    if result.is_valid:
        rebuild_sqlite_index(result.vault_path)
        print(f"Health vault valid: {result.vault_path} ({result.record_count} records, SQLite index updated)")
        return 0

    print(f"Health vault invalid: {result.vault_path} ({len(result.issues)} issues)")
    for issue in result.issues:
        print(f"- {issue.path}: {issue.message}")
    return 1


def handle_add_source(args: argparse.Namespace) -> int:
    return _handle_record_write(
        "source",
        lambda: create_source_record(
            args.vault_path,
            source_id=args.source_id,
            title=args.title,
            source_kind=args.source_kind,
            date=args.date,
            evidence_tier=args.evidence_tier,
            issuer=args.issuer,
            location=args.location,
            file_ref=args.file_ref,
            notes=args.notes,
        ),
    )


def handle_add_diagnosis(args: argparse.Namespace) -> int:
    return _handle_record_write(
        "diagnosis",
        lambda: add_diagnosis(
            args.vault_path,
            condition=args.condition,
            status=args.status,
            date=args.date,
            evidence_tier=args.evidence_tier,
            source_id=args.source_id,
            diagnosed_by=args.diagnosed_by,
            notes=args.notes,
        ),
        m5_hypothesis=args.evidence_tier == "M5",
    )


def handle_add_medication(args: argparse.Namespace) -> int:
    return _handle_record_write(
        "medication history",
        lambda: add_medication(
            args.vault_path,
            name=args.name,
            status=args.status,
            start_date=args.start_date,
            evidence_tier=args.evidence_tier,
            source_id=args.source_id,
            dose=args.dose,
            route=args.route,
            frequency=args.frequency,
            end_date=args.end_date,
            prescriber=args.prescriber,
            notes=args.notes,
        ),
    )


def handle_add_event(args: argparse.Namespace) -> int:
    return _handle_record_write(
        "event",
        lambda: add_event(
            args.vault_path,
            title=args.title,
            event_kind=args.event_kind,
            date=args.date,
            evidence_tier=args.evidence_tier,
            source_id=args.source_id,
            severity=args.severity,
            body_system=args.body_system,
            end_date=args.end_date,
            notes=args.notes,
        ),
    )


def _handle_record_write(label: str, write_operation, m5_hypothesis: bool = False) -> int:
    try:
        result = write_operation()
    except (FileExistsError, RecordInputError) as error:
        print(f"Could not add {label} record: {error}")
        return 1
    if m5_hypothesis:
        print(f"Added unconfirmed diagnosis hypothesis: {result.path}")
    else:
        print(f"Added {label} record: {result.path}")
    return 0


def handle_visit_prep(args: argparse.Namespace) -> int:
    try:
        result = generate_visit_prep(args.vault_path, args.output)
    except ReportValidationError as error:
        print(f"Visit prep blocked: {error}")
        return 1
    print(f"Generated visit preparation report: {result.path}")
    return 0


def handle_report(args: argparse.Namespace) -> int:
    try:
        result = generate_report(args.vault_path, args.output, args.from_date, args.to_date)
    except ReportValidationError as error:
        print(f"Report blocked: {error}")
        return 1
    print(f"Generated health report: {result.path}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.handler(args)
