# Task 004: Source Creation Command

## Objective

Add a public command for creating source records so users can create valid evidence-backed health records without internal helpers.

## Scope

Implement:

- `health add-source`
- Required source fields:
  - `--id`
  - `--title`
  - `--kind`
  - `--date`
  - `--evidence`
- Optional source fields:
  - `--issuer`
  - `--location`
  - `--file-ref`
  - `--notes`
- Tests for source creation and a full valid flow.

## Non-Scope

Do not implement:

- PDF OCR
- File ingestion
- Cloud sync
- Medical inference
- Report generation

## Acceptance Criteria

- `health add-source` creates a Markdown source record.
- Source records pass `health validate`.
- A source created by CLI can be referenced by `add-event`.
- The full flow `init -> add-source -> add-event -> validate` succeeds.
- No medical advice or diagnosis logic is introduced.
