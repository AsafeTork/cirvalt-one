// CIRVALT MODULE
// ID: CV-P01-NETWORK-bcbe9d75-c947-4e4b-a575-bee061b2b36b
// DOMAIN: NETWORK
// PURPOSE: NETWORK/adapters/cloud-worker/worker/index.js
// CIRVALT MODULE: CV-NETWORK-SECTION-1e091eb7-2033-4d79-a689-6f07af79a543 | Responsabilidade: NETWORK/adapters/cloud-worker/worker/index.js. Mantenha esta lógica neste módulo e conecte outros domínios por contratos explícitos.
const API_PREFIX = "/v1/";
const SESSION_TTL = 12 * 60 * 60;
const GH_PAGES_ROOT = "https://asafetork.github.io/cirvalt-site";
const encoder = new TextEncoder();

function bytesToB64(bytes) {
  let binary = "";
  for (const byte of bytes) binary += String.fromCharCode(byte);
  return btoa(binary);
}
function b64ToBytes(value) {
  return Uint8Array.from(atob(value), (char) => char.charCodeAt(0));
}
function randomToken(size = 32) {
  const bytes = crypto.getRandomValues(new Uint8Array(size));
  return bytesToB64(bytes).replaceAll("+", "-").replaceAll("/", "_").replaceAll("=", "");
}
async function digest(value) {
  return bytesToB64(new Uint8Array(await crypto.subtle.digest("SHA-256", encoder.encode(value))));
}
async function pbkdf2(password, salt) {
  const key = await crypto.subtle.importKey("raw", encoder.encode(password), "PBKDF2", false, ["deriveBits"]);
  const bits = await crypto.subtle.deriveBits({ name: "PBKDF2", hash: "SHA-256", salt: b64ToBytes(salt), iterations: 100000 }, key, 256);
  return bytesToB64(new Uint8Array(bits));
}
async function hmac(value, secret) {
  const key = await crypto.subtle.importKey("raw", encoder.encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  return bytesToB64(new Uint8Array(await crypto.subtle.sign("HMAC", key, encoder.encode(value))));
}
function same(a, b) {
  if (typeof a !== "string" || typeof b !== "string" || a.length !== b.length) return false;
  let mismatch = 0;
  for (let i = 0; i < a.length; i++) mismatch |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return mismatch === 0;
}
function parseCookies(request) {
  return Object.fromEntries((request.headers.get("cookie") || "").split(";").map((part) => {
    const index = part.indexOf("=");
    return index < 0 ? ["", ""] : [part.slice(0, index).trim(), decodeURIComponent(part.slice(index + 1).trim())];
  }).filter(([name]) => name));
}
function json(data, status = 200, extraHeaders = {}) {
  return new Response(JSON.stringify(data), { status, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store", ...extraHeaders } });
}
function error(code, status = 400) { return json({ detail: code }, status); }
function withCors(response, origin) {
  const headers = new Headers(response.headers);
  headers.set("access-control-allow-origin", origin);
  headers.set("access-control-allow-methods", "GET, POST, PUT, PATCH, DELETE, OPTIONS");
  headers.set("access-control-allow-headers", "content-type, authorization, x-csrf-token, x-request-id, x-core-token");
  headers.set("access-control-max-age", "600");
  headers.append("vary", "Origin");
  return new Response(response.body, { status: response.status, statusText: response.statusText, headers });
}
function allowedOrigin(request, env) {
  const origin = request.headers.get("origin") || "";
  const allowed = (env.P01_ALLOWED_ORIGINS || "https://asafetork.github.io")
    .split(",").map((item) => item.trim()).filter(Boolean);
  return allowed.includes(origin) ? origin : "";
}
async function bodyJson(request, maxBytes = 8192) {
  const raw = await request.text();
  if (raw.length > maxBytes) throw new Error("request_too_large");
  try { return JSON.parse(raw || "{}"); } catch { throw new Error("invalid_json"); }
}
async function requireAdmin(request, env) {
  const match = /^Bearer ([A-Za-z0-9_-]{32,128})$/.exec(request.headers.get("authorization") || "");
  if (!match) return null;
  const tokenHash = await digest(match[1]);
  const row = await env.DB.prepare("SELECT admin_id AS id, expires_at FROM admin_sessions WHERE token_hash = ? AND expires_at > ?")
    .bind(tokenHash, Date.now()).first();
  return row || null;
}
async function requireCore(request, env) {
  const token = request.headers.get("x-core-token") || "";
  return env.P01_CORE_DEVICE_TOKEN && same(token, env.P01_CORE_DEVICE_TOKEN);
}
async function createAdminSession(env, adminId) {
  const raw = randomToken();
  const expires = Date.now() + SESSION_TTL * 1000;
  await env.DB.prepare("INSERT INTO admin_sessions (token_hash, admin_id, expires_at, created_at) VALUES (?, ?, ?, ?)")
    .bind(await digest(raw), adminId, expires, Date.now()).run();
  return { token: raw, expires_at: new Date(expires).toISOString() };
}
async function allowLoginAttempt(request, env) {
  const clientIp = request.headers.get("cf-connecting-ip") || request.headers.get("x-forwarded-for")?.split(",")[0]?.trim() || "unknown";
  const clientHash = await digest(clientIp);
  const now = Date.now();
  const row = await env.DB.prepare("INSERT INTO login_attempts (client_hash, window_started_at, attempts) VALUES (?, ?, 1) ON CONFLICT(client_hash) DO UPDATE SET attempts = CASE WHEN window_started_at < ? THEN 1 ELSE attempts + 1 END, window_started_at = CASE WHEN window_started_at < ? THEN ? ELSE window_started_at END RETURNING attempts")
    .bind(clientHash, now, now - 900000, now - 900000, now).first();
  return (row?.attempts || 0) <= 12;
}
async function writeAudit(env, action, adminId, detail = {}) {
  await env.DB.prepare("INSERT INTO audit_log (actor_admin_id, action, details_json, created_at) VALUES (?, ?, ?, ?)")
    .bind(adminId || null, action, JSON.stringify(detail), Date.now()).run();
}
async function stationStatus(env) {
  const row = await env.DB.prepare("SELECT last_seen_at, state_json FROM station_state WHERE station_id = 'P01' LIMIT 1").first();
  const online = !!row && Date.now() - row.last_seen_at < 30000;
  let state = {};
  try { state = row?.state_json ? JSON.parse(row.state_json) : {}; } catch {}
  const config = await env.DB.prepare("SELECT host, port, tls, username, topic_prefix, password_ciphertext FROM mqtt_config WHERE id = 1").first();
  return {
    available: online,
    observed_at: new Date().toISOString(),
    state: { ...state, availability: { state: online ? "online" : "offline" }, telemetry_received_at: row?.last_seen_at ? new Date(row.last_seen_at).toISOString() : null },
    mqtt: { configured: !!config, connected: online && state.mqtt_connected === true, host: config?.host || null, last_message_at: row?.last_seen_at ? new Date(row.last_seen_at).toISOString() : null },
    process: state.process || { active: false },
  };
}
async function enqueueCommand(env, kind, payload, adminId) {
  const status = await stationStatus(env);
  if (!status.available) throw new Error("station_unavailable");
  if (status.state.process?.active !== false) throw new Error(status.state.process?.active === true ? "station_busy" : "station_state_unknown");
  if (kind !== "mqtt.test" && status.mqtt.connected !== true) throw new Error("mqtt_disconnected");
  if (kind === "mqtt.test" && !status.mqtt.configured) throw new Error("mqtt_not_configured");
  if (kind === "servo") {
    const telemetry = status.state.telemetry || {};
    const limits = telemetry.servo_limits_deg?.[payload.servo];
    if (telemetry.capabilities?.servo_control !== true || telemetry.servo_limits_verified !== true || !Array.isArray(limits) || limits.length !== 2) throw new Error("servo_limits_unverified");
    if (payload.angle_deg < limits[0] || payload.angle_deg > limits[1]) throw new Error("servo_angle_out_of_range");
  }
  const id = crypto.randomUUID();
  await env.DB.prepare("INSERT INTO station_commands (id, kind, payload_json, status, created_at, expires_at, created_by) VALUES (?, ?, ?, 'queued', ?, ?, ?)")
    .bind(id, kind, JSON.stringify(payload), Date.now(), Date.now() + 30000, adminId).run();
  await writeAudit(env, "station.command", adminId, { kind, command_id: id });
  return { accepted: true, command_id: id };
}
async function encryptSecret(value, env) {
  if (!value) return null;
  const keyBytes = b64ToBytes(env.P01_CONFIG_ENCRYPTION_KEY);
  const key = await crypto.subtle.importKey("raw", keyBytes, "AES-GCM", false, ["encrypt"]);
  const iv = crypto.getRandomValues(new Uint8Array(12));
  const cipher = await crypto.subtle.encrypt({ name: "AES-GCM", iv }, key, encoder.encode(value));
  return `${bytesToB64(iv)}.${bytesToB64(new Uint8Array(cipher))}`;
}
async function decryptSecret(value, env) {
  if (!value) return "";
  const [iv, cipher] = value.split(".");
  const key = await crypto.subtle.importKey("raw", b64ToBytes(env.P01_CONFIG_ENCRYPTION_KEY), "AES-GCM", false, ["decrypt"]);
  return new TextDecoder().decode(await crypto.subtle.decrypt({ name: "AES-GCM", iv: b64ToBytes(iv) }, key, b64ToBytes(cipher)));
}

async function route(request, env) {
  const url = new URL(request.url);
  const path = url.pathname;
  const method = request.method;
  if (method === "OPTIONS") return new Response(null, { status: 204 });
  if (path === "/healthz" && method === "GET") {
    try {
      await env.DB.prepare("SELECT 1 AS ok").first();
      return json({ status: "ok", database: "connected", service: "CIRVALT ONE P01" });
    } catch { return error("database_unavailable", 503); }
  }
  if (path === "/v1/csrf" && method === "GET") return json({ csrf_token: randomToken(24) });
  if (path === "/v1/ranking" && method === "GET") return json({ available: true, count: 0, entries: [] });
  if (path === "/v1/admin/bootstrap-status" && method === "GET") return json({ available: false });
  if (path === "/v1/admin/bootstrap" && method === "POST") return error("admin_setup_closed", 410);

  if (path === "/v1/admin/login" && method === "POST") {
    if (!await allowLoginAttempt(request, env)) return error("try_later", 429);
    const body = await bodyJson(request);
    const email = String(body.email || "").trim().toLowerCase();
    const password = String(body.password || "");
    if (!email || password.length < 1 || password.length > 128) return error("admin_credentials_invalid", 401);
    const emailFingerprint = await hmac(email, env.P01_ADMIN_EMAIL_KEY || "");
    let account = await env.DB.prepare("SELECT id, display_name, password_salt, password_hash FROM admin_users WHERE email_fingerprint = ?").bind(emailFingerprint).first();
    if (!account) {
      const hasAdmin = await env.DB.prepare("SELECT id FROM admin_users LIMIT 1").first();
      const configuredFingerprint = await hmac((env.P01_ADMIN_EMAIL || "").toLowerCase(), env.P01_ADMIN_EMAIL_KEY || "");
      if (hasAdmin || !same(emailFingerprint, configuredFingerprint)) return error("admin_credentials_invalid", 401);
      const expected = await pbkdf2(password, env.P01_ADMIN_PASSWORD_SALT || "");
      if (!env.P01_ADMIN_PASSWORD_HASH || !same(expected, env.P01_ADMIN_PASSWORD_HASH)) return error("admin_credentials_invalid", 401);
      const id = crypto.randomUUID();
      await env.DB.prepare("INSERT INTO admin_users (id, email_fingerprint, display_name, password_salt, password_hash, created_at) VALUES (?, ?, ?, ?, ?, ?)")
        .bind(id, emailFingerprint, "Admin CIRVALT", env.P01_ADMIN_PASSWORD_SALT, env.P01_ADMIN_PASSWORD_HASH, Date.now()).run();
      account = { id, email, display_name: "Admin CIRVALT" };
      await writeAudit(env, "admin.initialized", id);
    } else {
      const actual = await pbkdf2(password, account.password_salt);
      if (!same(actual, account.password_hash)) return error("admin_credentials_invalid", 401);
    }
    const session = await createAdminSession(env, account.id);
    return json({ authenticated: true, token: session.token, expires_at: session.expires_at });
  }

  if (path.startsWith("/v1/admin/")) {
    const admin = await requireAdmin(request, env);
    if (!admin) return error("admin_authentication_required", 401);
    if (path === "/v1/admin/session" && method === "GET") return json({ authenticated: true });
    if (path === "/v1/admin/logout" && method === "POST") {
      const token = /^Bearer (.+)$/.exec(request.headers.get("authorization") || "")?.[1] || "";
      await env.DB.prepare("DELETE FROM admin_sessions WHERE token_hash = ?").bind(await digest(token)).run();
      return json({ authenticated: false });
    }
    if (path === "/v1/admin/station" && method === "GET") return json(await stationStatus(env));
    if (path === "/v1/admin/mqtt" && method === "GET") {
      const data = await env.DB.prepare("SELECT host, port, tls, username, topic_prefix, password_ciphertext FROM mqtt_config WHERE id = 1").first();
      if (!data) return json({ configured: false, connected: false, host: "", port: 8883, username: "", tls: true, topic_prefix: "P01", password_configured: false });
      return json({ configured: true, connected: false, ...data, password_configured: !!data.password_ciphertext, password_ciphertext: undefined });
    }
    if (path === "/v1/admin/mqtt" && method === "PUT") {
      const body = await bodyJson(request);
      const host = String(body.host || "").trim();
      const port = Number(body.port);
      if (!host || host.length > 253 || !Number.isInteger(port) || port < 1 || port > 65535) return error("mqtt_configuration_invalid", 422);
      let existing = await env.DB.prepare("SELECT password_ciphertext FROM mqtt_config WHERE id = 1").first();
      const cipher = body.password ? await encryptSecret(String(body.password), env) : existing?.password_ciphertext || null;
      await env.DB.prepare("INSERT INTO mqtt_config (id, host, port, tls, username, topic_prefix, password_ciphertext, updated_at) VALUES (1, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT(id) DO UPDATE SET host=excluded.host, port=excluded.port, tls=excluded.tls, username=excluded.username, topic_prefix=excluded.topic_prefix, password_ciphertext=excluded.password_ciphertext, updated_at=excluded.updated_at")
        .bind(host, port, body.tls === true ? 1 : 0, String(body.username || "").slice(0, 128), String(body.topic_prefix || "P01").slice(0, 50), cipher, Date.now()).run();
      await writeAudit(env, "mqtt.updated", admin.id, { host, port, tls: body.tls === true });
      return json({ saved: true });
    }
    if (path === "/v1/admin/mqtt/test" && method === "POST") {
      try { return json(await enqueueCommand(env, "mqtt.test", {}, admin.id)); }
      catch (e) { return error(["station_unavailable", "station_busy", "station_state_unknown", "mqtt_not_configured"].includes(e.message) ? e.message : "command_unavailable", 503); }
    }
    if (path === "/v1/admin/components/test" && method === "POST") {
      try { return json(await enqueueCommand(env, "component.test", await bodyJson(request), admin.id)); }
      catch (e) { return error(["station_unavailable", "station_busy", "station_state_unknown", "mqtt_disconnected"].includes(e.message) ? e.message : "command_unavailable", 503); }
    }
    if (path === "/v1/admin/led" && method === "POST") {
      const body = await bodyJson(request);
      if (!["red", "green"].includes(body.color) || !["on", "off"].includes(body.state)) return error("led_command_invalid", 422);
      try { return json(await enqueueCommand(env, "led", body, admin.id)); }
      catch (e) { return error(["station_unavailable", "station_busy", "station_state_unknown", "mqtt_disconnected"].includes(e.message) ? e.message : "command_unavailable", 503); }
    }
    if (path === "/v1/admin/servo" && method === "POST") {
      const body = await bodyJson(request);
      if (!["door", "tray"].includes(body.servo) || !Number.isFinite(body.angle_deg) || body.angle_deg < 0 || body.angle_deg > 180) return error("servo_command_invalid", 422);
      try { return json(await enqueueCommand(env, "servo", body, admin.id)); }
      catch (e) { return error(["station_unavailable", "station_busy", "station_state_unknown", "mqtt_disconnected", "servo_limits_unverified", "servo_angle_out_of_range"].includes(e.message) ? e.message : "command_unavailable", 503); }
    }
    return error("not_found", 404);
  }

  if (path.startsWith("/v1/station/")) {
    if (!await requireCore(request, env)) return error("station_authentication_required", 401);
    if (path === "/v1/station/heartbeat" && method === "POST") {
      const body = await bodyJson(request);
      const state = JSON.stringify(body.state || {});
      await env.DB.prepare("INSERT INTO station_state (station_id, last_seen_at, state_json) VALUES ('P01', ?, ?) ON CONFLICT(station_id) DO UPDATE SET last_seen_at=excluded.last_seen_at, state_json=excluded.state_json")
        .bind(Date.now(), state).run();
      return json({ accepted: true, server_time: new Date().toISOString() });
    }
    if (path === "/v1/station/config" && method === "GET") {
      const row = await env.DB.prepare("SELECT host, port, tls, username, topic_prefix, password_ciphertext FROM mqtt_config WHERE id = 1").first();
      if (!row) return json({ configured: false });
      return json({ configured: true, host: row.host, port: row.port, tls: !!row.tls, username: row.username, topic_prefix: row.topic_prefix, password: await decryptSecret(row.password_ciphertext, env) });
    }
    if (path === "/v1/station/commands" && method === "GET") {
      const rows = await env.DB.prepare("SELECT id, kind, payload_json, created_at, expires_at FROM station_commands WHERE status = 'queued' AND expires_at > ? ORDER BY created_at LIMIT 10").bind(Date.now()).all();
      for (const row of rows.results) {
        await env.DB.prepare("UPDATE station_commands SET status = 'sent' WHERE id = ? AND status = 'queued'").bind(row.id).run();
      }
      return json({ commands: rows.results.map((row) => ({ id: row.id, kind: row.kind, payload: JSON.parse(row.payload_json) })) });
    }
    if (path === "/v1/station/commands/ack" && method === "POST") {
      const body = await bodyJson(request);
      if (!body.id || !["complete", "failed"].includes(body.status)) return error("command_ack_invalid", 422);
      await env.DB.prepare("UPDATE station_commands SET status = ?, result_json = ?, completed_at = ? WHERE id = ? AND status = 'sent'")
        .bind(body.status, JSON.stringify(body.result || {}), Date.now(), body.id).run();
      return json({ accepted: true });
    }
    return error("not_found", 404);
  }

  if (path === "/v1/accounts" || path === "/v1/login" || path === "/v1/me" || path === "/v1/participation/claim") {
    return error("participant_service_not_ready", 503);
  }
  if (path.startsWith(API_PREFIX) || path === "/healthz") return error("not_found", 404);

  // Keep the existing published interface as the source of truth while the API
  // runs at the same origin on this Worker host.
  if (method !== "GET" && method !== "HEAD") return error("not_found", 404);
  const upstreamUrl = new URL(GH_PAGES_ROOT);
  upstreamUrl.pathname = `${upstreamUrl.pathname.replace(/\/$/, "")}${url.pathname}`;
  upstreamUrl.search = url.search;
  const upstreamHeaders = new Headers();
  for (const name of ["accept", "accept-language", "if-none-match", "if-modified-since"]) {
    const value = request.headers.get(name);
    if (value) upstreamHeaders.set(name, value);
  }
  const upstream = await fetch(new Request(upstreamUrl, { method, headers: upstreamHeaders, redirect: "follow" }));
  const headers = new Headers(upstream.headers);
  headers.set("cache-control", "no-cache");
  return new Response(upstream.body, { status: upstream.status, headers });
}

export default {
  async fetch(request, env) {
    const origin = allowedOrigin(request, env);
    if (request.method === "OPTIONS") {
      if (!origin) return new Response(null, { status: 403 });
      return withCors(new Response(null, { status: 204 }), origin);
    }
    if (request.headers.has("origin") && !origin) return error("origin_not_allowed", 403);
    if (["POST", "PUT", "PATCH", "DELETE"].includes(request.method) && request.url.includes("/v1/admin/") && !origin) return error("origin_not_allowed", 403);
    try {
      const response = await route(request, env);
      return origin ? withCors(response, origin) : response;
    } catch (e) {
      console.error("P01 request failed", { path: new URL(request.url).pathname, name: e?.name || "Error" });
      const response = error(e.message === "request_too_large" ? e.message : "service_unavailable", e.message === "request_too_large" ? 413 : 503);
      return origin ? withCors(response, origin) : response;
    }
  },
};
