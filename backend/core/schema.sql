-- CORE local notebook store. SQLite 3.38+; applied once by the local service.
PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS station_state (
    station_id TEXT PRIMARY KEY,
    observed_at TEXT NOT NULL,
    state_json TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS local_sessions (
    session_id TEXT PRIMARY KEY,
    station_id TEXT NOT NULL,
    user_ref TEXT NOT NULL,
    state TEXT NOT NULL CHECK (state IN ('reserved','item_present','evaluating','accepted','rejected','awaiting_removal','collecting','confirmed','complete','fault','cancelled')),
    authorization_ref TEXT NOT NULL,
    policy_version TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE UNIQUE INDEX IF NOT EXISTS one_active_local_session_per_station
    ON local_sessions(station_id)
    WHERE state IN ('reserved','item_present','evaluating','accepted','rejected','awaiting_removal','collecting','fault');

CREATE TABLE IF NOT EXISTS evaluations (
    evaluation_id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL REFERENCES local_sessions(session_id),
    model_version TEXT,
    model_status TEXT NOT NULL CHECK (model_status IN ('available','unknown','unavailable','error')),
    material TEXT,
    confidence REAL CHECK (confidence IS NULL OR (confidence >= 0 AND confidence <= 1)),
    decision TEXT NOT NULL CHECK (decision IN ('accept','reject','review','pending')),
    result_json TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS physical_events (
    event_id TEXT PRIMARY KEY,
    station_id TEXT NOT NULL,
    session_id TEXT NOT NULL REFERENCES local_sessions(session_id),
    event_type TEXT NOT NULL,
    sequence INTEGER,
    occurred_at TEXT NOT NULL,
    recorded_at TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    sync_state TEXT NOT NULL DEFAULT 'queued' CHECK (sync_state IN ('queued','sent','acknowledged','conflict')),
    UNIQUE (station_id, sequence)
);
CREATE INDEX IF NOT EXISTS local_events_sync_queue ON physical_events(sync_state, recorded_at);

CREATE TABLE IF NOT EXISTS image_references (
    image_id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL REFERENCES local_sessions(session_id),
    object_path TEXT NOT NULL,
    consent_record_ref TEXT,
    retention_until TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS device_messages (
    message_id TEXT PRIMARY KEY,
    station_id TEXT NOT NULL,
    source TEXT NOT NULL CHECK (source IN ('esp32','camera_app','platform')),
    received_at TEXT NOT NULL,
    payload_json TEXT NOT NULL
);
