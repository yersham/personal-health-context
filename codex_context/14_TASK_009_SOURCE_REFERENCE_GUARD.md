# Task 009: Source Reference Guard

## Objective

Prevent non-source record commands from writing records that reference missing sources.

## Scope

Implement:

- Source existence check before writing diagnosis records
- Source existence check before writing medication records
- Source existence check before writing event records
- CLI-friendly error output
- Tests that broken `source_id` inputs do not create files

## Non-Scope

Do not implement:

- Interactive source creation prompts
- Fuzzy source matching
- SQLite-dependent source checks
- Medical inference

## Acceptance Criteria

- `add-diagnosis` rejects missing `source_id` references.
- `add-medication` rejects missing `source_id` references.
- `add-event` rejects missing `source_id` references.
- Rejected commands exit non-zero.
- Rejected commands do not create Markdown files.
- Existing valid source references still work before `health validate` is run.
