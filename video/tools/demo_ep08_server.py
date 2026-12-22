#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Local demo server for Episode 8 (Staging, branches and promotion to production).

Runs the REAL Forgia backend in simulated mode. For the recording only, in this process:
- build log lines (written in Italian by the backend) are translated into English;
- a few simulated steps take a little longer, so the builds can be seen Running and then Succeeded.
"""
from __future__ import annotations

import os
import re
import sys
import time
import types
from pathlib import Path

REPO = r"C:\odoo\forgia\Forgia-repo"
sys.path.insert(0, REPO)
os.environ.setdefault("FORGIA_RUNTIME", "fake")
os.environ.setdefault("FORGIA_API_TOKEN", "f3a9c2e7b1d84f60a5c9e2d7b4f1a6c3")
os.environ.setdefault("FORGIA_DATA_DIR", r"C:\odoo\forgia\video\_work\fake-data")
os.environ.setdefault("FORGIA_CERT_RESOLVER", "")

from app import builder, gitops, runtime  # noqa: E402
from app.config import settings  # noqa: E402

RULES: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"^Progetto (.+) · branch (.+) \(([a-z]+)\) · Odoo (.+)$"), r"Project \1 · branch \2 (\3) · Odoo \4"),
    (re.compile(r"^Progetto (.+) · branch (.+) \(([a-z]+)\) · riavvio sul server promosso$"),
     r"Project \1 · branch \2 (\3) · restart on the promoted server"),
    (re.compile(r"^\(simulato\) checkout (.+)$"), r"(simulated) checkout \1"),
    (re.compile(r"^Moduli nel repository: nessuno$"), "Modules in the repository: none"),
    (re.compile(r"^Moduli nel repository: (.+)$"), r"Modules in the repository: \1"),
    (re.compile(r"^Email in uscita catturate dal mail catcher \(nessuna arriva ai destinatari\): scheda Email$"),
     "Outgoing emails captured by the mail catcher (none reach the recipients): Email tab"),
    (re.compile(r"^Sviluppo: nuovo database con dati dimostrativi$"), "Development: new database with demo data"),
    (re.compile(r"^Sviluppo: database mantenuto tra le build, aggiorno i moduli$"),
     "Development: database kept between builds, updating the modules"),
    (re.compile(r"^Test disattivati nel progetto$"), "Tests disabled in the project"),
    (re.compile(r"^Staging: copia del database di produzione \((.+)\)$"),
     r"Staging: copy of the production database (\1)"),
    (re.compile(r"^Sviluppo: copia del database di produzione \((.+)\)$"),
     r"Development: copy of the production database (\1)"),
    (re.compile(r"^Produzione: creazione del database$"), "Production: creating the database"),
    (re.compile(r"^Servizio avviato: (.+)$"), r"Service started: \1"),
    (re.compile(r"^Backup pre-deploy: dump di (.+)$"), r"Pre-deploy backup: dump of \1"),
    (re.compile(r"^Backup completato$"), "Backup completed"),
    (re.compile(r"^Build terminata: (\w+)$"), r"Build finished: \1"),
]


def _tr_body(body: str) -> str:
    for pat, rep in RULES:
        if pat.match(body):
            body = pat.sub(rep, body)
            break
    return re.sub(r"^(Project .+ · Odoo \S+) community$", r"\1 Community", body)


def to_en(line: str) -> str:
    """Translate one Italian build-log line into English (lines already in English stay as they are)."""
    m = re.match(r"^(\d\d:\d\d:\d\d )(.*)$", line)
    if m:
        return m.group(1) + _tr_body(m.group(2))
    return _tr_body(line)


def install_patch() -> None:
    orig_write = builder.BuildLog.write

    def write(self, line: str) -> None:  # type: ignore[no-untyped-def]
        orig_write(self, to_en(line))

    builder.BuildLog.write = write  # type: ignore[method-assign]

    # in simulated mode the commit author is "simulato": show it as the demo user who pushes
    orig_checkout = gitops.checkout

    async def checkout(p, branch, dest, commit, log):  # type: ignore[no-untyped-def]
        sha, author, subject = await orig_checkout(p, branch, dest, commit, log)
        if author == "simulato":
            author = "demo"
        return sha, author, subject

    gitops.checkout = checkout  # type: ignore[assignment]

    rt = runtime.get_runtime()

    def slow(method: str, seconds: float) -> None:
        orig = getattr(rt, method)

        def wrapper(*args, **kwargs):  # type: ignore[no-untyped-def]
            time.sleep(seconds)
            return orig(*args, **kwargs)

        setattr(rt, method, wrapper)

    slow("ensure_network", 0.5)
    slow("stop", 0.3)
    slow("start_service", 0.7)

    def fake_dump(self, db: str, rel_file: str) -> None:  # a realistic-size (simulated) database dump
        time.sleep(0.7)
        path = Path(settings.data_dir) / "backups" / rel_file
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"FAKEDUMP " + db.encode() + b"\0" * (12 * 1024 * 1024))

    rt.dump_db = types.MethodType(fake_dump, rt)
    rt.delay = 0.18  # seconds between the simulated Odoo log lines of a one-shot task


if __name__ == "__main__":
    install_patch()
    print("[ep08] demo server ready: English build logs, slowed simulated steps", flush=True)
    import uvicorn
    from app.main import app
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
