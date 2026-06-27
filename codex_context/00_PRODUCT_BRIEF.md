# Product Brief

## Working Name

Personal Health Context

## Purpose

Personal Health Context is a local-first personal medical memory for adults. It helps a person organize their health history into structured, source-backed records that can be validated and turned into doctor-facing summaries.

The system is not an AI doctor, diagnosis engine, treatment recommender, or emergency tool.

## Core Problem

Adults often have health information scattered across clinic documents, lab results, discharge notes, prescriptions, doctor messages, home measurements, and personal notes. Before a medical visit, it is hard to recall dates, medication history, prior diagnoses, unresolved questions, and the evidence behind each claim.

The MVP provides a private, local place to capture that context and generate careful reports that distinguish confirmed facts from observations or hypotheses.

## Target User

Adults who want to keep a structured personal health history for themselves and prepare clearer conversations with clinicians.

## MVP Value Proposition

- Store health records locally in a readable Markdown vault.
- Maintain structured SQLite indexes for validation and reporting.
- Track source, date, type, and evidence tier for every record.
- Generate doctor-facing visit preparation notes and reports.
- Convert insufficient or uncertain data into questions for a doctor instead of advice.

## Non-Goals

The MVP will not include:

- Mobile app
- Web app
- Cloud sync
- Authentication
- Audio transcription
- PDF OCR
- Graphify integration
- Medical advice engine
- Diagnosis automation
- Treatment recommendations

## Safety Positioning

The product must always preserve the user's agency and the clinician's role. It may organize, validate, summarize, and ask clarifying questions. It must not diagnose, recommend medication changes, or present weak evidence as confirmed fact.

## Primary MVP Workflows

1. Initialize a local health vault.
2. Add diagnoses, medications, health events, visits, measurements, and sources.
3. Validate records before report generation.
4. Prepare for an upcoming doctor visit.
5. Generate a source-backed report.

## Success Criteria

- A user can initialize a vault and add structured health records from the command line.
- Invalid records are detected before reports are generated.
- Every report item includes source, date, and evidence tier.
- M5 hypotheses are clearly labeled as unconfirmed.
- Insufficient information becomes a doctor question, not a medical recommendation.
