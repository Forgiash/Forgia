#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Reset demo data for Episode 10 (Standby server and promote).

Primary side: deletes and recreates the project acme-erp (Odoo 19.0 Community) with main (production),
staging/invoicing (staging) and feature/invoicing (development), rewrites the build logs in English,
clears the standby state (fake-data/standby) so the Standby server tab starts not paired, creates the
admin user demo and writes the session token + ids to _work/ep10_demo.json.
Standby side: writes the standby's own configuration (riserva.conf, file-copy status, replica streaming)
in _work/ep10_standby and clears any promotion state.
Run it AFTER starting tools/demo_ep10_server.py and tools/demo_ep10_standby_server.py, and do not restart
them before recording.
"""
import json
import shutil
import sqlite3
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
from demo_ep10_server import to_en  # noqa: E402

BASE = "http://127.0.0.1:8000/api"
ADMIN_TOKEN = "f3a9c2e7b1d84f60a5c9e2d7b4f1a6c3"
VIDEO_ROOT = TOOLS.parent
DATA_DIR = VIDEO_ROOT / "_work" / "fake-data"
DB_FILE = VIDEO_ROOT / "forgia.db"
STANDBY_DIR = VIDEO_ROOT / "_work" / "ep10_standby"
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
    # primary: clear standby configuration; standby: clear promotion state and configure it
    shutil.rmtree(DATA_DIR / "standby", ignore_errors=True)
    STANDBY_DIR.mkdir(parents=True, exist_ok=True)
    for name in ("promozione", "promuovi.log", "primario.env", "forgia.db"):
        (STANDBY_DIR / name).unlink(missing_ok=True)
    (STANDBY_DIR / "riserva.conf").write_text(
        "# Server di riserva di Forgia (demo)\n"
        "PRIMARIO=80.211.10.10\n"
        "RISERVA_IP=80.211.10.20\n"
        "SSH_PORT=22\n"
        "PG_PORT=15432\n"
        "REPL_USER=forgia_replica\n"
        "REPL_PASSWORD=demo\n"
        "SLOT=forgia_riserva\n"
        "DATA=/srv/forgia\n"
        "BACKEND=/root/forgia-backend\n",
        encoding="utf-8")
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    (STANDBY_DIR / "stato-sync.json").write_text(json.dumps({
        "at": now, "ok": True, "seconds": 42, "message": "", "volumes": 3,
        "standby_ip": "80.211.10.20", "in_recovery": True, "receiver": "streaming", "lag_s": 0.8,
        "disk_free": 38 * 2 ** 30, "disk_total": 80 * 2 ** 30,
    }), encoding="utf-8")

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

    call("POST", f"/projects/{pid}/branches", {"name": "staging/invoicing", "stage": "staging"})
    wait_branches(pid, ["main", "staging/invoicing"])
    call("POST", f"/projects/{pid}/branches", {"name": "feature/invoicing", "stage": "dev"})
    proj = wait_branches(pid, ["main", "staging/invoicing", "feature/invoicing"])
    print("branches:", [(b["name"], b["stage"], b["container_status"]) for b in proj["branches"]])

    # initial build logs: Italian from the backend -> English
    con = sqlite3.connect(DB_FILE)
    for bid, log in con.execute("select id, log from builds").fetchall():
        new_log = "\n".join(to_en(line) for line in (log or "").split("\n"))
        con.execute("update builds set log=? where id=?", (new_log, bid))
    con.commit()
    for row in con.execute("select b.id, br.name, b.trigger, b.status from builds b join branches br on br.id=b.branch_id order by b.id"):
        print("build", row)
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
    (work / "ep10_session_token.txt").write_text(token, encoding="utf-8")
    proj = call("GET", f"/projects/{pid}")
    info = {
        "pid": pid, "main": main_id,
        "branches": {b["name"]: b["id"] for b in proj["branches"]},
        "stages": {b["name"]: b["stage"] for b in proj["branches"]},
        "api_token": ADMIN_TOKEN,
    }
    (work / "ep10_demo.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    sb = call("GET", "/system/standby")
    print("standby paired:", sb["paired"], "problems:", sb["problems"], "standby_ip:", sb["standby_ip"])
    print("demo info:", info)
    print("session token written, len", len(token))


if __name__ == "__main__":
    main()
