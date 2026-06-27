# Commands

## Command Philosophy

Commands should create explicit, structured records. They should avoid hidden medical inference. Any future assistant-like behavior must remain constrained by validation, evidence tiers, and guardrails.

Development commands should be run from the task's dedicated git worktree.

Recommended workflow commands:

```bash
git checkout main
git pull --ff-only
git worktree add ../worktrees/task-001-init -b task/001-init
cd ../worktrees/task-001-init
```

GitHub PR workflow:

```bash
gh issue create --title "Task 001: Initialize MVP project" --body-file codex_context/05_TASK_001_INIT.md
gh pr create --base main --head task/001-init --title "Task 001: Initialize MVP project"
```

Use these commands only after the repository and remote are configured.

## `health init`

Initializes a local health vault.

Expected behavior:

- Create vault directories.
- Create default config.
- Create SQLite database.
- Create required tables.
- Add a local source placeholder only if explicitly requested.

Planned usage:

```bash
health init ./health-vault
```

## `health validate`

Validates Markdown records and SQLite consistency.

Expected behavior:

- Check required frontmatter fields.
- Check evidence tier values.
- Check source references.
- Check reportable dates.
- Check that M5 is not represented as confirmed fact.
- Return machine-readable and human-readable validation results.

Planned usage:

```bash
health validate ./health-vault
```

## `health add-diagnosis`

Adds a diagnosis or diagnosis-like concern.

Required fields:

- Condition name
- Status
- Date
- Evidence tier
- Source

Guardrail behavior:

- M1-M3 may be represented as sourced clinician or document information.
- M5 must be represented as a hypothesis or question, not a confirmed diagnosis.

Planned usage:

```bash
health add-diagnosis ./health-vault \
  --condition "Hypertension" \
  --status active \
  --date 2024-09-03 \
  --evidence M1 \
  --source clinic-note-2024-09-03
```

## `health add-medication`

Adds a medication record.

Required fields:

- Medication name
- Date or start date
- Status
- Evidence tier
- Source

Optional fields:

- Dose
- Route
- Frequency
- End date
- Prescriber

Guardrail behavior:

- The command records medication history only.
- It must not recommend starting, stopping, or changing a medication.

Planned usage:

```bash
health add-medication ./health-vault \
  --name "Example medication" \
  --dose "10 mg" \
  --frequency "once daily" \
  --start-date 2025-02-14 \
  --status active \
  --evidence M2 \
  --source prescription-2025-02-14
```

## `health add-event`

Adds a health event, symptom episode, procedure, hospitalization, or notable context.

Required fields:

- Title
- Event kind
- Date
- Evidence tier
- Source

Guardrail behavior:

- Events describe what was recorded or observed.
- Events must not infer diagnosis or treatment.

Planned usage:

```bash
health add-event ./health-vault \
  --title "Chest discomfort after exercise" \
  --kind symptom \
  --date 2026-01-10 \
  --severity unknown \
  --evidence M4 \
  --source home-note-2026-01-10
```

## `health visit-prep`

Generates a doctor-visit preparation note.

Expected behavior:

- Run validation first.
- Summarize relevant diagnoses, medications, events, and measurements.
- List unresolved questions.
- Highlight M5 as unconfirmed.
- Include source, date, and evidence tier for every item.

Planned usage:

```bash
health visit-prep ./health-vault \
  --visit visit-2026-02-20 \
  --output reports/visit-prep-2026-02-20.md
```

## `health report`

Generates a doctor-facing report.

Expected behavior:

- Run validation first.
- Refuse to include invalid records.
- Group content into clear sections.
- Include source, date, and evidence tier for every item.
- Convert insufficient evidence into doctor questions.
- Never provide diagnosis or treatment recommendations.

Planned usage:

```bash
health report ./health-vault \
  --from 2025-01-01 \
  --to 2026-01-01 \
  --output reports/health-summary-2026-01-01.md
```

## Out Of Scope Commands

The MVP will not include commands for:

- Cloud sync
- User login
- Mobile push
- Audio transcription
- PDF OCR
- Medical diagnosis
- Treatment recommendation
- Graphify export or integration
