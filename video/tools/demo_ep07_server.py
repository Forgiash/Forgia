#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Local demo server for Episode 7 (Themes, roles and audit log).

Runs the REAL Forgia backend in simulated mode and only adds demo answers for the "Open as" user
list (the shell script that lists Odoo users), so the dialog shows realistic users.
"""
from __future__ import annotations

import json
import os
import sys

REPO = r"C:\odoo\forgia\Forgia-repo"
sys.path.insert(0, REPO)
os.environ.setdefault("FORGIA_RUNTIME", "fake")
os.environ.setdefault("FORGIA_API_TOKEN", "f3a9c2e7b1d84f60a5c9e2d7b4f1a6c3")
os.environ.setdefault("FORGIA_DATA_DIR", r"C:\odoo\forgia\video\_work\fake-data")
os.environ.setdefault("FORGIA_CERT_RESOLVER", "")

from app import names, runtime  # noqa: E402

RT = runtime.get_runtime()
CNAME = names.container("acme-erp", "feature/report")
ODOO_USERS = "\n".join(
    "FORGIA_USER=" + json.dumps(u) for u in (
        {"login": "admin", "name": "Mitchell Admin", "portal": False, "admin": True},
        {"login": "marc.demo", "name": "Marc Demo", "portal": False, "admin": False},
        {"login": "giulia", "name": "Giulia Bianchi", "portal": False, "admin": False},
        {"login": "portal", "name": "Joel Willis", "portal": True, "admin": False},
    )
) + "\n"

_orig_exec = RT.exec


def fake_exec(self, name: str, cmd: str, env: dict | None = None):
    if "FORGIA_USER=" in cmd or "res.users" in cmd and "FORGIA_EOF" in cmd:
        self.calls.append(("exec", name, cmd, dict(env or {})))
        if self.status(name) != "running":
            return 1, "container not running\n"
        return 0, ODOO_USERS
    return _orig_exec(name, cmd, env)


if __name__ == "__main__":
    RT.exec = fake_exec.__get__(RT, type(RT))
    print("[ep07] demo server ready, users script patched", flush=True)
    import uvicorn
    from app.main import app
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
