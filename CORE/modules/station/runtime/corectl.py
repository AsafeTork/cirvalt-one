#!/usr/bin/env python3
# CIRVALT MODULE
# ID: CV-P01-CORE-22d73e5e-c409-4139-bd7d-a7bbb6456b84
# DOMAIN: CORE
# PURPOSE: CORE/modules/station/runtime/corectl.py
# CIRVALT MODULE: CV-CORE-SECTION-ee04d95c-b573-47a6-80f5-d80eaca2f1d0 | Responsabilidade: CORE/modules/station/runtime/corectl.py. Mantenha esta lógica neste módulo e conecte outros domínios por contratos explícitos.
"""Offline administration for the local P01 CORE database."""

import argparse
import datetime
import json
import secrets
import sqlite3
from pathlib import Path

try:
    from CORE.modules.station.runtime import server
except ModuleNotFoundError:  # installed notebook image
    import server


def db_connect():
    server.initialize()
    return server.connect_db()


def issue_code(args):
    if not server.valid_id(args.user_ref):
        raise SystemExit("user-ref must be an opaque ID (not an email or document).")
    if args.minutes < 1 or args.minutes > 24 * 60:
        raise SystemExit("minutes must be between 1 and 1440.")
    code = server.new_code()
    digest = server.code_digest(code)
    expires = (datetime.datetime.now(datetime.timezone.utc) +
               datetime.timedelta(minutes=args.minutes)).isoformat(
                   timespec="seconds").replace("+00:00", "Z")
    with db_connect() as db:
        db.execute(
            "INSERT INTO local_access_codes(code_hash,station_id,user_ref,"
            "expires_at,created_at) VALUES(?,?,?,?,?)",
            (digest, args.station_id, args.user_ref, expires, server.now_utc())
        )
    print(json.dumps({
        "code": code, "station_id": args.station_id,
        "expires_at": expires, "uses": 1,
    }, ensure_ascii=False))


def pending(args):
    with db_connect() as db:
        rows = db.execute(
            "SELECT event_id,station_id,session_id,event_type,sequence,occurred_at,"
            "recorded_at,payload_json FROM physical_events "
            "WHERE sync_state IN ('queued','conflict') "
            "ORDER BY recorded_at LIMIT ?", (args.limit,)
        ).fetchall()
    output = []
    for row in rows:
        item = dict(row)
        item["payload"] = json.loads(item.pop("payload_json"))
        output.append(item)
    print(json.dumps(output, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser(description="CIRVALT ONE P01 local CORE")
    commands = parser.add_subparsers(dest="command", required=True)

    code = commands.add_parser("issue-code", help="create one offline one-use code")
    code.add_argument("--user-ref", required=True, help="opaque platform user ID")
    code.add_argument("--station-id", default=server.STATION_ID)
    code.add_argument("--minutes", type=int, default=15)
    code.set_defaults(run=issue_code)

    queue = commands.add_parser("pending", help="show queued local events")
    queue.add_argument("--limit", type=int, default=100)
    queue.set_defaults(run=pending)

    args = parser.parse_args()
    if args.command == "pending" and not 1 <= args.limit <= 500:
        raise SystemExit("limit must be between 1 and 500.")
    args.run(args)


if __name__ == "__main__":
    main()
