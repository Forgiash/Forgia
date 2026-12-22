#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Local demo server for Episode 10 — STANDBY side (role standby, port 8001).

Runs the REAL Forgia backend with FORGIA_ROLE=standby (only the standby's status page, app/standby.py).
For the recording only, in this process:
- Postgres answers as a standby in recovery streaming from the primary, and as promoted after the
  promotion is complete;
- the host script that starts the promotion is simulated: the promotion log (in English) and the
  state file are written step by step, so the console shows the progress and the final message.
"""
from __future__ import annotations

import os
import sys
import threading
import time
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
REPO = r"C:\odoo\forgia\Forgia-repo"
sys.path.insert(0, REPO)
os.environ.setdefault("FORGIA_RUNTIME", "fake")
os.environ["FORGIA_ROLE"] = "standby"
os.environ.setdefault("FORGIA_API_TOKEN", "f3a9c2e7b1d84f60a5c9e2d7b4f1a6c3")
os.environ.setdefault("FORGIA_DATA_DIR", r"C:\odoo\forgia\video\_work\fake-data")
os.environ.setdefault("FORGIA_STANDBY_DIR", r"C:\odoo\forgia\video\_work\ep10_standby")
os.environ.setdefault("FORGIA_CERT_RESOLVER", "")

from app import runtime, standby  # noqa: E402
from app.config import settings  # noqa: E402

PROMOTE_LOG: list[tuple[float, str]] = [
    (0.4, "1/6 Stopping the automatic copy from the primary"),
    (1.0, "2/6 Last file copy, if the primary still answers"),
    (1.6, "Copy of the Forgia folder (/srv/forgia)..."),
    (2.2, "Copy of the console's database..."),
    (2.8, "Copy of the instances' attachments..."),
    (3.5, "Copy completed in 41s (3 volumes)"),
    (4.2, "3/6 Isolating the old primary"),
    (4.9, "Instances and console of the old primary stopped: it no longer writes anything"),
    (5.6, "4/6 Postgres becomes the primary database"),
    (6.3, "Postgres accepts writes. Last transaction received from the primary: 2026-12-22 13:41:07 UTC"),
    (7.1, "5/6 Forgia configuration"),
    (7.8, "Domain: forgia.localhost (stays the same: move the DNS record to 80.211.10.20)"),
    (8.6, "6/6 Starting the full Forgia"),
    (9.4, "Waiting for the console on https://console.forgia.localhost..."),
    (10.4, "Standby promoted: this is now the primary server"),
    (10.8, "Console: https://console.forgia.localhost"),
    (11.2, "The instances restart one by one (production first): you will see them in the console, failover builds."),
    (11.6, "Now move the DNS record (*.forgia.localhost and forgia.localhost) to the IP 80.211.10.20."),
]
PROMOTE_DONE = 12.0


def run_promotion(d: Path, log: Path) -> None:
    t0 = time.time()
    with log.open("a", encoding="utf-8") as f:
        for at, line in PROMOTE_LOG[2:]:
            delay = at - (time.time() - t0)
            if delay > 0:
                time.sleep(delay)
            f.write(line + "\n")
            f.flush()
        delay = PROMOTE_DONE - (time.time() - t0)
        if delay > 0:
            time.sleep(delay)
        (d / "promozione").write_text("fatta\n", encoding="utf-8")


def install_patch() -> None:
    rt = runtime.get_runtime()
    orig_host = rt.host_script
    orig_pg = rt.pg_admin

    def host_script(script: str, args: list[str], on_line) -> int:
        if "FORGIA_STANDBY promote" in script:
            d = Path(settings.standby_dir)
            d.mkdir(parents=True, exist_ok=True)
            (d / "promozione").write_text("in corso\n", encoding="utf-8")
            log = d / "promuovi.log"
            log.write_text(PROMOTE_LOG[0][1] + "\n" + PROMOTE_LOG[1][1] + "\n", encoding="utf-8")
            threading.Thread(target=run_promotion, args=(d, log), daemon=True).start()
            return 0
        return orig_host(script, args, on_line)

    def pg_admin(sql: str) -> list[list[str]]:
        if "pg_is_in_recovery" in sql:
            d = Path(settings.standby_dir)
            try:
                done = (d / "promozione").read_text(encoding="utf-8").strip() == "fatta"
            except OSError:
                done = False
            now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            if done:
                return [["f", "", now, "-1", "0"]]
            return [["t", "streaming", now, "0", "0"]]
        return orig_pg(sql)

    rt.host_script = host_script  # type: ignore[method-assign]
    rt.pg_admin = pg_admin  # type: ignore[method-assign]


if __name__ == "__main__":
    install_patch()
    print("[ep10] standby demo server ready: role standby, simulated promotion", flush=True)
    import uvicorn
    from app.main import app
    uvicorn.run(app, host="127.0.0.1", port=8001, log_level="info")
