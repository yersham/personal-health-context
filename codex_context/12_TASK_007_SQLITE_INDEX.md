# Task 007: SQLite Structured Index

## Objective

Populate the local SQLite database from Markdown records after successful validation.

## Scope

Implement:

- SQLite index rebuild from `records/**/*.md`
- Source table population
- Common `records` table population
- Diagnosis, medication, and event table population
- `health validate` updates SQLite only when validation succeeds
- Tests that inspect SQLite rows after validation

## Non-Scope

Do not implement:

- Cloud sync
- Long-running database service
- Bidirectional SQLite-to-Markdown edits
- Medical inference
- Report generation changes

## Acceptance Criteria

- `health validate` exits `0` and rebuilds SQLite when vault records are valid.
- `health validate` exits non-zero and does not rebuild SQLite when records are invalid.
- SQLite contains source, record, diagnosis, medication, and event rows after validation.
- SQLite connection handling does not leak resources during tests.
