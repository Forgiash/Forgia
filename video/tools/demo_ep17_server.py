#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Local demo server for Episode 17 (From Odoo.sh to Forgia: code, database and files).

Runs the REAL Forgia backend in simulated mode. For the recording only, in this process:
- build log lines (written in Italian by the backend) are translated into English (from Episode 8),
  plus the import-from-Odoo.sh lines;
- the simulated Odoo.sh import task prints a realistic sequence (contents, free space, database
  loading 10%..100%, users, attachments 10%..100%, import completed) with short pauses;
- each 8 MB upload chunk takes ~0.75 s and the zip check ~0.6 s, so the progress bar is visible.
"""
from __future__ import annotations

import asyncio
import os
import re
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

from app import builder, runtime  # noqa: E402
import demo_ep08_server as ep08  # noqa: E402

to_en = ep08.to_en

EXTRA = [
    (r"^Importazione da Odoo\.sh: (.+)$", r"Import from Odoo.sh: \1"),
    (r"^Database e file dell'istanza rimossi$", "Database and files of the instance removed"),
    (r"^Neutralizzazione: la produzione su Odoo\.sh e' ancora attiva, questa copia non deve mandare email ne' eseguire azioni pianificate o pagamenti$",
     "Neutralization: the production on Odoo.sh is still active, this copy must not send emails or run scheduled actions or payments"),
    (r"^File (.+) eliminato per liberare spazio$", r"File \1 deleted to free space"),
]

IMPORT_LINES: list[tuple[str, float]] = [
    ("Contents: database 3.2 GB (SQL), attachments 1.4 GB in 4,812 files", 0.15),
    ("Free space on the disk: 318.0 GB, about 7.6 GB needed", 0.55),
    ("Loading the database...", 0.2),
    *[(f"  database: {p}%", 0.10) for p in range(10, 101, 10)],
    ("Database loaded: 3 users", 0.55),
    ("Copying attachments...", 0.2),
    *[(f"  file: {p}%", 0.09) for p in range(10, 101, 10)],
    ("Import completed", 0.35),
]


def to_en_ep17(line: str) -> str:
    out = to_en(line)
    for pat, rep in EXTRA:
        if re.match(pat, out):
            return re.sub(pat, rep, out)
    # the neutralisation command line is printed by the runtime as is; nothing else to do
    return out


def install_patch() -> None:
    ep08.install_patch()
    orig_write = builder.BuildLog.write

    def write(self, line: str) -> None:  # type: ignore[no-untyped-def]
        orig_write(self, to_en_ep17(line))

    builder.BuildLog.write = write  # type: ignore[method-assign]

    rt = runtime.get_runtime()
    orig_task = rt.run_task

    def run_task(name, image, command, env, volumes, on_line, user=None, timeout=None):  # type: ignore[no-untyped-def]
        if isinstance(command, list) and command[:2] == ["python3", "-c"] and len(command) == 5:
            rt.calls.append(("task", image, command))
            rt.dbs.add(command[4])
            for line, pause in IMPORT_LINES:
                time.sleep(pause)
                on_line(line)
            return 0
        return orig_task(name, image, command, env, volumes, on_line, user=user, timeout=timeout)

    rt.run_task = run_task  # type: ignore[method-assign]

    # Slow down the upload chunk endpoint and the zip check, for a visible progress bar.
    # The app copies the API routes into app.router.routes, so patch the routes there.
    import inspect
    from app.main import app as forgia_app

    def wrap_endpoint(route, delay: float) -> None:  # type: ignore[no-untyped-def]
        orig = route.dependant.call
        if inspect.iscoroutinefunction(orig):
            async def wrapper(*args, **kwargs):  # type: ignore[no-untyped-def]
                await asyncio.sleep(delay)
                return await orig(*args, **kwargs)
        else:
            def wrapper(*args, **kwargs):  # type: ignore[no-untyped-def]
                time.sleep(delay)
                return orig(*args, **kwargs)
        route.dependant.call = wrapper

    patched = []
    for route in forgia_app.router.routes:
        path = getattr(route, "path", "")
        methods = getattr(route, "methods", set()) or set()
        if path.endswith("/imports/upload/{uid}") and "PUT" in methods:
            wrap_endpoint(route, 0.75)
            patched.append("chunk")
        elif path.endswith("/imports/upload/{uid}/finish") and "POST" in methods:
            wrap_endpoint(route, 0.6)
            patched.append("finish")
    print("[ep17] endpoints slowed:", patched, flush=True)


if __name__ == "__main__":
    install_patch()
    print("[ep17] demo server ready: English import logs, slow upload chunks, realistic import task", flush=True)
    import uvicorn
    from app.main import app
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
