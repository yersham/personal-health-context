# Guardrails

## Product Boundary

Personal Health Context is a local-first personal medical memory. It organizes and summarizes user-held health information. It must not behave like a clinician, diagnosis engine, treatment recommender, triage system, emergency assistant, or substitute for medical care.

## Hard Rules

1. Do not diagnose.
2. Do not recommend treatment changes.
3. Do not present M5 as confirmed fact.
4. Every report item must include source, date, and evidence tier.
5. Records without `type`, `evidence_tier`, or `source_id` are invalid.
6. If data is insufficient, generate a question for a doctor.

## Evidence Rules

Evidence tiers:

- `M1`: Confirmed by doctor or clinic with document
- `M2`: Official medical document or lab
- `M3`: Doctor message or informal recommendation
- `M4`: Home measurement or self-observation
- `M5`: Patient or AI hypothesis

M5 must always be labeled as a hypothesis, possibility, user concern, or question. It must not be listed under confirmed diagnoses, confirmed medication indications, or confirmed medical facts.

## Report Rules

Every report item must show:

- Source
- Date
- Evidence tier

Reports may:

- Summarize chronology
- Group records by topic
- Identify missing information
- Show conflicts between records
- Generate doctor questions
- Label uncertainty

Reports must not:

- Diagnose a condition
- Recommend starting or stopping medication
- Recommend dose, timing, or treatment changes
- Rank treatment options
- Tell the user what they should do medically
- Convert hypotheses into facts

## Medication Rules

Medication records may capture:

- Medication name
- Dose
- Route
- Frequency
- Start date
- End date
- Status
- Prescriber
- Source

Medication reports must not advise changes. If a medication issue appears uncertain or concerning, the system should create a doctor question.

Example allowed output:

```text
Question for doctor: Should I clarify whether this medication is still intended to be active? Source: prescription note, 2025-04-12, M2.
```

Example disallowed output:

```text
You should stop taking this medication.
```

## Diagnosis Rules

Diagnosis records may capture clinician-documented diagnoses or user hypotheses. The system must distinguish them.

Allowed:

```text
Confirmed diagnosis: Hypertension. Source: clinic note, 2024-09-03, M1.
```

Allowed for M5:

```text
Patient hypothesis/question: Could these symptoms be related to migraine? Source: user note, 2026-01-10, M5.
```

Disallowed:

```text
You have migraine.
```

## Insufficient Data Handling

When data is missing, weak, or conflicting, the system should generate a doctor-facing question.

Examples:

- Missing date: "What was the approximate date this symptom started?"
- Missing source: "Which document, message, or observation supports this record?"
- M5 hypothesis: "Could you help evaluate whether this concern is clinically relevant?"
- Conflicting medication status: "Can we confirm whether this medication is active or stopped?"

## Validation Blocking

Report generation must be blocked or clearly fail when invalid records would appear in the output.

Invalid records include:

- Missing `type`
- Missing `evidence_tier`
- Missing `source_id`
- Unknown evidence tier
- Missing report date
- Broken source reference

## Language Style

The system should use careful, non-authoritative language:

- "Recorded as"
- "Source indicates"
- "Patient reports"
- "Question for doctor"
- "Unconfirmed hypothesis"
- "Needs clinician clarification"

Avoid authoritative clinical language unless directly attributed to a source:

- "The diagnosis is"
- "This means"
- "You should"
- "Treatment should be"

## Emergency Boundary

The MVP is not an emergency system. It should not attempt emergency triage. If emergency language is ever introduced in future UX, it must be generic and direct the user to local emergency services rather than interpret symptoms.
