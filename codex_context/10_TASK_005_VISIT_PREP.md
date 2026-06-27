# Task 005: Visit Preparation Report

## Objective

Implement `health visit-prep` as the first doctor-facing output command.

## Scope

Implement:

- `health visit-prep <vault_path>`
- Validation before report generation
- Markdown report output
- Default output path `reports/visit-prep.md`
- Optional `--output`
- Grouped record sections
- Source, date, and evidence tier on every report item
- Doctor questions for M5 hypotheses

## Non-Scope

Do not implement:

- Medical diagnosis
- Treatment recommendations
- Full report command
- PDF export
- AI summarization
- Cloud sync

## Acceptance Criteria

- `health visit-prep` fails when vault validation fails.
- `health visit-prep` writes a Markdown report for a valid vault.
- Every report item includes source, date, and evidence tier.
- M5 records are labeled as unconfirmed and create doctor questions.
- Medication records are summarized as history only.
- The output does not recommend diagnosis or treatment changes.
