#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Local demo server for Episode 21 (Updating Forgia safely: backup, update, checks).

Runs the REAL Forgia backend in simulated mode. For the recording only, build-log lines are
translated into English (from Episode 8) and the simulated runtime is slowed down a little.
The backup of production is the real one (the simulated runtime writes a dump file); the update
of Forgia itself is shown on an explanatory card and is not executed on the demo server.
"""
from __future__ import annotations

import os
import sys
import time
import types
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


def install_patch() -> None:
    ep08.install_patch()

    from app import runtime
    from app.config import settings

    rt = runtime.get_runtime()

    def slow_dump(self, db: str, rel_file: str) -> None:  # noqa: ARG001
        # a realistic-size dump written over about 6 seconds, so the progress bar can be seen moving
        path = Path(settings.data_dir) / "backups" / rel_file
        path.parent.mkdir(parents=True, exist_ok=True)
        total = 12 * 1024 * 1024 + 1024
        head = b"FAKEDUMP " + db.encode() + b"\0" * 64
        chunk = 384 * 1024
        with open(path, "wb") as f:
            f.write(head)
            f.flush()
            written = len(head)
            while written < total:
                n = min(chunk, total - written)
                f.write(b"\0" * n)
                f.flush()
                written += n
                time.sleep(0.17)

    rt.dump_db = types.MethodType(slow_dump, rt)


if __name__ == "__main__":
    install_patch()
    print("[ep21] demo server ready: English build logs, simulated runtime", flush=True)
    import uvicorn
    from app.main import app
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
