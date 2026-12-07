-- CIRVALT MODULE
-- CIRVALT MODULE: CV-PASS-SECTION-15d4eef7-d5bc-4516-8b8a-f6fb1bcee4b6 | Responsabilidade: 0001 platform. Mantenha esta lógica neste módulo e conecte outros domínios por contratos explícitos.
-- ID: CV-P01-PASS-b927676a-55b9-457a-b7a2-e754ded4a2d8
-- DOMAIN: PASS
-- PURPOSE: PASS/modules/platform/migrations/0001_platform.sql
-- CIRVALT ONE platform schema. PostgreSQL 15+.
-- Contains account/ranking data only; station-local events are first persisted by CORE.

CREATE TABLE users (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    login_key_ciphertext bytea NOT NULL,
    login_key_fingerprint bytea NOT NULL UNIQUE,
    password_hash text NOT NULL,
    status text NOT NULL DEFAULT 'active' CHECK (status IN ('active','suspended','deleted')),
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE user_roles (
    user_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    role text NOT NULL CHECK (role IN ('participant','operator','admin','privacy_officer')),
    granted_by uuid REFERENCES users(id),
    granted_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (user_id, role)
);

CREATE TABLE account_sessions (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token_hash bytea NOT NULL UNIQUE,
    csrf_hash bytea NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    expires_at timestamptz NOT NULL,
    revoked_at timestamptz
);
CREATE INDEX account_sessions_active ON account_sessions(user_id, expires_at)
    WHERE revoked_at IS NULL;

CREATE TABLE profiles (
    user_id uuid PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    public_id uuid NOT NULL UNIQUE DEFAULT gen_random_uuid(),
    display_name text NOT NULL,
    avatar_object_key text,
    ranking_opt_in boolean NOT NULL DEFAULT false,
    public_fields jsonb NOT NULL DEFAULT '["display_name","points"]'::jsonb,
    updated_at timestamptz NOT NULL DEFAULT now(),
    CHECK (jsonb_typeof(public_fields) = 'array')
);

CREATE TABLE privacy_records (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    purpose text NOT NULL CHECK (purpose IN ('account','public_ranking','profile_photo','item_image_analysis')),
    notice_version text NOT NULL,
    choice text NOT NULL CHECK (choice IN ('granted','withdrawn','acknowledged')),
    recorded_at timestamptz NOT NULL DEFAULT now(),
    metadata jsonb NOT NULL DEFAULT '{}'::jsonb
);

CREATE TABLE privacy_requests (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    request_type text NOT NULL CHECK (request_type IN ('access','correction','withdrawal','deletion','restriction')),
    status text NOT NULL DEFAULT 'received' CHECK (status IN ('received','in_progress','completed','denied')),
    received_at timestamptz NOT NULL DEFAULT now(),
    completed_at timestamptz,
    resolution_note text
);

CREATE TABLE stations (
    id text PRIMARY KEY,
    display_name text NOT NULL,
    enabled boolean NOT NULL DEFAULT false,
    firmware_version text,
    capabilities jsonb NOT NULL DEFAULT '{}'::jsonb,
    last_seen_at timestamptz
);

CREATE TABLE station_credentials (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    station_id text NOT NULL REFERENCES stations(id) ON DELETE CASCADE,
    secret_hash bytea NOT NULL,
    scopes text[] NOT NULL,
    expires_at timestamptz,
    revoked_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE access_codes (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    station_id text NOT NULL REFERENCES stations(id),
    code_hash bytea NOT NULL,
    expires_at timestamptz NOT NULL,
    consumed_at timestamptz,
    consumed_by uuid REFERENCES users(id),
    created_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (station_id, code_hash)
);
CREATE INDEX access_codes_available ON access_codes(station_id, expires_at) WHERE consumed_at IS NULL;

CREATE TABLE sessions (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    station_id text NOT NULL REFERENCES stations(id),
    user_id uuid NOT NULL REFERENCES users(id),
    access_code_id uuid NOT NULL UNIQUE REFERENCES access_codes(id),
    state text NOT NULL CHECK (state IN ('reserved','item_present','evaluating','accepted','rejected','awaiting_removal','collecting','confirmed','complete','fault','cancelled')),
    started_at timestamptz NOT NULL DEFAULT now(),
    ended_at timestamptz,
    last_transition_at timestamptz NOT NULL DEFAULT now()
);
CREATE UNIQUE INDEX one_live_session_per_station ON sessions(station_id)
    WHERE state IN ('reserved','item_present','evaluating','accepted','rejected','awaiting_removal','collecting','fault');

CREATE TABLE evaluations (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id uuid NOT NULL REFERENCES sessions(id),
    model_version text NOT NULL,
    model_status text NOT NULL CHECK (model_status IN ('available','unknown','unavailable','error')),
    suggested_material text,
    confidence numeric(6,5) CHECK (confidence IS NULL OR (confidence >= 0 AND confidence <= 1)),
    policy_version text,
    decision text NOT NULL CHECK (decision IN ('accept','reject','review','pending')),
    correction text,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE physical_events (
    event_id uuid PRIMARY KEY,
    session_id uuid NOT NULL REFERENCES sessions(id),
    station_id text NOT NULL REFERENCES stations(id),
    event_type text NOT NULL CHECK (event_type IN ('item_detected','item_removed','route_started','route_completed','deposit_confirmed','fault','session_closed')),
    payload jsonb NOT NULL DEFAULT '{}'::jsonb,
    source_sequence bigint,
    occurred_at timestamptz NOT NULL,
    received_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (station_id, source_sequence)
);

CREATE TABLE score_policies (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    version text NOT NULL UNIQUE,
    material_points_per_kg jsonb NOT NULL,
    status text NOT NULL CHECK (status IN ('draft','active','retired')),
    effective_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    approved_by uuid REFERENCES users(id)
);

CREATE TABLE score_ledger (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid NOT NULL REFERENCES users(id),
    event_id uuid NOT NULL UNIQUE REFERENCES physical_events(event_id),
    policy_id uuid NOT NULL REFERENCES score_policies(id),
    material text NOT NULL,
    weight_g integer NOT NULL CHECK (weight_g > 0),
    points bigint NOT NULL CHECK (points >= 0),
    created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX score_ledger_user_time ON score_ledger(user_id, created_at DESC);

CREATE TABLE notifications (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    session_id uuid REFERENCES sessions(id),
    kind text NOT NULL CHECK (kind IN ('item_rejected','item_accepted','cycle_complete','action_required','privacy_update')),
    payload jsonb NOT NULL DEFAULT '{}'::jsonb,
    created_at timestamptz NOT NULL DEFAULT now(),
    read_at timestamptz
);

CREATE TABLE audit_log (
    id bigserial PRIMARY KEY,
    actor_user_id uuid REFERENCES users(id),
    actor_station_id text REFERENCES stations(id),
    action text NOT NULL,
    target_type text NOT NULL,
    target_id text NOT NULL,
    details jsonb NOT NULL DEFAULT '{}'::jsonb,
    created_at timestamptz NOT NULL DEFAULT now()
);

-- Public ranking must query through a restricted view, never SELECT users directly.
CREATE VIEW public_ranking AS
SELECT p.public_id,
       CASE WHEN p.public_fields ? 'display_name' THEN p.display_name ELSE 'Participante' END AS display_name,
       CASE WHEN p.public_fields ? 'avatar' THEN p.avatar_object_key ELSE NULL END AS avatar_object_key,
       COALESCE(sum(l.points), 0)::bigint AS points
FROM profiles p
JOIN users u ON u.id = p.user_id AND u.status = 'active'
LEFT JOIN score_ledger l ON l.user_id = p.user_id
WHERE p.ranking_opt_in = true
GROUP BY p.public_id, p.display_name, p.avatar_object_key, p.public_fields;

REVOKE ALL ON users, privacy_records, privacy_requests, access_codes FROM PUBLIC;
