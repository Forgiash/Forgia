#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Demo data for Episode 22. Run it AFTER starting tools/demo_ep22_server.py; do not restart the server afterwards.

acme-erp (Odoo 19.0 Community): main, staging, feature/delivery-rates; builds with English messages at the times of
the story; one row per minute of CPU, memory, requests, errors and response times from 27 to 29 December 2026:
slow from the deploy of 28 December at 10:30 (Rome) to the fix deployed at 17:50."""
import json
import math
import random
import sqlite3
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from demo_ep22_server import ADMIN_TOKEN, DATA, WORK  # noqa: E402

BASE = "http://127.0.0.1:8000/api"
DB_FILE = DATA / "forgia.db"
USER, PASS = "demo", "ForgiaDemo2026!"
ROME = timedelta(hours=1)
SLOW, FIXED = datetime(2026, 12, 28, 10, 32), datetime(2026, 12, 28, 17, 52)   # Rome


def call(method, path, body=None, token=ADMIN_TOKEN):
    req = urllib.request.Request(BASE + path, data=json.dumps(body).encode() if body is not None else None, method=method,
                                 headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read().decode()
            return json.loads(raw) if raw else None
    except urllib.error.HTTPError as e:
        raise SystemExit(f"{method} {path}: {e.code} {e.read().decode()[:300]}")


def load(h: float) -> float:
    """How busy the company is at hour h: a working day with a lunch break, and little else."""
    day = 1 / (1 + math.exp(-(h - 8.4) * 3)) * 1 / (1 + math.exp((h - 18.2) * 2.2))
    return 0.04 + day * (1 - 0.45 * math.exp(-((h - 13.2) / 0.55) ** 2))


def samples(target: str):
    rnd = random.Random(22)
    t, end = datetime(2026, 12, 27, 14, 0), datetime(2026, 12, 29, 13, 0)
    while t < end:
        w = load(t.hour + t.minute / 60)
        slow = SLOW <= t < FIXED
        req = max(0, round(w * 42 + rnd.gauss(0, 1 + 3.5 * w)))
        timed = round(req * 0.8)
        mean = min(785, (rnd.gauss(645, 45) if slow else rnd.gauss(196, 17)) + (rnd.random() < 0.05) * rnd.uniform(30, 90))
        err = 1 if w > .3 and rnd.random() < 0.012 else 0
        cpu = 2 + w * (15 if slow else 10) + abs(rnd.gauss(0, 1.6))
        mem = 860 + 70 * w + rnd.gauss(0, 5)
        yield ((t - ROME).isoformat(sep=" ") + ".000000", target, "forgia", round(cpu, 1), round(mem, 1), 4096.0, req, err,
               1 if rnd.random() < .02 * w else 0, timed, round(mean * timed, 1),
               round(mean * rnd.uniform(4, 9.6), 1) if timed else 0.0)
        t += timedelta(minutes=1)


def main():
    for p in call("GET", "/projects"):
        call("DELETE", f"/projects/{p['id']}?confirm={p['name']}&with_backups=true")
    con = sqlite3.connect(DB_FILE, timeout=20)
    for table in ("audit_events", "user_sessions", "users", "registration", "metric_samples", "metric_hourly"):
        con.execute(f"delete from {table}")
    con.execute("insert into registration (id, status, ask_after, email, name, company, lang, consent_at, sent_at, "
                "username) values (1, 'never', null, '', '', '', 'en', null, null, ?)", (USER,))
    con.commit()
    p = call("POST", "/projects", {"name": "acme-erp", "repo": "acme/odoo-addons", "odoo_version": "19.0",
                                   "git_token": "ghp_demo1234567890", "run_tests": False})
    for name, stage in (("staging", "staging"), ("feature/delivery-rates", "dev")):
        call("POST", f"/projects/{p['id']}/branches", {"name": name, "stage": stage})
    for _ in range(60):
        bs = call("GET", f"/projects/{p['id']}")["branches"]
        if len(bs) == 3 and all((b["last_build"] or {}).get("status") == "success" for b in bs):
            break
        time.sleep(0.5)
    else:
        raise SystemExit("builds not finished")
    ids = {b["name"]: b["id"] for b in bs}
    main_id = ids["main"]

    log = con.execute("select log from builds where branch_id=? limit 1", (main_id,)).fetchone()[0]
    con.execute("delete from builds")

    def build(branch, commit, msg, author, trigger, at):
        ts = (at - ROME).isoformat(sep=" ") + ".000000"
        con.execute("insert into builds (branch_id, \"commit\", message, author, trigger, status, log, created_at, started_at, "
                    "finished_at) values (?,?,?,?,?,'success',?,?,?,?)", (ids[branch], commit, msg, author, trigger, log, ts, ts, ts))
    D = datetime
    build("main", "5d0c1be", "fix: VAT rounding on invoices", "giulia", "push", D(2026, 12, 21, 9, 12))
    build("main", "b7e24f0", "feat: stock report by lot", "marco", "push", D(2026, 12, 23, 15, 41))
    build("staging", "8c41d9a", "feat: delivery rates by product category", "marco", "push", D(2026, 12, 28, 9, 5))
    build("feature/delivery-rates", "8c41d9a", "feat: delivery rates by product category", "marco", "push", D(2026, 12, 24, 11, 20))
    build("main", "8c41d9a", "feat: delivery rates by product category", "marco", "push", D(2026, 12, 28, 10, 30))
    con.executemany("insert into metric_samples (ts, target, grp, cpu, mem, mem_limit, req, err, bad, timed, ms_sum, ms_max) "
                    "values (?,?,?,?,?,?,?,?,?,?,?,?)", samples(f"b:{main_id}"))
    con.commit()

    call("POST", "/users", {"username": USER, "password": PASS, "role": "admin", "github_login": "demo-gh"})
    con.execute("delete from audit_events")
    con.commit()
    con.close()
    token = call("POST", "/auth/login", {"username": USER, "password": PASS, "code": ""})["token"]
    (WORK / "ep22_demo.json").write_text(json.dumps({"token": token, "project": p["id"], "main": main_id,
                                                     "db": str(DB_FILE), "branches": ids}), encoding="utf-8")
    print("ready:", p["id"], ids)


if __name__ == "__main__":
    main()
