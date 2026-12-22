#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Local demo server for Episode 15 (Advanced backups: S3/SFTP, retention and restore test).

Runs the REAL Forgia backend in simulated mode. For the recording only, in this process:
- build log lines (written in Italian by the backend) are translated into English (from Episode 8),
  plus the restore/neutralization lines;
- off-site connection tests succeed (rclone is not installed here);
- the off-site copy of a backup is simulated: about a second per destination, success for both;
- a simulated database dump takes ~1.8 s and writes a 12 MB file, so the progress bar is visible;
- restoring a backup takes ~1.2 s.
"""
from __future__ import annotations

import asyncio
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

from app import backups, builder, runtime  # noqa: E402
from app.config import settings  # noqa: E402
import demo_ep08_server as ep08  # noqa: E402

to_en = ep08.to_en

EXTRA = [
    (r"^Ripristino del backup (.+)$", r"Restore of backup \1"),
    (r"^Neutralizzazione: archivio una copia dell'istanza prima di procedere$", "Neutralization: copy of the instance saved before starting"),
]


def to_en_ep15(line: str) -> str:
    out = to_en(line)
    for pat, rep in EXTRA:
        import re
        if re.match(pat, out):
            return re.sub(pat, rep, out)
    if "neutralizz" in out.lower():
        out = out.replace("Neutralizzazione", "Neutralization").replace("neutralizzata", "neutralized")
        out = out.replace("neutralizzato", "neutralized")
    return out


def install_patch() -> None:
    ep08.install_patch()
    orig_write = builder.BuildLog.write

    def write(self, line: str) -> None:  # type: ignore[no-untyped-def]
        orig_write(self, to_en_ep15(line))

    builder.BuildLog.write = write  # type: ignore[method-assign]

    async def fake_test(cfg: dict) -> tuple[bool, str]:
        await asyncio.sleep(0.6)
        if not cfg.get("type"):
            return False, "no destination configured"
        if cfg.get("type") == "sftp" and not cfg.get("host"):
            return False, "address missing"
        if cfg.get("type") == "s3" and not cfg.get("bucket"):
            return False, "bucket missing"
        return True, "Connection successful"

    backups.test_offsite = fake_test  # type: ignore[assignment]

    async def fake_send_one(cfg: dict, rel: str, out) -> tuple[str, str]:  # type: ignore[no-untyped-def]
        await asyncio.sleep(1.1)
        return "ok", ""

    backups._send_one = fake_send_one  # type: ignore[assignment]

    rt = runtime.get_runtime()

    def fake_dump_db(db: str, rel_file: str) -> None:
        time.sleep(1.8)
        path = Path(settings.data_dir) / "backups" / rel_file
        path.parent.mkdir(parents=True, exist_ok=True)
        body = b"FAKEDUMP " + db.encode() + b"\0" * (12 * 1024 * 1024)
        path.write_bytes(body)

    rt.dump_db = fake_dump_db  # type: ignore[method-assign]
    orig_restore = rt.restore_db

    def slow_restore(db: str, rel_file: str) -> None:
        time.sleep(1.2)
        orig_restore(db, rel_file)

    rt.restore_db = slow_restore  # type: ignore[method-assign]


if __name__ == "__main__":
    install_patch()
    print("[ep15] demo server ready: simulated off-site test and copy, visible backup progress", flush=True)
    import uvicorn
    from app.main import app
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
