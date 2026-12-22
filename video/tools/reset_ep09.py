#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Reset demo data for Episode 9 (JupyterLab editor and manual assistant).

Creates the project acme-erp (Odoo 19.0 Community) with main (production) and feature/invoicing
(development), writes the demo addon and the notebook into the branch checkout (for the local
JupyterLab), configures the manual assistant (OpenRouter, demo key, default model), rewrites the
build logs in English, creates the admin user demo and writes the session token + ids to
_work/ep09_demo.json. Run it AFTER starting tools/demo_ep09_server.py and do not restart the
server before recording.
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
os_repo = r"C:\odoo\forgia\Forgia-repo"
sys.path.insert(0, os_repo)
from demo_ep09_server import to_en  # noqa: E402
import ep09_ide_files as F  # noqa: E402

BASE = "http://127.0.0.1:8000/api"
ADMIN_TOKEN = "f3a9c2e7b1d84f60a5c9e2d7b4f1a6c3"
VIDEO_ROOT = TOOLS.parent
DATA_DIR = Path(r"C:\odoo\forgia\video\_work\fake-data")
DB_FILE = VIDEO_ROOT / "forgia.db"   # the demo server runs from the video folder
DEMO_USER = "demo"
DEMO_PASS = "ForgiaDemo2026!"
BRANCH = "feature/invoicing"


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


def wait_branches(pid, names, timeout=40):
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


def checkout_dir(branch: str) -> Path:
    import hashlib
    import re
    slug = re.sub(r"[^a-z0-9-]+", "-", branch.lower()).strip("-")[:30]
    short = hashlib.sha1(branch.encode()).hexdigest()[:6]
    return DATA_DIR / "src" / "acme-erp" / f"{slug}-{short}"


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
    wait_branches(pid, ["main", BRANCH])

    # the branch checkout: demo addon + notebook (for the local JupyterLab recording)
    src = checkout_dir(BRANCH)
    F.write_checkout(src)
    print("checkout files in", src, sorted(x.relative_to(src).as_posix() for x in src.rglob("*") if x.is_file()))

    # initial build logs: Italian from the backend -> English
    con = sqlite3.connect(DB_FILE)
    for bid, log in con.execute("select id, log from builds").fetchall():
        new_log = "\n".join(to_en(line) for line in (log or "").split("\n"))
        con.execute("update builds set log=? where id=?", (new_log, bid))
    con.commit()
    for row in con.execute("select b.id, br.name, b.trigger, b.message, b.status, length(b.log) from builds b "
                           "join branches br on br.id=b.branch_id order by b.id"):
        print("build", row)
    con.close()

    # manual assistant: OpenRouter with a demo key (keys are never shown, only the last 4 characters)
    asr = call("PUT", "/system/assistant", {
        "provider": "openrouter", "api_key": "sk-or-v1-4f9c2a7d8e1b3c6a9f0d2e5b7c8a1d3e",
        "model": "~anthropic/claude-sonnet-latest",
    })
    print("assistant:", {k: asr.get(k) for k in ("enabled", "provider", "model", "has_key", "key_hint")})

    demo = call("POST", "/users", {"username": DEMO_USER, "password": DEMO_PASS, "role": "admin",
                                   "github_login": "demo-gh"})
    print("user", demo["username"], demo["role"])

    # clean audit then sign in as demo
    con = sqlite3.connect(DB_FILE)
    con.execute("delete from audit_events")
    con.commit()
    con.close()
    tok = call("POST", "/auth/login", {"username": DEMO_USER, "password": DEMO_PASS, "code": ""})
    token = tok.get("token") if isinstance(tok, dict) else tok
    if not token:
        raise SystemExit(f"no token in login response: {tok}")
    work = VIDEO_ROOT / "_work"
    (work / "ep09_session_token.txt").write_text(token, encoding="utf-8")
    proj = call("GET", f"/projects/{pid}")
    info = {
        "pid": pid, "main": main_id,
        "branches": {b["name"]: b["id"] for b in proj["branches"]},
        "stages": {b["name"]: b["stage"] for b in proj["branches"]},
        "ide_root": str(src),
    }
    (work / "ep09_demo.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    print("demo info:", info)
    print("session token written, len", len(token))


if __name__ == "__main__":
    main()
