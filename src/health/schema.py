SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS sources(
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
);

CREATE TABLE IF NOT EXISTS records(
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
);

CREATE TABLE IF NOT EXISTS diagnoses(
  record_id TEXT PRIMARY KEY,
  condition_name TEXT NOT NULL,
  status TEXT NOT NULL,
  diagnosed_by TEXT,
  FOREIGN KEY(record_id) REFERENCES records(id)
);

CREATE TABLE IF NOT EXISTS medications(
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
);

CREATE TABLE IF NOT EXISTS events(
  record_id TEXT PRIMARY KEY,
  event_kind TEXT NOT NULL,
  end_date TEXT,
  severity TEXT,
  body_system TEXT,
  FOREIGN KEY(record_id) REFERENCES records(id)
);

CREATE TABLE IF NOT EXISTS visits(
  record_id TEXT PRIMARY KEY,
  clinician TEXT,
  clinic TEXT,
  visit_reason TEXT,
  status TEXT NOT NULL,
  FOREIGN KEY(record_id) REFERENCES records(id)
);

CREATE TABLE IF NOT EXISTS measurements(
  record_id TEXT PRIMARY KEY,
  measurement_kind TEXT NOT NULL,
  value TEXT NOT NULL,
  unit TEXT,
  context TEXT,
  FOREIGN KEY(record_id) REFERENCES records(id)
);

CREATE TABLE IF NOT EXISTS doctor_questions(
  id TEXT PRIMARY KEY,
  related_record_id TEXT,
  question TEXT NOT NULL,
  reason TEXT NOT NULL,
  created_at TEXT NOT NULL,
  FOREIGN KEY(related_record_id) REFERENCES records(id)
);

CREATE TABLE IF NOT EXISTS schema_migrations(
  version INTEGER PRIMARY KEY,
  applied_at TEXT NOT NULL
);
"""

EXPECTED_TABLES = {
    "doctor_questions",
    "diagnoses",
    "events",
    "measurements",
    "medications",
    "records",
    "schema_migrations",
    "sources",
    "visits",
}
