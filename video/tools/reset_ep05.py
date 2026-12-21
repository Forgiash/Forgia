#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Reset demo data for Episode 5: project acme-erp (Odoo 19.0) + admin user 'demo' + session token."""
import json
import sqlite3
import time
import urllib.request
from pathlib import Path

BASE = "http://127.0.0.1:8000/api"
ADMIN_TOKEN = "f3a9c2e7b1d84f60a5c9e2d7b4f1a6c3"
VIDEO_ROOT = Path(__file__).resolve().parent.parent
DB = Path(r"C:\odoo\forgia\Forgia-repo\forgia.db")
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


def main():
    # clean audit/session/users for a tidy Activity page
    con = sqlite3.connect(DB)
    cur = con.cursor()
    cur.execute("delete from audit_events")
    cur.execute("delete from user_sessions")
    cur.execute("delete from users")
    con.commit()
    con.close()
    for p in call("GET", "/projects"):
        call("DELETE", f"/projects/{p['id']}?confirm={p['name']}&with_backups=true")
        print("deleted", p["name"])
    time.sleep(1.5)
    p = call("POST", "/projects", {
        "name": "acme-erp", "repo": "acme/odoo-addons", "odoo_version": "19.0",
        "edition": "community", "git_token": "ghp_demo123", "run_tests": False, "auto_branches": True,
    })
    pid = p["id"]
    time.sleep(1.5)
    for b in ({"name": "staging", "stage": "staging"}, {"name": "feature/report", "stage": "dev"}):
        call("POST", f"/projects/{pid}/branches", b)
    for _ in range(25):
        time.sleep(1)
        p = call("GET", f"/projects/{pid}")
        bs = p["branches"]
        if len(bs) == 3 and all(b["last_build"]["status"] == "success" and b["container_status"] == "running" for b in bs):
            break
    print(f"project {p['id']} {p['name']} Odoo {p['odoo_version']} {p['edition']}")
    for b in p["branches"]:
        print(f"  branch {b['id']} {b['name']} [{b['stage']}] build={b['last_build']['status']} container={b['container_status']} public={b.get('public')}")
    # admin user demo + session token for the recording
    u = call("POST", "/users", {"username": DEMO_USER, "password": DEMO_PASS, "role": "admin", "github_login": "demo-gh"})
    print("user", u["username"], u["role"])
    con = sqlite3.connect(DB)
    con.execute("delete from audit_events")
    con.commit()
    con.close()
    tok = call("POST", "/auth/login", {"username": DEMO_USER, "password": DEMO_PASS, "code": ""})
    token = tok.get("token") if isinstance(tok, dict) else tok
    if not token:
        raise SystemExit(f"no token in login response: {tok}")
    (VIDEO_ROOT / "_work" / "ep05_session_token.txt").write_text(token, encoding="utf-8")
    print("session token written, len", len(token))
    print("audit:", [(e["action"], e["username"], e["target"]) for e in call("GET", "/audit?limit=5")])


if __name__ == "__main__":
    main()
