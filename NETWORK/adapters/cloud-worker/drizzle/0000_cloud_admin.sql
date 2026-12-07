-- CIRVALT MODULE
-- CIRVALT MODULE: CV-NETWORK-SECTION-4d0aff5f-8d1e-4449-9a21-2915849f70a6 | Responsabilidade: 0000 cloud admin. Mantenha esta lógica neste módulo e conecte outros domínios por contratos explícitos.
-- ID: CV-P01-NETWORK-20c32359-c55f-45d8-8106-749cddfe53d5
-- DOMAIN: NETWORK
-- PURPOSE: NETWORK/adapters/cloud-worker/drizzle/0000_cloud_admin.sql
CREATE TABLE admin_users (
  id TEXT PRIMARY KEY,
  email_fingerprint TEXT NOT NULL UNIQUE,
  display_name TEXT NOT NULL,
  password_salt TEXT NOT NULL,
  password_hash TEXT NOT NULL,
  created_at INTEGER NOT NULL
);
--> statement-breakpoint
CREATE TABLE admin_sessions (
  token_hash TEXT PRIMARY KEY,
  admin_id TEXT NOT NULL REFERENCES admin_users(id) ON DELETE CASCADE,
  expires_at INTEGER NOT NULL,
  created_at INTEGER NOT NULL
);
--> statement-breakpoint
CREATE INDEX admin_sessions_expiry ON admin_sessions(expires_at);
--> statement-breakpoint
CREATE TABLE mqtt_config (
  id INTEGER PRIMARY KEY CHECK (id = 1),
  host TEXT NOT NULL,
  port INTEGER NOT NULL,
  tls INTEGER NOT NULL DEFAULT 1,
  username TEXT NOT NULL DEFAULT '',
  topic_prefix TEXT NOT NULL DEFAULT 'P01',
  password_ciphertext TEXT,
  updated_at INTEGER NOT NULL
);
--> statement-breakpoint
CREATE TABLE station_state (
  station_id TEXT PRIMARY KEY,
  last_seen_at INTEGER NOT NULL,
  state_json TEXT NOT NULL DEFAULT '{}'
);
--> statement-breakpoint
CREATE TABLE station_commands (
  id TEXT PRIMARY KEY,
  kind TEXT NOT NULL,
  payload_json TEXT NOT NULL,
  status TEXT NOT NULL CHECK (status IN ('queued', 'sent', 'complete', 'failed', 'expired')),
  created_at INTEGER NOT NULL,
  expires_at INTEGER NOT NULL,
  completed_at INTEGER,
  result_json TEXT,
  created_by TEXT REFERENCES admin_users(id)
);
--> statement-breakpoint
CREATE INDEX station_commands_pending ON station_commands(status, expires_at, created_at);
--> statement-breakpoint
CREATE TABLE audit_log (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  actor_admin_id TEXT REFERENCES admin_users(id),
  action TEXT NOT NULL,
  details_json TEXT NOT NULL DEFAULT '{}',
  created_at INTEGER NOT NULL
);
--> statement-breakpoint
CREATE TABLE login_attempts (
  client_hash TEXT PRIMARY KEY,
  window_started_at INTEGER NOT NULL,
  attempts INTEGER NOT NULL DEFAULT 0
);
