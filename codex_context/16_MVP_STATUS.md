# MVP Status

## Status

The local-first Personal Health Context MVP is implemented as a command-line application.

The MVP remains a personal medical memory. It is not an AI doctor, diagnosis engine, treatment recommendation system, or emergency tool.

## Implemented Commands

- `health init`
- `health validate`
- `health add-source`
- `health add-diagnosis`
- `health add-medication`
- `health add-event`
- `health visit-prep`
- `health report`

## Implemented Architecture

- Markdown health vault with YAML frontmatter
- SQLite database initialized with structured tables
- SQLite index rebuild from Markdown records after successful `health validate`
- Evidence tiers M1-M5
- Validation before doctor-facing outputs
- Local-only operation with no network dependency

## Implemented Guardrails

- Record commands reject unknown evidence tiers.
- Record commands reject invalid dates.
- Non-source records require a source.
- Non-source records reject missing source references before writing files.
- `health validate` blocks invalid records.
- `health visit-prep` and `health report` block invalid vaults.
- M5 diagnosis records are labeled as unconfirmed hypotheses.
- Reports generate doctor questions for M5 items.
- Medication records are presented as history only.
- Reports do not recommend diagnosis or treatment changes.

## Evidence Tiers

- `M1`: Confirmed by doctor or clinic with document
- `M2`: Official medical document or lab
- `M3`: Doctor message or informal recommendation
- `M4`: Home measurement or self-observation
- `M5`: Patient or AI hypothesis

## Test Coverage

The test suite includes:

- Vault initialization
- Validation failures
- Record creation commands
- Source reference guarding
- SQLite indexing
- Visit preparation reports
- Health reports
- Full end-to-end CLI acceptance flow

Current command:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
```

## Still Out Of Scope

- Mobile app
- Web app
- Cloud sync
- Authentication
- Audio transcription
- PDF OCR
- Graphify integration
- Medical advice engine
- AI diagnosis
- Treatment recommendation

## Recommended Next Step

Connect the local repository to GitHub, push `main`, and start using pull requests for future tasks.
