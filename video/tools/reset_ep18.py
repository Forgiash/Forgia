#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Reset demo data for Episode 18 (The build failed, now what? Read the log, copy it, fix, rebuild).

Recreates acme-erp (Odoo 19.0 Community, acme/odoo-addons) with main (production) and feature/invoicing
(development, with module acme_invoicing). The branch's last build is seeded as failed: a push build
whose log ends with ModuleNotFoundError: No module named 'stdnum'. The Rebuilds made during the
recording are scripted by tools/demo_ep18_server.py (fail on a view field, fail on a missing Odoo
dependency, then succeed). Rewrites the other build logs in English, clears the audit log, creates
the admin user demo, signs in and writes _work/ep18_session_token.txt and _work/ep18_demo.json.
Run it AFTER starting tools/demo_ep18_server.py and do not restart the server before recording.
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
from demo_ep18_server import to_en  # noqa: E402

BASE = "http://127.0.0.1:8000/api"
ADMIN_TOKEN = "f3a9c2e7b1d84f60a5c9e2d7b4f1a6c3"
VIDEO_ROOT = TOOLS.parent
DB_FILE = VIDEO_ROOT / "forgia.db"   # the demo server runs from the video folder
DEMO_USER = "demo"
DEMO_PASS = "ForgiaDemo2026!"
BRANCH = "feature/invoicing"

FAIL_A = [
    "Project acme-erp · branch feature/invoicing (dev) · Odoo 19.0 Community",
    "(simulated) checkout acme/odoo-addons@feature/invoicing 9f3c2a1",
    "Modules in the repository: acme_invoicing",
    "Development: new database with demo data",
    "$ odoo -d acme_erp__feature_invoicing_4f2515 -i acme_invoicing --with-demo --stop-after-init --no-http --load-language=it_IT",
    "2026-01-01 00:00:00,000 1 INFO ? odoo: Odoo version 19.0",
    "2026-01-01 00:00:00,000 1 INFO acme_erp__feature_invoicing_4f2515 odoo.modules.loading: loading 1 modules...",
    "2026-01-01 00:00:00,000 1 INFO acme_erp__feature_invoicing_4f2515 odoo.modules.loading: loading acme_invoicing...",
    "2026-01-01 00:00:00,000 1 INFO acme_erp__feature_invoicing_4f2515 odoo.addons.acme_invoicing: loading models/account_move.py",
    "Traceback (most recent call last):",
    '  File "/usr/lib/python3/dist-packages/odoo/modules/loading.py", line 494, in load_module_graph',
    "    load_openerp_module(module_name)",
    '  File "/usr/lib/python3/dist-packages/odoo/modules/module.py", line 387, in load_openerp_module',
    '    __import__("odoo.addons." + module_name)',
    '  File "/mnt/extra-addons/acme_invoicing/models/account_move.py", line 4, in <module>',
    "    from stdnum.it import iva",
    "ModuleNotFoundError: No module named 'stdnum'",
    "2026-01-01 00:00:00,000 1 ERROR acme_erp__feature_invoicing_4f2515 odoo.modules.loading: Some modules failed to load: acme_invoicing",
    "2026-01-01 00:00:00,000 1 CRITICAL acme_erp__feature_invoicing_4f2515 odoo.service.server: Failed to initialize database.",
    "Build finished: failed",
]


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
    for table in ("audit_events", "user_sessions", "users", "registration"):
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
    call("POST", f"/projects/{pid}/branches", {"name": BRANCH, "stage": "dev"})
    proj = wait_branches(pid, ["main", BRANCH])
    feat = next(b for b in proj["branches"] if b["name"] == BRANCH)
    print("branches:", [(b["id"], b["name"], b["stage"], b["last_build"]["status"]) for b in proj["branches"]])

    # build logs of the normal (simulated) builds in English
    con = sqlite3.connect(DB_FILE)
    for bid, log in con.execute("select id, log from builds").fetchall():
        new_log = "\n".join(to_en(line) for line in (log or "").split("\n"))
        con.execute("update builds set log=? where id=?", (new_log, bid))

    # seed the failed push build that opens the episode
    now = datetime.now()
    start = now - timedelta(minutes=9)
    stamp = start.strftime("%H:%M:%S")
    log_lines = []
    for i, line in enumerate(FAIL_A):
        total = int(stamp[:2]) * 3600 + int(stamp[3:5]) * 60 + int(stamp[6:8]) + (i // 3)
        log_lines.append(f"{total // 3600:02d}:{(total % 3600) // 60:02d}:{total % 60:02d} {line}")
    con.execute(
        'insert into builds (branch_id, "commit", message, author, trigger, status, log, created_at, started_at, finished_at) '
        "values (?,?,?,?,?,?,?,?,?,?)",
        (feat["id"], "9f3c2a1", "acme_invoicing: invoice priority and VAT check", "demo", "push", "failed",
         "\n".join(log_lines), start.strftime("%Y-%m-%d %H:%M:%S.%f"), (start + timedelta(seconds=2)).strftime("%Y-%m-%d %H:%M:%S.%f"),
         (start + timedelta(seconds=19)).strftime("%Y-%m-%d %H:%M:%S.%f")))
    con.commit()
    for row in con.execute("select id, branch_id, trigger, message, status, length(log) from builds order by id"):
        print("build", row)
    con.close()

    proj = call("GET", f"/projects/{pid}")
    feat_b = next(b for b in proj["branches"] if b["name"] == BRANCH)
    print("feature last_build:", feat_b["last_build"]["id"], feat_b["last_build"]["status"], feat_b["last_build"]["message"])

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
    (work / "ep18_session_token.txt").write_text(token, encoding="utf-8")
    info = {"pid": pid, "main": main_id, "feature": feat["id"], "api_token": ADMIN_TOKEN}
    (work / "ep18_demo.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    print("demo info:", info)
    print("session token written, len", len(token))


if __name__ == "__main__":
    main()
