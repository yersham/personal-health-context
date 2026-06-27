# Task 008: Command Input Validation

## Objective

Prevent record creation commands from writing records that are already known to be invalid.

## Scope

Implement:

- Evidence tier validation before record write
- Date validation before record write
- Required source id validation for non-source records before write
- CLI-friendly error output without traceback
- Tests that invalid commands do not create files

## Non-Scope

Do not implement:

- Source existence checks during write
- Interactive prompts
- Medical inference
- Treatment advice

## Acceptance Criteria

- `add-source` rejects invalid evidence tiers.
- `add-event` rejects invalid dates.
- `add-medication` rejects invalid end dates.
- Invalid commands exit non-zero.
- Invalid commands do not create record files.
- CLI error output is concise and does not include a traceback.
