# Task 003: Record Creation Commands

## Objective

Implement explicit CLI commands for adding diagnosis, medication, and event records to the Markdown health vault.

## Scope

Implement:

- `health add-diagnosis`
- `health add-medication`
- `health add-event`
- Markdown record writing with YAML frontmatter
- Stable file naming from record id
- Guardrail-safe CLI output
- Tests that records validate after creation

## Non-Scope

Do not implement:

- Report generation
- Visit preparation
- Medical advice
- Diagnosis inference
- Treatment change recommendations
- Interactive prompts
- PDF OCR
- Cloud sync

## Acceptance Criteria

- `health add-diagnosis` creates a diagnosis Markdown record with required fields.
- `health add-medication` creates a medication Markdown record with required fields.
- `health add-event` creates an event Markdown record with required fields.
- M5 diagnosis output labels the record as an unconfirmed hypothesis.
- Medication command output does not recommend starting, stopping, or changing treatment.
- Event command output does not infer diagnosis.
- Created records pass `health validate` when their source exists.
