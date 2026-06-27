# Personal Health Context

Local-first personal health context MVP.

This project is a personal medical memory, not an AI doctor, diagnosis engine, treatment recommendation system, or emergency tool.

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
- Initial SQLite schema
- Validation smoke tests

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
