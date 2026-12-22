#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Local demo server for Episode 20 (Working as a team: SSH keys, roles, email alerts).

Runs the REAL Forgia backend in simulated mode. For the recording only, in this process:
- build log lines are translated into English (from Episode 8);
- Import from GitHub of the SSH keys returns a fixed demo key for the linked account demo-gh;
- the SMTP test email is accepted without a real mail server, so "Save and send a test email"
  answers "test email sent".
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

import demo_ep08_server as ep08  # noqa: E402

GH_KEY = ("ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAICi1TB6HL9t+7H68ct+YqeKex6Cc/CuBo7o4kg+m7mUB "
          "demo-gh@github")


def install_patch() -> None:
    ep08.install_patch()

    from app import notify, sshgate

    real_github_keys = sshgate.github_keys

    def github_keys(login: str) -> str:
        if login == "demo-gh":
            return GH_KEY + "\n"
        return real_github_keys(login)

    sshgate.github_keys = github_keys  # type: ignore[assignment]

    def smtp_send(cfg: dict, to: list[str], subject: str, body: str) -> None:  # noqa: ARG001
        # the test email is accepted here: no real message leaves the demo server
        return None

    notify._smtp_send = smtp_send  # type: ignore[assignment]


if __name__ == "__main__":
    install_patch()
    print("[ep20] demo server ready: English build logs, GitHub SSH import for demo-gh, SMTP test accepted", flush=True)
    import uvicorn
    from app.main import app
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
