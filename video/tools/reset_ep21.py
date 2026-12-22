#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Reset demo data for Episode 21 (Updating Forgia safely: backup, update, checks).

Recreates acme-erp (Odoo 19.0 Community, acme/odoo-addons) with main (production) and one
development branch, feature/invoicing. Seeds two past backups of production (a scheduled one from
last night and one taken before a deploy) so the Backup tab already has history; the manual backup
made during the recording is created by the console. Rewrites the build logs in English, clears the
audit log, creates the admin user demo, signs in, writes _work/ep21_session_token.txt and
_work/ep21_demo.json. Run it AFTER starting tools/demo_ep21_server.py.
"""
import json
import sqlite3
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
from demo_ep21_server import ep08  # noqa: E402

to_en = ep08.to_en

BASE = "http://127.0.0.1:8000/api"
ADMIN_TOKEN = "f3a9c2e7b1d84f60a5c9e2d7b4f1a6c3"
VIDEO_ROOT = TOOLS.parent
DB_FILE = VIDEO_ROOT / "forgia.db"   # the demo server runs from the video folder
DEMO_USER = "demo"
DEMO_PASS = "ForgiaDemo2026!"


def call(method, path, body=None, token=ADMIN_TOKEN):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method, headers={
        "Authorization": "Bearer " + token, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read().decode()
            return json.loads(raw) if raw else None
    except urllib.error.HTTPError as e:
        raise SystemExit(f"{method} {path}: {e.code} {e.read().decode()[:300]}")


def wait_branches(pid, names, timeout=90):
    last = None
    for _ in range(timeout * 2):
        p = call("GET", f"/projects/{pid}")
        bs = {b["name"]: b for b in p["branches"]}
        if all(n in bs for n in names):
            last = bs
            if all(bs[n]["last_build"] and bs[n]["last_build"]["status"] == "success"
                   and bs[n]["container_status"] == "running" for n in names):
                return p
        time.sleep(0.5)
    raise SystemExit(f"branches not ready: {last}")


def wait_backup(pid, count, timeout=60):
    for _ in range(timeout * 2):
        bks = call("GET", f"/projects/{pid}/backups")
        done = [b for b in bks if b["status"] == "done"]
        if len(done) >= count:
            return bks
        time.sleep(0.5)
    raise SystemExit(f"backup not ready: {call('GET', f'/projects/{pid}/backups')}")


def main():
    con = sqlite3.connect(DB_FILE)
    for table in ("audit_events", "user_sessions", "users", "registration", "ssh_keys", "notify_settings"):
        con.execute(f"delete from {table}")
    con.execute("insert into registration (id, status, ask_after, email, name, company, lang, consent_at, sent_at, "
                "username) values (1, 'never', null, '', '', '', 'en', null, null, ?)", (DEMO_USER,))
    con.commit()
    con.close()
    for p in call("GET", "/projects"):
        try:
            call("DELETE", f"/projects/{p['id']}?confirm={p['name']}&with_backups=true")
            print("deleted", p["name"])
        except SystemExit as e:
            print("delete issue:", e)
    time.sleep(2)

    p = call("POST", "/projects", {
        "name": "acme-erp", "repo": "acme/odoo-addons", "odoo_version": "19.0",
        "edition": "community", "git_token": "ghp_demo123", "run_tests": False, "auto_branches": True,
    })
    pid = p["id"]
    main_id = p["branches"][0]["id"]
    print("project", pid, "main", main_id)
    wait_branches(pid, ["main"])
    call("POST", f"/projects/{pid}/branches", {"name": "feature/invoicing", "stage": "dev"})
    proj = wait_branches(pid, ["main", "feature/invoicing"])
    print("branches:", [(b["id"], b["name"], b["stage"], b["last_build"]["status"]) for b in proj["branches"]])

    # two past backups of production: scheduled (last night) and before a deploy
    call("POST", f"/projects/{pid}/backups", {})
    wait_backup(pid, 1)
    call("POST", f"/projects/{pid}/backups", {})
    bks = wait_backup(pid, 2)
    bks = sorted(bks, key=lambda x: x["id"])
    now = datetime.now(timezone.utc)
    con = sqlite3.connect(DB_FILE)
    # created_at is stored as naive UTC (SQLAlchemy DateTime)
    con.execute("update backups set kind='scheduled', created_at=? where id=?",
                ((now - timedelta(hours=17)).strftime("%Y-%m-%d %H:%M:%S.%f"), bks[0]["id"]))
    con.execute("update backups set kind='pre-deploy', created_at=? where id=?",
                ((now - timedelta(days=3, hours=2)).strftime("%Y-%m-%d %H:%M:%S.%f"), bks[1]["id"]))
    con.commit()
    con.close()
    print("backups:", [(b["id"], b["kind"], b["status"], b["size_bytes"]) for b in call("GET", f"/projects/{pid}/backups")])

    # build logs of the normal (simulated) builds in English
    con = sqlite3.connect(DB_FILE)
    for bid, log in con.execute("select id, log from builds").fetchall():
        new_log = "\n".join(to_en(line) for line in (log or "").split("\n"))
        con.execute("update builds set log=? where id=?", (new_log, bid))
    con.commit()
    con.close()

    demo = call("POST", "/users", {"username": DEMO_USER, "password": DEMO_PASS, "role": "admin",
                                   "github_login": "demo-gh"})
    print("user", demo["username"], demo["role"])
    tok = call("POST", "/auth/login", {"username": DEMO_USER, "password": DEMO_PASS, "code": ""})
    token = tok.get("token") if isinstance(tok, dict) else tok
    if not token:
        raise SystemExit(f"no token in login response: {tok}")
    con = sqlite3.connect(DB_FILE)
    con.execute("delete from audit_events")
    con.commit()
    con.close()
    work = VIDEO_ROOT / "_work"
    (work / "ep21_session_token.txt").write_text(token, encoding="utf-8")
    bs = {b["name"]: b["id"] for b in proj["branches"]}
    info = {"pid": pid, "main": main_id, "invoicing": bs["feature/invoicing"], "api_token": ADMIN_TOKEN,
            "password": DEMO_PASS}
    (work / "ep21_demo.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    print("demo info:", info)
    print("session token written, len", len(token))


if __name__ == "__main__":
    main()
