#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Local demo server for Episode 14 (Forgia on a NAS / Docker Compose).

Runs the REAL Forgia backend in simulated mode, configured like the NAS install:
- base domain <dashed-ip>.sslip.io (192-168-1-10.sslip.io for the NAS 192.168.1.10),
- plain HTTP, public port 8080 (Odoo instances), console on port 8000,
- production workers 0 to save memory on a 4 GB NAS.
Build log lines (written in Italian by the backend) are translated into English (from Episode 8).
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
REPO = r"C:\odoo\forgia\Forgia-repo"
sys.path.insert(0, REPO)
sys.path.insert(0, str(TOOLS))
os.environ.setdefault("FORGIA_RUNTIME", "fake")
os.environ.setdefault("FORGIA_API_TOKEN", "f3a9c2e7b1d84f60a5c9e2d7b4f1a6c3")
os.environ.setdefault("FORGIA_DATA_DIR", r"C:\odoo\forgia\video\_work\fake-data")
os.environ.setdefault("FORGIA_CERT_RESOLVER", "")
os.environ.setdefault("FORGIA_BASE_DOMAIN", "192-168-1-10.sslip.io")
os.environ.setdefault("FORGIA_PUBLIC_PORT", "8080")
os.environ.setdefault("FORGIA_PROD_WORKERS", "0")

from app import runtime  # noqa: E402
import demo_ep08_server as ep08  # noqa: E402

to_en = ep08.to_en


def install_patch() -> None:
    ep08.install_patch()
    # the NAS compose file also starts the mail catcher container
    runtime.get_runtime().containers.setdefault("forgia-mailpit", "running")


if __name__ == "__main__":
    install_patch()
    print("[ep14] demo server ready: NAS configuration (sslip.io, plain HTTP, port 8080, workers 0)", flush=True)
    import uvicorn
    from app.main import app
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
