# Architecture

## Overview

The MVP is a local-first command-line system backed by:

- A Markdown health vault with YAML frontmatter for human-readable source records.
- A SQLite database for structured indexing, validation, and report generation.
- A validation layer that enforces safety and evidence requirements before output.
- Report generators that produce doctor-facing Markdown summaries.

Development should use GitHub as the central repository and git worktrees for isolated task branches.

## Local-First Model

All user data remains on the user's machine. The MVP does not require accounts, cloud storage, remote APIs, telemetry, or synchronization.

## Repository Shape

Planned structure after implementation approval:

```text
health-vault/
  records/
    diagnoses/
    medications/
    events/
    visits/
    measurements/
    sources/
  reports/
  config.yml
  health.sqlite
```

The exact project source layout will be decided during implementation, but the data model should keep the vault portable and readable outside the app.

## GitHub And Worktree Workflow

The implementation should be developed in a GitHub repository with a stable main branch and one worktree per implementation task.

Recommended local layout:

```text
CODEX/
  personal-health-context/              # main checkout
  worktrees/
    task-001-init/
    task-002-validation/
    task-003-record-commands/
```

Recommended branch naming:

```text
main
task/001-init
task/002-validation
task/003-record-commands
task/004-visit-prep
task/005-report
```

Task workflow:

1. Create or update a GitHub issue for the task.
2. Create a branch from `main`.
3. Create a dedicated worktree for that branch.
4. Implement only the task scope in that worktree.
5. Run tests and validation locally.
6. Open a GitHub pull request.
7. Merge only after acceptance criteria pass.

Each worktree should contain exactly one active task branch. Planning documents in `codex_context/` are the source of truth for task boundaries unless superseded by a later approved plan.

## Markdown Vault

Each record is stored as a Markdown file with YAML frontmatter and optional body notes.

Frontmatter must contain:

- `id`
- `type`
- `date`
- `evidence_tier`
- `source_id`
- `title`
- `created_at`
- `updated_at`

Markdown body content may contain user notes, copied excerpts, visit context, or report-ready narrative. The body must not override the structured frontmatter.

## SQLite Database

SQLite stores normalized tables for structured operations:

- Validation queries
- Cross-record relationships
- Report filtering
- Evidence-tier grouping
- Source lookup
- Chronology building

SQLite is treated as an index and structured store. The Markdown vault remains the user-readable canonical record format.

## Evidence Tiers

Evidence tiers classify confidence and source type:

- `M1`: Confirmed by doctor or clinic with document
- `M2`: Official medical document or lab
- `M3`: Doctor message or informal recommendation
- `M4`: Home measurement or self-observation
- `M5`: Patient or AI hypothesis

Reports must visibly show the evidence tier for every item.

## Validation Layer

Validation runs before reports and should also be available as a standalone command.

Invalid records include:

- Missing `type`
- Missing `evidence_tier`
- Missing `source_id`
- Unknown evidence tier
- Missing date for reportable item
- Source reference that does not exist
- M5 item presented as confirmed

Report generation must fail or produce a clearly blocked result when invalid records would appear in the report.

## Command Layer

The MVP command surface:

- `health init`
- `health validate`
- `health add-diagnosis`
- `health add-medication`
- `health add-event`
- `health visit-prep`
- `health report`

Commands should prefer explicit fields over free-form extraction. Any future AI assistance must operate under the same validation and guardrails.

## Reporting Layer

Reports are generated as Markdown files in the vault. Every report item must include:

- Source
- Date
- Evidence tier

Reports should include doctor questions when:

- Evidence is insufficient
- A record is M5
- Required clinical context is missing
- A conflict exists between records

## Privacy And Security

The MVP avoids cloud, accounts, and network-dependent features. Data is stored locally. The initial implementation should avoid logging sensitive health content unless explicitly requested by the user for debugging.

## Deliberately Excluded Architecture

The MVP will not include:

- Mobile application
- Web application
- Cloud synchronization
- Authentication
- Audio transcription
- PDF OCR
- Graphify integration
- Medical advice engine
