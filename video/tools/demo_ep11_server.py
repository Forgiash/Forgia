#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Local demo server for Episode 11 (API and automation).

Runs the REAL Forgia backend in simulated mode. For the recording only, in this process:
- build log lines (written in Italian by the backend) are translated into English (from Episode 8);
- a few simulated steps take a little longer, so the log streamed by the WebSocket can be seen line by line;
- the shell WebSocket returns English, realistic output for a few demo commands (odoo --version, psql, ls).
"""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
REPO = r"C:\odoo\forgia\Forgia-repo"
sys.path.insert(0, REPO)
sys.path.insert(0, str(TOOLS))
os.environ.setdefault("FORGIA_RUNTIME", "fake")
os.environ.setdefault("FORGIA_API_TOKEN", "f3a9c2e7b1d84f60a5c9e2d7b4f1a6c3")
os.environ.setdefault("FORGIA_DATA_DIR", r"C:\odoo\forgia\video\_work\fake-data")
os.environ.setdefault("FORGIA_CERT_RESOLVER", "")

from app import runtime  # noqa: E402
import demo_ep08_server as ep08  # noqa: E402

to_en = ep08.to_en


def install_patch() -> None:
    ep08.install_patch()
    rt = runtime.get_runtime()
    rt.delay = 0.50  # seconds between the simulated Odoo log lines: the WebSocket streams them one by one
    # a little slower than Episode 8, so the log streamed by the WebSocket stays live for a few seconds
    for method, extra in (("ensure_network", 0.8), ("stop", 0.5), ("start_service", 1.0)):
        orig = getattr(rt, method)

        def make(fn, wait):
            def wrapper(*args, **kwargs):  # type: ignore[no-untyped-def]
                time.sleep(wait)
                return fn(*args, **kwargs)
            return wrapper

        setattr(rt, method, make(orig, extra))
    orig_exec = rt.exec

    def exec_en(name: str, cmd: str, env: dict | None = None) -> tuple[int, str]:
        code, out = orig_exec(name, cmd, env)
        c = (cmd or "").strip()
        if c == "odoo --version":
            return 0, "Odoo Server 19.0\n"
        if "res_users" in c:
            return 0, "4\n"
        if c in ("ls", "ls /mnt/extra-addons"):
            return 0, "acme_invoicing\n"
        if c == "pwd":
            return 0, "/mnt/extra-addons\n"
        return code, out.replace("(simulato)", "(simulated)")

    rt.exec = exec_en  # type: ignore[method-assign]


if __name__ == "__main__":
    install_patch()
    print("[ep11] demo server ready: English build logs, slow log lines, English shell replies", flush=True)
    import uvicorn
    from app.main import app
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
