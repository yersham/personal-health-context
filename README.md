# Personal Health Context

Local-first personal health context MVP.

This project is a personal medical memory, not an AI doctor, diagnosis engine, treatment recommendation system, or emergency tool.

## Safety Boundary

Personal Health Context organizes source-backed health records for clinician conversations. It does not diagnose, recommend treatment changes, rank treatments, or present patient or AI hypotheses as confirmed facts.

Every doctor-facing report item includes source, date, and evidence tier. M5 records are labeled as unconfirmed and converted into questions for a doctor.

## Current Scope

Current MVP scope implements:

- `health init <vault_path>`
- `health validate <vault_path>`
- `health add-source <vault_path>`
- `health add-diagnosis <vault_path>`
- `health add-medication <vault_path>`
- `health add-event <vault_path>`
- `health visit-prep <vault_path>`
- `health report <vault_path>`
- Local vault directory creation
- `config.yml`
- `health.sqlite`
- SQLite schema and Markdown-derived index
- Validation and end-to-end acceptance tests

## Data Model

The vault stores human-readable Markdown records under `records/` and a structured SQLite index in `health.sqlite`.

Evidence tiers:

- `M1`: confirmed by doctor/clinic with document
- `M2`: official medical document/lab
- `M3`: doctor message or informal recommendation
- `M4`: home measurement/self-observation
- `M5`: patient or AI hypothesis

## Run Locally

```bash
PYTHONPATH=src python -m health init ./health-vault
PYTHONPATH=src python -m health add-source ./health-vault --id clinic-note-2026-01-10 --title "Clinic note" --kind clinic_document --date 2026-01-10 --evidence M1
PYTHONPATH=src python -m health add-source ./health-vault --id home-note-2026-01-11 --title "Home note" --kind home_note --date 2026-01-11 --evidence M5
PYTHONPATH=src python -m health add-diagnosis ./health-vault --condition "Hypertension" --status active --date 2026-01-10 --evidence M1 --source clinic-note-2026-01-10
PYTHONPATH=src python -m health add-diagnosis ./health-vault --condition "Migraine" --status uncertain --date 2026-01-11 --evidence M5 --source home-note-2026-01-11
PYTHONPATH=src python -m health add-medication ./health-vault --name "Example med" --status active --start-date 2026-01-10 --evidence M1 --source clinic-note-2026-01-10
PYTHONPATH=src python -m health add-event ./health-vault --title "Chest discomfort after exercise" --kind symptom --date 2026-01-11 --evidence M5 --source home-note-2026-01-11
PYTHONPATH=src python -m health validate ./health-vault
PYTHONPATH=src python -m health visit-prep ./health-vault
PYTHONPATH=src python -m health report ./health-vault
```

For editable CLI installation:

```bash
python -m pip install -e .
health init ./health-vault
```

## Test

```bash
PYTHONPATH=src python -m unittest discover -s tests
```

## Not Built

- Mobile app
- Web app
- Cloud sync
- Authentication
- Audio transcription
- PDF OCR
- Graphify integration
- Medical advice engine
