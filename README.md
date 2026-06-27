# Personal Health Context

Local-first personal health context MVP.

This project is a personal medical memory, not an AI doctor, diagnosis engine, treatment recommendation system, or emergency tool.

## Current Scope

Task 001 implements only:

- `health init <vault_path>`
- Local vault directory creation
- `config.yml`
- `health.sqlite`
- Initial SQLite schema
- Smoke tests

## Run Locally

```bash
PYTHONPATH=src python -m health init ./health-vault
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
