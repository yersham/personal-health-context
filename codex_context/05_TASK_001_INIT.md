# Task 001: Initialize MVP Project

## Objective

Create the first implementation slice for the local-first Personal Health Context MVP after the planning documents are approved.

This task must not begin until the user approves implementation.

## Scope

Implement the minimum foundation needed for:

- A command-line entry point named `health`
- `health init`
- Initial vault directory creation
- SQLite database creation
- Initial schema migration
- Basic configuration file
- A smoke test for initialization

Implementation should happen in a dedicated git worktree on branch `task/001-init`, with GitHub used for issue and pull request tracking.

## Non-Scope

Do not implement:

- Report generation
- Visit preparation
- AI features
- Medical inference
- PDF OCR
- Web app
- Mobile app
- Cloud sync
- Authentication

## Proposed Implementation Steps

1. Ensure the GitHub repository and `main` branch exist.
2. Create or update a GitHub issue for Task 001.
3. Create worktree `../worktrees/task-001-init` from branch `task/001-init`.
4. Choose the project language and CLI framework.
5. Create the project skeleton.
6. Implement `health init <vault_path>`.
7. Create vault directories:
   - `records/diagnoses`
   - `records/medications`
   - `records/events`
   - `records/visits`
   - `records/measurements`
   - `records/sources`
   - `reports`
8. Write `config.yml`.
9. Create `health.sqlite`.
10. Apply initial SQLite schema.
11. Add a smoke test that initializes a temporary vault and checks required files.
12. Document how to run the command and tests.
13. Open a GitHub pull request for `task/001-init`.

## Initial SQLite Scope

Create tables for:

- `sources`
- `records`
- `diagnoses`
- `medications`
- `events`
- `visits`
- `measurements`
- `doctor_questions`

## Acceptance Criteria

- Running `health init ./health-vault` creates the expected directory structure.
- `config.yml` exists and contains project metadata.
- `health.sqlite` exists.
- SQLite schema exists and can be queried.
- Running init twice does not destroy existing data.
- No medical advice, diagnosis, or treatment recommendation logic is introduced.
- Changes are isolated in the `task/001-init` worktree and branch.
- A GitHub pull request can be opened from `task/001-init` to `main`.

## Open Decisions

- Project language and packaging approach.
- CLI framework.
- Markdown frontmatter parser.
- Migration strategy.
- Whether SQLite is generated entirely from Markdown or used as a dual-write structured store during CLI commands.

## Recommended Bias

Use a simple, dependable CLI implementation with a small dependency surface. Favor transparent files, predictable commands, and testable validation behavior over clever automation.
