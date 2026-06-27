# Data Schema

## Design Goals

The schema must support readable Markdown records, structured SQLite queries, validation, and doctor-facing reports. Every health claim must be traceable to a source and evidence tier.

## Core Concepts

- `source`: Where a record came from.
- `record`: Common metadata shared by all health records.
- `diagnosis`: A diagnosis or condition label recorded from a source.
- `medication`: A medication, supplement, or prescription history item.
- `event`: A health event, symptom episode, procedure, hospitalization, or notable change.
- `visit`: A medical appointment or planned visit.
- `measurement`: A home or clinical measurement.
- `report`: Generated doctor-facing output.
- `doctor_question`: A question generated because data is missing, weak, uncertain, or conflicting.

## Evidence Tier Enum

```text
M1 = confirmed by doctor/clinic with document
M2 = official medical document/lab
M3 = doctor message or informal recommendation
M4 = home measurement/self-observation
M5 = patient or AI hypothesis
```

## Common Record Fields

All record types require:

```yaml
id: string
type: diagnosis | medication | event | visit | measurement | source | report
title: string
date: YYYY-MM-DD
evidence_tier: M1 | M2 | M3 | M4 | M5
source_id: string
created_at: ISO-8601 datetime
updated_at: ISO-8601 datetime
tags: string[]
```

Records without `type`, `evidence_tier`, or `source_id` are invalid.

## Source Fields

```yaml
id: string
type: source
title: string
source_kind: clinic_document | lab_result | doctor_message | prescription | home_note | user_note | other
date: YYYY-MM-DD
issuer: string
location: string
file_ref: string
evidence_tier: M1 | M2 | M3 | M4 | M5
created_at: ISO-8601 datetime
updated_at: ISO-8601 datetime
```

Sources may refer to external files by local path, but the MVP does not perform PDF OCR.

## Diagnosis Fields

```yaml
id: string
type: diagnosis
title: string
condition_name: string
status: active | resolved | historical | uncertain
date: YYYY-MM-DD
diagnosed_by: string
evidence_tier: M1 | M2 | M3 | M4 | M5
source_id: string
notes: string
created_at: ISO-8601 datetime
updated_at: ISO-8601 datetime
tags: string[]
```

M5 diagnosis records must be labeled as hypotheses and must not appear as confirmed diagnoses.

## Medication Fields

```yaml
id: string
type: medication
title: string
medication_name: string
dose: string
route: string
frequency: string
start_date: YYYY-MM-DD
end_date: YYYY-MM-DD | null
status: active | stopped | paused | unknown
prescriber: string
evidence_tier: M1 | M2 | M3 | M4 | M5
source_id: string
notes: string
created_at: ISO-8601 datetime
updated_at: ISO-8601 datetime
tags: string[]
```

Reports must not recommend starting, stopping, changing dose, or changing frequency.

## Event Fields

```yaml
id: string
type: event
title: string
event_kind: symptom | procedure | hospitalization | injury | lab_context | lifestyle | other
date: YYYY-MM-DD
end_date: YYYY-MM-DD | null
severity: mild | moderate | severe | unknown
body_system: string
evidence_tier: M1 | M2 | M3 | M4 | M5
source_id: string
notes: string
created_at: ISO-8601 datetime
updated_at: ISO-8601 datetime
tags: string[]
```

## Visit Fields

```yaml
id: string
type: visit
title: string
date: YYYY-MM-DD
clinician: string
clinic: string
visit_reason: string
status: planned | completed | cancelled
evidence_tier: M1 | M2 | M3 | M4 | M5
source_id: string
notes: string
created_at: ISO-8601 datetime
updated_at: ISO-8601 datetime
tags: string[]
```

## Measurement Fields

```yaml
id: string
type: measurement
title: string
measurement_kind: blood_pressure | heart_rate | weight | temperature | glucose | lab_value | other
date: YYYY-MM-DD
value: string
unit: string
context: string
evidence_tier: M1 | M2 | M3 | M4 | M5
source_id: string
notes: string
created_at: ISO-8601 datetime
updated_at: ISO-8601 datetime
tags: string[]
```

Home measurements are usually M4 unless backed by a medical document.

## SQLite Tables

Initial tables:

```sql
sources(
  id TEXT PRIMARY KEY,
  title TEXT NOT NULL,
  source_kind TEXT NOT NULL,
  date TEXT NOT NULL,
  issuer TEXT,
  location TEXT,
  file_ref TEXT,
  evidence_tier TEXT NOT NULL,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
)

records(
  id TEXT PRIMARY KEY,
  type TEXT NOT NULL,
  title TEXT NOT NULL,
  date TEXT NOT NULL,
  evidence_tier TEXT NOT NULL,
  source_id TEXT NOT NULL,
  markdown_path TEXT NOT NULL,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  FOREIGN KEY(source_id) REFERENCES sources(id)
)

diagnoses(
  record_id TEXT PRIMARY KEY,
  condition_name TEXT NOT NULL,
  status TEXT NOT NULL,
  diagnosed_by TEXT,
  FOREIGN KEY(record_id) REFERENCES records(id)
)

medications(
  record_id TEXT PRIMARY KEY,
  medication_name TEXT NOT NULL,
  dose TEXT,
  route TEXT,
  frequency TEXT,
  start_date TEXT,
  end_date TEXT,
  status TEXT NOT NULL,
  prescriber TEXT,
  FOREIGN KEY(record_id) REFERENCES records(id)
)

events(
  record_id TEXT PRIMARY KEY,
  event_kind TEXT NOT NULL,
  end_date TEXT,
  severity TEXT,
  body_system TEXT,
  FOREIGN KEY(record_id) REFERENCES records(id)
)

visits(
  record_id TEXT PRIMARY KEY,
  clinician TEXT,
  clinic TEXT,
  visit_reason TEXT,
  status TEXT NOT NULL,
  FOREIGN KEY(record_id) REFERENCES records(id)
)

measurements(
  record_id TEXT PRIMARY KEY,
  measurement_kind TEXT NOT NULL,
  value TEXT NOT NULL,
  unit TEXT,
  context TEXT,
  FOREIGN KEY(record_id) REFERENCES records(id)
)

doctor_questions(
  id TEXT PRIMARY KEY,
  related_record_id TEXT,
  question TEXT NOT NULL,
  reason TEXT NOT NULL,
  created_at TEXT NOT NULL,
  FOREIGN KEY(related_record_id) REFERENCES records(id)
)
```

## Report Item Requirements

Each report item must include:

- Record title
- Date
- Source title or source id
- Evidence tier
- Plain-language summary
- Uncertainty label when evidence is M5 or incomplete

## Invalid Data Rules

A record is invalid when:

- `type` is missing or unknown
- `evidence_tier` is missing or outside M1-M5
- `source_id` is missing
- `source_id` does not resolve
- Reportable item has no date
- M5 item is formatted as confirmed fact
- Medication item implies a treatment change recommendation
