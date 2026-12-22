#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Reset demo data for Episode 20 (Working as a team: SSH keys, roles, email alerts).

Recreates acme-erp (Odoo 19.0 Community, acme/odoo-addons) with main (production), staging and the
development branches feature/invoicing and feature/report. Creates the users:
  demo  (Forgia Admin, GitHub login demo-gh) - the one used for the recording, no SSH keys yet
  anna  (User, Tester on the project)
  marco (User, Developer on the project)
  luca  (User, not yet on the project: he is added from the Collaborators tab during the recording)
Leaves email notifications off. Rewrites the build logs in English, clears audit log and SSH keys,
signs in as demo and writes _work/ep20_session_token.txt and _work/ep20_demo.json.
Run it AFTER starting tools/demo_ep20_server.py and do not restart the server before recording.
"""
import json
import sqlite3
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
from demo_ep20_server import ep08  # noqa: E402

to_en = ep08.to_en

BASE = "http://127.0.0.1:8000/api"
ADMIN_TOKEN = "f3a9c2e7b1d84f60a5c9e2d7b4f1a6c3"
VIDEO_ROOT = TOOLS.parent
DB_FILE = VIDEO_ROOT / "forgia.db"   # the demo server runs from the video folder
DEMO_USER = "demo"
DEMO_PASS = "ForgiaDemo2026!"
PEOPLE = [
    ("anna", "AnnaDemo2026!", "tester"),
    ("marco", "MarcoDemo2026!", "developer"),
    ("luca", "LucaDemo2026!", None),
]
ANNA_PASS = "AnnaDemo2026!"
MARCO_PASS = "MarcoDemo2026!"
LUCA_PASS = "LucaDemo2026!"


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
    call("POST", f"/projects/{pid}/branches", {"name": "staging", "stage": "staging"})
    wait_branches(pid, ["main", "staging"])
    call("POST", f"/projects/{pid}/branches", {"name": "feature/invoicing", "stage": "dev"})
    wait_branches(pid, ["main", "staging", "feature/invoicing"])
    call("POST", f"/projects/{pid}/branches", {"name": "feature/report", "stage": "dev"})
    proj = wait_branches(pid, ["main", "staging", "feature/invoicing", "feature/report"])
    print("branches:", [(b["id"], b["name"], b["stage"], b["last_build"]["status"]) for b in proj["branches"]])

    # users: demo (Forgia Admin, GitHub linked) and the three collaborators
    demo = call("POST", "/users", {"username": DEMO_USER, "password": DEMO_PASS, "role": "admin",
                                   "github_login": "demo-gh"})
    print("user", demo["username"], demo["role"])
    ids = {}
    for name, pw, role in PEOPLE:
        u = call("POST", "/users", {"username": name, "password": pw, "role": "user"})
        ids[name] = u["id"]
        print("user", u["username"], u["role"], u["id"])
    call("PUT", f"/projects/{pid}/members/{ids['anna']}", {"role": "tester"})
    call("PUT", f"/projects/{pid}/members/{ids['marco']}", {"role": "developer"})
    members = call("GET", f"/projects/{pid}/members")
    print("members:", [(m["username"], m["role"]) for m in members["members"]],
          "candidates:", [c["username"] for c in members["candidates"]])

    # build logs of the normal (simulated) builds in English
    con = sqlite3.connect(DB_FILE)
    for bid, log in con.execute("select id, log from builds").fetchall():
        new_log = "\n".join(to_en(line) for line in (log or "").split("\n"))
        con.execute("update builds set log=? where id=?", (new_log, bid))
    con.commit()
    con.close()

    tok = call("POST", "/auth/login", {"username": DEMO_USER, "password": DEMO_PASS, "code": ""})
    token = tok.get("token") if isinstance(tok, dict) else tok
    if not token:
        raise SystemExit(f"no token in login response: {tok}")
    con = sqlite3.connect(DB_FILE)
    con.execute("delete from audit_events")
    con.commit()
    con.close()
    work = VIDEO_ROOT / "_work"
    (work / "ep20_session_token.txt").write_text(token, encoding="utf-8")
    bs = {b["name"]: b["id"] for b in proj["branches"]}
    info = {"pid": pid, "main": main_id, "staging": bs["staging"], "invoicing": bs["feature/invoicing"],
            "report": bs["feature/report"], "api_token": ADMIN_TOKEN, "users": ids,
            "passwords": {"demo": DEMO_PASS, "anna": ANNA_PASS, "marco": MARCO_PASS, "luca": LUCA_PASS}}
    (work / "ep20_demo.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    print("demo info:", info)
    print("session token written, len", len(token))


if __name__ == "__main__":
    main()
