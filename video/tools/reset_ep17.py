#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Reset demo data for Episode 17 (From Odoo.sh to Forgia: code, database and files).

Empties the console (no projects), clears the uploads folder of the simulated server, writes a
realistic Odoo.sh backup zip (dump.sql + a filestore/ folder, ~22 MB) to _work/ep17_upload so the
recorder can choose it in the Import from Odoo.sh dialog, clears the audit log, creates the admin
user demo, signs in and writes _work/ep17_session_token.txt and _work/ep17_demo.json.
Run it AFTER starting tools/demo_ep17_server.py and do not restart the server before recording.
"""
import json
import sqlite3
import sys
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
from demo_ep17_server import to_en_ep17  # noqa: E402

BASE = "http://127.0.0.1:8000/api"
ADMIN_TOKEN = "f3a9c2e7b1d84f60a5c9e2d7b4f1a6c3"
VIDEO_ROOT = TOOLS.parent
DATA_DIR = VIDEO_ROOT / "_work" / "fake-data"
DB_FILE = VIDEO_ROOT / "forgia.db"   # the demo server runs from the video folder
DEMO_USER = "demo"
DEMO_PASS = "ForgiaDemo2026!"
ZIP_NAME = "acme-erp-odoo-sh-20261222.zip"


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


def make_zip(path: Path) -> None:
    """A zip shaped like the one Odoo.sh exports: dump.sql + filestore/ files (dummy content)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_STORED) as z:
        sql = ["-- Odoo.sh backup (demo)\n"] + [f"-- table {i}\n" for i in range(600)]
        z.writestr("dump.sql", "".join(sql))
        size = 3600 * 1024
        for i in range(6):
            name = f"filestore/acme/2026/12/{i:02d}/attachment_{i:05d}"
            pattern = f"demo-filestore-{i}-".encode()
            z.writestr(name, (pattern * (size // len(pattern) + 1))[:size])
    print("zip:", path.name, f"{path.stat().st_size / 1024 ** 2:.1f} MB")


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

    # no uploads left on the simulated server
    imports = DATA_DIR / "backups" / "imports"
    if imports.exists():
        for f in imports.iterdir():
            if f.is_file():
                f.unlink()
    make_zip(VIDEO_ROOT / "_work" / "ep17_upload" / ZIP_NAME)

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
    (work / "ep17_session_token.txt").write_text(token, encoding="utf-8")
    info = {"api_token": ADMIN_TOKEN, "zip": str(VIDEO_ROOT / "_work" / "ep17_upload" / ZIP_NAME)}
    (work / "ep17_demo.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    print("projects:", len(call("GET", "/projects")), "| demo info:", info)
    print("session token written, len", len(token))


if __name__ == "__main__":
    main()
