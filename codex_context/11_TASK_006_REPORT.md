# Task 006: General Health Report

## Objective

Implement `health report` for generating a source-backed doctor-facing health summary.

## Scope

Implement:

- `health report <vault_path>`
- Validation before report generation
- Default output path `reports/health-report.md`
- Optional `--output`
- Optional `--from` and `--to` date filters
- Source, date, and evidence tier on every report item
- M5 items labeled as unconfirmed
- Doctor questions for M5 items

## Non-Scope

Do not implement:

- Medical advice
- Diagnosis generation
- Treatment recommendations
- PDF export
- AI summarization
- Cloud sync

## Acceptance Criteria

- `health report` fails when validation fails.
- `health report` writes a Markdown report for a valid vault.
- Every report item includes source, date, and evidence tier.
- Date filters include only records in range.
- M5 records are labeled as unconfirmed and create doctor questions.
- Medication records are summarized as history only.
- The output does not recommend diagnosis or treatment changes.
