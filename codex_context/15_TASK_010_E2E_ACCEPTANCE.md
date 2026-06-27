# Task 010: End-To-End MVP Acceptance

## Objective

Add an end-to-end acceptance test for the MVP command flow.

## Scope

Implement:

- CLI-only test flow:
  - `health init`
  - `health add-source`
  - `health add-diagnosis`
  - `health add-medication`
  - `health add-event`
  - `health validate`
  - `health visit-prep`
  - `health report`
- Assertions for generated Markdown records
- Assertions for generated reports
- Assertions for SQLite index rows
- README example flow update

## Acceptance Criteria

- Full CLI flow exits successfully.
- `health validate` updates SQLite.
- Visit prep and health report files are created.
- Report items include source, date, and evidence tier.
- M5 appears as unconfirmed and creates a doctor question.
- Outputs do not include diagnosis or treatment recommendation language.
