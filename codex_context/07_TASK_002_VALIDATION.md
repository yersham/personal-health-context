# Task 002: Validation Command

## Objective

Implement the first validation layer for the local-first Personal Health Context MVP.

## Scope

Implement:

- `health validate <vault_path>`
- Markdown frontmatter parsing for `records/**/*.md`
- Required field checks:
  - `id`
  - `type`
  - `title`
  - `evidence_tier`
  - `source_id` for non-source records
  - `date` for reportable records
- Evidence tier validation against M1-M5
- Source reference validation against records with `type: source`
- Human-readable CLI output
- Non-zero exit code when validation fails
- Tests for valid and invalid records

## Non-Scope

Do not implement:

- Report generation
- Visit preparation
- Record add commands
- Medical inference
- Diagnosis logic
- Treatment recommendation logic
- SQLite-to-Markdown reconciliation

## Acceptance Criteria

- `health validate <vault>` succeeds for an initialized vault with no records.
- `health validate <vault>` succeeds for a valid source plus valid event record.
- Missing `type` fails validation.
- Missing `id` fails validation.
- Missing `title` fails validation.
- Missing `evidence_tier` fails validation.
- Missing `source_id` on non-source records fails validation.
- Unknown evidence tier fails validation.
- Broken source reference fails validation.
- Missing `date` on reportable records fails validation.
- CLI exits `0` when valid and non-zero when invalid.
- No diagnosis or treatment recommendation logic is introduced.
