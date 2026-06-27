# Personal Health Context

Local-first personal health context MVP.

This project is a personal medical memory, not an AI doctor, diagnosis engine, treatment recommendation system, or emergency tool.

## Current Scope

Current MVP scope implements:

- `health init <vault_path>`
- `health validate <vault_path>`
- `health add-diagnosis <vault_path>`
- `health add-medication <vault_path>`
- `health add-event <vault_path>`
- Local vault directory creation
- `config.yml`
- `health.sqlite`
- Initial SQLite schema
- Validation smoke tests

## Run Locally

```bash
PYTHONPATH=src python -m health init ./health-vault
PYTHONPATH=src python -m health validate ./health-vault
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
