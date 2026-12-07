-- CIRVALT MODULE
-- CIRVALT MODULE: CV-CORE-SECTION-b7757fb8-fbc5-447d-842f-99e7f67742cc | Responsabilidade: schema. Mantenha esta lógica neste módulo e conecte outros domínios por contratos explícitos.
-- ID: CV-P01-CORE-604eedfe-914e-4c4c-ae4c-db3c70740a17
-- DOMAIN: CORE
-- PURPOSE: CORE/modules/station/runtime/schema.sql
-- CORE local notebook store. SQLite 3.38+; applied once by the local service.
PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS station_state (
    station_id TEXT PRIMARY KEY,
    observed_at TEXT NOT NULL,
    state_json TEXT NOT NULL
);

-- One station-wide broker profile. It is stored on the notebook so the CORE
-- can reconnect after internet loss or reboot; credentials never leave this DB
-- in status responses.
CREATE TABLE IF NOT EXISTS mqtt_config (
    singleton INTEGER PRIMARY KEY CHECK (singleton = 1),
    host TEXT NOT NULL,
    port INTEGER NOT NULL CHECK (port BETWEEN 1 AND 65535),
    tls INTEGER NOT NULL CHECK (tls IN (0,1)),
    username TEXT NOT NULL DEFAULT '',
    password TEXT NOT NULL DEFAULT '',
    updated_at TEXT NOT NULL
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

-- Random one-use codes can be staged locally before an internet outage.
-- Only the SHA-256 digest is retained; the clear code is shown once.
CREATE TABLE IF NOT EXISTS local_access_codes (
    code_hash TEXT PRIMARY KEY,
    station_id TEXT NOT NULL,
    user_ref TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    claim_request_id TEXT UNIQUE,
    claimed_session_id TEXT REFERENCES local_sessions(session_id),
    claimed_at TEXT,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS local_access_codes_available
    ON local_access_codes(station_id, expires_at)
    WHERE claimed_at IS NULL;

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
