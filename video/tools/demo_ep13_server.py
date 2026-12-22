#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Local demo server for Episode 13 (Custom domains and HTTPS).

Runs the REAL Forgia backend in simulated mode. For the recording only, in this process:
- build log lines (written in Italian by the backend) are translated into English (from Episode 8);
- the installation is presented with the Let's Encrypt resolver (FORGIA_CERT_RESOLVER=le) on HTTP port 80,
  as a public VPS would be;
- DNS resolution for the demo domains is simulated: www.acme-erp.test points to this server,
  shop.acme-erp.test to another server, erp.acme-erp.test does not exist yet, and the branch address
  acme-erp.forgia.localhost resolves to the server IP 203.0.113.10.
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

from app import api as api_mod  # noqa: E402
from app.config import settings  # noqa: E402
import demo_ep08_server as ep08  # noqa: E402

to_en = ep08.to_en

SERVER_IP = "203.0.113.10"
OTHER_IP = "198.51.100.77"
DNS = {
    "acme-erp.forgia.localhost": {SERVER_IP},
    "staging-invoicing.forgia.localhost": {SERVER_IP},
    "feature-invoicing.forgia.localhost": {SERVER_IP},
    "www.acme-erp.test": {SERVER_IP},
    "shop.acme-erp.test": {OTHER_IP},
    "erp.acme-erp.test": set(),
}


def fake_resolve(host: str) -> set[str]:
    return set(DNS.get((host or "").lower().rstrip("."), set()))


def install_patch() -> None:
    ep08.install_patch()
    settings.cert_resolver = "le"
    settings.http_port = "80"
    settings.public_port = ""
    api_mod._resolve = fake_resolve  # type: ignore[assignment]


if __name__ == "__main__":
    install_patch()
    print("[ep13] demo server ready: Let's Encrypt resolver, simulated DNS for the demo domains", flush=True)
    import uvicorn
    from app.main import app
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
