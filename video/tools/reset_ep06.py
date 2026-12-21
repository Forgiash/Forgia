#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Reset demo data for Episode 6 (Monitoring and diagnostics)."""
import json
import math
import sqlite3
import time
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

BASE = "http://127.0.0.1:8000/api"
ADMIN_TOKEN = "f3a9c2e7b1d84f60a5c9e2d7b4f1a6c3"
VIDEO_ROOT = Path(__file__).resolve().parent.parent
DB_FILE = Path(r"C:\odoo\forgia\Forgia-repo\forgia.db")
DEMO_USER = "demo"
DEMO_PASS = "ForgiaDemo2026!"

BUILD_LOG = """17:20:00 Project acme-erp - branch feature/report (dev) - Odoo 19.0 community
17:20:00 (simulated) checkout acme/odoo-addons@feature/report 48a3421
17:20:00 Modules in the repository: none
17:20:00 Development: new database with demo data
17:20:00 Tests disabled in the project
17:20:00 $ odoo -d acme_erp__feature_report_48a342 --db-filter ^acme_erp__feature_report_48a342$ -i base --with-demo --smtp forgia-mailpit --smtp-port 1025 --smtp-user forgia-acme-erp-feature-report-48a342 --stop-after-init --no-http
17:20:01 2026-12-21 17:20:01,184 1 INFO ? odoo: Odoo version 19.0
17:20:01 2026-12-21 17:20:01,360 1 INFO acme_erp__feature_report_48a342 odoo.modules.loading: loading 45 modules...
17:20:02 2026-12-21 17:20:02,512 1 INFO acme_erp__feature_report_48a342 odoo.modules.loading: Modules loaded.
17:20:02 2026-12-21 17:20:02,680 1 INFO acme_erp__feature_report_48a342 odoo.service.server: Initiating shutdown
17:20:03 Service started: https://acme-erp-feature-report.forgia.localhost
17:20:03 Outgoing emails caught by the mail catcher (none reach recipients): Email tab
17:20:03 Build finished: success
"""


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
    con = sqlite3.connect(DB_FILE)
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
    dev = next(b for b in p["branches"] if b["name"] == "feature/report")
    did = dev["id"]
    call("PATCH", f"/branches/{did}", {"slow_ms": 500})
    builds = call("GET", f"/branches/{did}/builds")
    bid = builds[0]["id"]
    now = datetime.utcnow()
    con = sqlite3.connect(DB_FILE)
    cur = con.cursor()
    cur.execute("update builds set log=? where id=?", (BUILD_LOG, bid))
    # demo CPU/memory samples for the Monitoring tab (target b:<branch id>), last 24h every 4 minutes
    cur.execute("delete from metric_samples where target=?", (f"b:{did}",))
    rows = []
    for i in range(360):
        ts = now - timedelta(minutes=4 * i)
        cpu = 15 + 7 * math.sin(i / 17.0) + 2.5 * math.sin(i / 4.3)
        if i % 61 == 0:
            cpu += 21.0
        if i % 37 == 0:
            cpu += 6.0
        cpu = max(1.5, round(cpu, 1))
        mem = 720 + 90 * math.sin(i / 33.0) + 25 * math.sin(i / 6.0)
        rows.append((ts.strftime("%Y-%m-%d %H:%M:%S.%f"), f"b:{did}", "forgia", cpu, round(mem, 1), 2048.0))
    cur.executemany("insert into metric_samples (ts, target, grp, cpu, mem, mem_limit) values (?,?,?,?,?,?)", rows)
    con.commit()
    con.close()
    print(f"project {p['id']} {p['name']} Odoo {p['odoo_version']} {p['edition']}")
    for b in p["branches"]:
        print(f"  branch {b['id']} {b['name']} [{b['stage']}] eff={b['effective_version']} build={b['last_build']['status']} container={b['container_status']}")
    print(f"dev branch {did}: slow_ms=500, latest build {bid} log rewritten, metric_samples={len(rows)}")
    u = call("POST", "/users", {"username": DEMO_USER, "password": DEMO_PASS, "role": "admin", "github_login": "demo-gh"})
    print("user", u["username"], u["role"])
    con = sqlite3.connect(DB_FILE)
    con.execute("delete from audit_events")
    con.commit()
    con.close()
    tok = call("POST", "/auth/login", {"username": DEMO_USER, "password": DEMO_PASS, "code": ""})
    token = tok.get("token") if isinstance(tok, dict) else tok
    if not token:
        raise SystemExit(f"no token in login response: {tok}")
    (VIDEO_ROOT / "_work" / "ep06_session_token.txt").write_text(token, encoding="utf-8")
    print("session token written, len", len(token))
    print("audit:", [(e["action"], e["username"], e["target"]) for e in call("GET", "/audit?limit=5")])


if __name__ == "__main__":
    main()
