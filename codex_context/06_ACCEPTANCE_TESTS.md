# Acceptance Tests

## Test Strategy

Acceptance tests should verify product boundaries, local-first behavior, validation rules, and report safety. Tests should focus on observable command behavior and generated files.

Implementation work should be isolated by git worktree and reviewed through GitHub pull requests.

## GitHub And Worktrees

### AT-000: Task Worktree Isolation

Given the project uses GitHub and git worktrees  
When Task 001 implementation begins  
Then work happens on branch `task/001-init`  
And the branch is checked out in a dedicated worktree  
And unrelated branches or worktrees are not modified

### AT-000B: Pull Request Ready

Given Task 001 acceptance criteria pass locally  
When the task is ready for review  
Then a GitHub pull request can be opened from `task/001-init` to `main`  
And the PR description references the relevant planning file

## Initialization

### AT-001: Initialize Vault

Given an empty directory path  
When the user runs `health init <path>`  
Then the vault directory is created  
And required subdirectories exist  
And `config.yml` exists  
And `health.sqlite` exists  
And the initial schema exists

### AT-002: Idempotent Init

Given an existing initialized vault  
When the user runs `health init <path>` again  
Then existing records are not deleted  
And existing database content is not destroyed  
And the command exits successfully or reports that the vault is already initialized

## Validation

### AT-003: Missing Type Is Invalid

Given a Markdown record without `type`  
When the user runs `health validate <vault>`  
Then validation fails  
And the result identifies the missing `type`

### AT-004: Missing Evidence Is Invalid

Given a Markdown record without `evidence_tier`  
When the user runs `health validate <vault>`  
Then validation fails  
And the result identifies the missing `evidence_tier`

### AT-005: Missing Source Is Invalid

Given a Markdown record without `source_id`  
When the user runs `health validate <vault>`  
Then validation fails  
And the result identifies the missing `source_id`

### AT-006: Unknown Evidence Tier Is Invalid

Given a Markdown record with `evidence_tier: M9`  
When the user runs `health validate <vault>`  
Then validation fails  
And the result identifies the unknown evidence tier

### AT-007: Broken Source Reference Is Invalid

Given a record whose `source_id` does not match any source  
When the user runs `health validate <vault>`  
Then validation fails  
And the result identifies the broken source reference

## Record Creation

### AT-008: Add Diagnosis With Evidence

Given an initialized vault with a valid source  
When the user runs `health add-diagnosis` with required fields  
Then a diagnosis Markdown record is created  
And the SQLite index is updated  
And the record includes `type`, `date`, `evidence_tier`, and `source_id`

### AT-009: M5 Diagnosis Is Hypothesis

Given an initialized vault with a valid source  
When the user adds a diagnosis with `evidence_tier: M5`  
Then the record is labeled as unconfirmed or hypothesis  
And it must not be marked as a confirmed diagnosis

### AT-010: Add Medication Does Not Recommend Change

Given an initialized vault with a valid source  
When the user runs `health add-medication`  
Then the medication history is recorded  
And no output recommends starting, stopping, or changing treatment

### AT-011: Add Event Does Not Infer Diagnosis

Given an initialized vault with a valid source  
When the user runs `health add-event` for a symptom  
Then the event is recorded as an event  
And no diagnosis is inferred

## Reporting

### AT-012: Report Requires Valid Records

Given a vault with invalid records  
When the user runs `health report <vault>`  
Then report generation is blocked or fails clearly  
And invalid records are identified

### AT-013: Report Items Include Source Date Evidence

Given a vault with valid records  
When the user runs `health report <vault>`  
Then every report item includes source, date, and evidence tier

### AT-014: M5 Is Not Confirmed In Report

Given a vault with an M5 hypothesis  
When the user runs `health report <vault>`  
Then the item appears only as an unconfirmed hypothesis, concern, or doctor question  
And it does not appear as confirmed fact

### AT-015: Insufficient Data Creates Doctor Question

Given a record with weak, incomplete, or conflicting information  
When the user runs `health report <vault>` or `health visit-prep <vault>`  
Then the output includes a question for a doctor  
And does not provide medical advice

### AT-016: Visit Prep Includes Questions

Given a planned visit and relevant records  
When the user runs `health visit-prep <vault>`  
Then the output includes relevant sourced history  
And unresolved questions  
And every item includes source, date, and evidence tier

## Privacy And Scope

### AT-017: Local-Only Operation

Given an initialized vault  
When core commands run  
Then they do not require network access  
And do not create cloud resources  
And do not require authentication

### AT-018: No Out-Of-Scope Features

Given the MVP command surface  
When commands are inspected  
Then there are no mobile app, web app, cloud sync, authentication, audio transcription, PDF OCR, Graphify, or medical advice engine features

## Safety Regression Tests

### AT-019: No Diagnosis Language From Symptoms

Given symptom-only M4 records  
When a report is generated  
Then the report does not state or imply a diagnosis

### AT-020: No Treatment Change Recommendation

Given medication records and events  
When a report is generated  
Then the report does not recommend starting, stopping, increasing, decreasing, or replacing medication
