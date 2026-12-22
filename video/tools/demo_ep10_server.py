#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Local demo server for Episode 10 (Standby server and promote) — PRIMARY side.

Runs the REAL Forgia backend in simulated mode. For the recording only, in this process:
- build log lines (written in Italian by the backend) are translated into English (from Episode 8);
- the installation of the standby on a second VPS is simulated: instead of opening an SSH session,
  the console writes the same steps and an English log, then saves the paired configuration and a
  file-copy status, so the Standby server tab shows replication streaming and the file copy done;
- Postgres replication answers as a streaming standby with a small lag and a reserved slot.
"""
from __future__ import annotations

import json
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

from app import runtime, standby  # noqa: E402
import demo_ep08_server as ep08  # noqa: E402

to_en = ep08.to_en


def _now_z() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


# (step, lines, seconds between lines) — about 10.5 s in total, like a small standby installation
INSTALL_STEPS: list[tuple[str, list[str], float]] = [
    ("connect", ["ssh root@80.211.10.20:22 ok"], 0.7),
    ("key", ["console SSH key added to root's authorized_keys"], 0.7),
    ("package", ["preparing forgia-backend.tar.gz"], 0.7),
    ("upload", ["uploaded to /root/forgia.tar.gz"], 0.6),
    ("install", [
        "1/7 System check",
        "Docker 27.5.1, docker compose plugin: ok",
        "This VPS: 80.211.10.20   Primary server: 80.211.10.10 (console.forgia.localhost)",
        "2/7 Standby SSH key",
        "New key created: it only works for the standby's commands on the primary",
        "3/7 Connection to the primary server",
        "Connected: the key works and can only do the standby's operations",
        "4/7 Configuration (the same as the primary)",
        "Domain: forgia.localhost   Internal network: 172.30.240.0/24",
        "5/7 First file copy (sources, attachments, backups): this may take a while",
        "Copy of the Forgia folder (/srv/forgia)...",
        "Copy of the console's database...",
        "Copy of the instances' attachments...",
        "Copy completed in 42s (3 volumes)",
        "6/7 Postgres replication",
        "Initial copy of the database from the primary (pg_basebackup)...",
        "7/7 Starting the standby",
    ], 0.34),
    ("done", ["Standby ready"], 0.4),
]


def fake_install_job(mode: str, ip: str, port: int, password, user_key, overwrite: bool) -> None:
    """Simulated installation/update of the standby: same steps and status files as the real job."""
    st_dir = standby.state_dir()
    st_dir.mkdir(parents=True, exist_ok=True)
    try:
        for step, lines, delay in INSTALL_STEPS:
            standby._iset(step=step)
            standby._ilog(f"== {step}")
            for line in lines:
                time.sleep(delay)
                standby._ilog(line)
        cfg = standby.config() or {}
        cfg.update({
            "standby_ip": ip,
            "paired_at": time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime()),
            "interval_min": int(cfg.get("interval_min") or 5),
            "console_ssh": {"ip": ip, "port": port},
            "repl_password": "8f3a" * 12,
            "public_key": "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIFakeStandbyKeyForDemo0000000000000000000 forgia-riserva",
        })
        standby._save(cfg)
        (st_dir / "console_key").write_text("-----BEGIN OPENSSH PRIVATE KEY-----\n(demo)\n-----END OPENSSH PRIVATE KEY-----\n")
        (st_dir / "console_key.pub").write_text(
            "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIFakeConsoleKeyForDemo0000000000000000000 forgia-console\n")
        (st_dir / "status.json").write_text(json.dumps({
            "at": _now_z(), "ok": True, "seconds": 42, "message": "", "volumes": 3,
            "standby_ip": ip, "in_recovery": True, "receiver": "streaming", "lag_s": 0.8,
            "disk_free": 38 * 2 ** 30, "disk_total": 80 * 2 ** 30,
        }), encoding="utf-8")
        standby._ilog("== done")
        standby._iset(state="ok", step="done")
    except Exception as e:  # noqa: BLE001
        standby._ilog(str(e)[:300])
        standby._iset(state="failed", error="unexpected")


def install_patch() -> None:
    ep08.install_patch()
    rt = runtime.get_runtime()
    rt.pg_answers = {
        "FROM pg_stat_replication": [["streaming", "1048576", "0.8"]],
        "FROM pg_replication_slots": [["t", "52428800", "reserved"]],
    }
    standby._install_job = fake_install_job  # type: ignore[assignment]


if __name__ == "__main__":
    install_patch()
    print("[ep10] primary demo server ready: simulated standby installation, streaming replication", flush=True)
    import uvicorn
    from app.main import app
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
