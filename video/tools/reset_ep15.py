#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Reset demo data for Episode 15 (Advanced backups: S3/SFTP, retention and restore test).

Recreates acme-erp (Odoo 19.0 Community) with main (production), staging/invoicing (staging) and
feature/invoicing (development), no off-site destinations, and seeds three realistic backups of
production (manual, daily, before deploy with a partial off-site copy) with their files.
Creates the admin user demo, signs in and writes _work/ep15_session_token.txt and _work/ep15_demo.json.
Run it AFTER starting tools/demo_ep15_server.py.
"""
import json
import sqlite3
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
from demo_ep15_server import to_en  # noqa: E402

BASE = "http://127.0.0.1:8000/api"
ADMIN_TOKEN = "f3a9c2e7b1d84f60a5c9e2d7b4f1a6c3"
VIDEO_ROOT = TOOLS.parent
DATA_DIR = VIDEO_ROOT / "_work" / "fake-data"
DB_FILE = VIDEO_ROOT / "forgia.db"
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


def wait_branches(pid, names, timeout=60):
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


def main():
    con = sqlite3.connect(DB_FILE)
    con.execute("delete from audit_events")
    con.execute("delete from user_sessions")
    con.execute("delete from users")
    con.execute("delete from registration")
    con.execute("insert into registration (id, status, ask_after, email, name, company, lang, consent_at, sent_at, "
                "username) values (1, 'never', null, '', '', '', 'en', null, null, ?)", (DEMO_USER,))
    con.commit()
    con.close()
    for p in call("GET", "/projects"):
        try:
            call("DELETE", f"/projects/{p['id']}?confirm={p['name']}?with_backups=true".replace("?with", "&with"))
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
    call("POST", f"/projects/{pid}/branches", {"name": "staging/invoicing", "stage": "staging"})
    wait_branches(pid, ["main", "staging/invoicing"])
    call("POST", f"/projects/{pid}/branches", {"name": "feature/invoicing", "stage": "dev"})
    proj = wait_branches(pid, ["main", "staging/invoicing", "feature/invoicing"])
    print("branches:", [(b["id"], b["name"], b["stage"], b["container_status"]) for b in proj["branches"]])

    # project settings: daily backups at 03:00, 14 days retention, staging not backed up
    call("PATCH", f"/projects/{pid}", {
        "backup_frequency": "daily", "backup_hour": 3, "backup_keep_days": 14,
        "backup_staging": False, "offsite": [],
    })

    # initial build logs: Italian from the backend -> English
    con = sqlite3.connect(DB_FILE)
    for bid, log in con.execute("select id, log from builds").fetchall():
        new_log = "\n".join(to_en(line) for line in (log or "").split("\n"))
        con.execute("update builds set log=? where id=?", (new_log, bid))
    con.commit()

    # realistic existing backups of production, with their files (dummy content, 12 MB size in the list)
    ok = [{"id": "d1", "name": "Office NAS", "status": "ok", "message": ""},
          {"id": "d2", "name": "Backblaze B2", "status": "ok", "message": ""}]
    bad = [{"id": "d1", "name": "Office NAS", "status": "failed", "message": "dial tcp 192.168.1.50:22: i/o timeout"},
           {"id": "d2", "name": "Backblaze B2", "status": "ok", "message": ""}]
    now = datetime.utcnow()
    seed = [
        ("manual", "acme-erp/20261220-101500-main-manual", 12 * 1024 * 1024 + 512 * 1024,
         now - timedelta(days=2, hours=1), "ok", "", ok),
        ("daily", "acme-erp/20261221-030000-main-daily", 12 * 1024 * 1024 + 512 * 1024,
         now - timedelta(days=1, hours=8), "ok", "", ok),
        ("pre-deploy", "acme-erp/20261219-174200-main-pre-deploy", 12 * 1024 * 1024 + 256 * 1024,
         now - timedelta(days=3, hours=5), "partial", "Office NAS: dial tcp 192.168.1.50:22: i/o timeout", bad),
    ]
    bdir = DATA_DIR / "backups"
    for kind, rel, size, at, offs, msg, results in seed:
        (bdir / (rel + ".dump")).parent.mkdir(parents=True, exist_ok=True)
        (bdir / (rel + ".dump")).write_bytes(b"FAKEDUMP " + rel.encode())
        (bdir / (rel + ".tgz")).write_bytes(b"FAKETAR " + rel.encode())
        con.execute("insert into backups (project_id, branch_name, kind, status, rel_path, size_bytes, offsite_status, "
                    "offsite_message, offsite_results, created_at) values (?,?,?,?,?,?,?,?,?,?)",
                    (pid, "main", kind, "done", rel, size, offs, msg, json.dumps(results),
                     at.strftime("%Y-%m-%d %H:%M:%S.%f")))
    con.commit()
    for row in con.execute("select id, kind, branch_name, status, size_bytes, offsite_status from backups order by id"):
        print("backup", row)
    con.close()

    demo = call("POST", "/users", {"username": DEMO_USER, "password": DEMO_PASS, "role": "admin",
                                   "github_login": "demo-gh"})
    print("user", demo["username"], demo["role"])
    con = sqlite3.connect(DB_FILE)
    con.execute("delete from audit_events")
    con.commit()
    con.close()
    tok = call("POST", "/auth/login", {"username": DEMO_USER, "password": DEMO_PASS, "code": ""})
    token = tok.get("token") if isinstance(tok, dict) else tok
    if not token:
        raise SystemExit(f"no token in login response: {tok}")
    work = VIDEO_ROOT / "_work"
    (work / "ep15_session_token.txt").write_text(token, encoding="utf-8")
    proj = call("GET", f"/projects/{pid}")
    info = {
        "pid": pid, "main": main_id,
        "branches": {b["name"]: b["id"] for b in proj["branches"]},
        "stages": {b["name"]: b["stage"] for b in proj["branches"]},
        "api_token": ADMIN_TOKEN,
    }
    (work / "ep15_demo.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    print("demo info:", info)
    print("session token written, len", len(token))


if __name__ == "__main__":
    main()
