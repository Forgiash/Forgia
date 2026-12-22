#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Synthesize the English voice-over for Episode 14 (Forgia on a NAS / Docker Compose)."""
from __future__ import annotations

import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts

VIDEO_ROOT = Path(__file__).resolve().parent.parent
OUT = VIDEO_ROOT / "_work" / "vo_ep14"
VOICE = "en-US-BrianNeural"
RATE = "+3%"

SCENES: dict[str, list[str]] = {
    "title": [
        "In this episode: Forgia on a NAS, or on a server with Docker.",
        "Requirements, ports, volumes and Docker Compose.",
    ],
    "requirements": [
        "Forgia needs x86_64 or 64-bit ARM, Docker with Compose, and 4 GB of RAM for a few instances.",
        "On a NAS, DSM keeps ports 80 and 443: Forgia uses 8000 for the console, 8080 for Odoo, 2222 for SSH.",
    ],
    "install": [
        "On Synology, install Container Manager, enable SSH, upload forgia.tar.gz, run install-nas.sh as root.",
        "The script checks the system, writes .env with random token and password, and starts docker-compose.nas.yml.",
        "It prints the console address and token; instances answer on the dashed NAS IP dot sslip.io, port 8080.",
    ],
    "services": [
        "In .env: dashed IP domain, no HTTPS, ports 8000 and 8080, data folder, SQLite, and no production workers.",
        "Postgres, Mailpit and instances keep data in Docker volumes; the data folder holds the platform database, backups and sources.",
    ],
    "compose": [
        "On a server with Docker: wildcard DNS record, copy .env.example to .env, and set token, domain, passwords and ACME email.",
        "Run docker compose up for HTTPS on 80/443, or add docker-compose.local.yml: console on 8000, instances on project.forgia.localhost.",
    ],
    "console": [
        "In the console, System, Status shows Traefik, Postgres, the API, Mailpit and the instances.",
        "At home GitHub cannot reach the NAS: press Rebuild after a push; for sslip.io add a router DNS exception, and open ports 8000 and 8080.",
    ],
    "end": [
        "Next: advanced backups with S3 and SFTP, retention and a restore test.",
        "Forgia is open source and free: the code is on GitHub at Forgiash/Forgia, and the guide is at forgiash.com.",
    ],
}


def duration(path: Path) -> float:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(r.stdout.strip())


async def synth(text: str, out: Path):
    for attempt in range(3):
        try:
            comm = edge_tts.Communicate(text, VOICE, rate=RATE)
            await comm.save(str(out))
            if out.exists() and out.stat().st_size > 1500:
                return
        except Exception as e:  # network hiccup
            print("retry", attempt, e)
            await asyncio.sleep(1.5)
    raise SystemExit(f"TTS failed: {text[:60]}")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    timings = {"voice": VOICE, "rate": RATE, "scenes": {}}
    for scene, sentences in SCENES.items():
        items = []
        for i, s in enumerate(sentences, 1):
            mp3 = OUT / f"{scene}_{i}.mp3"
            asyncio.run(synth(s, mp3))
            d = duration(mp3)
            items.append({"file": mp3.name, "text": s, "dur": round(d, 3)})
            print(f"{scene}_{i}: {d:5.2f}s  {s[:72]}")
        timings["scenes"][scene] = {"sentences": items, "total": round(sum(x["dur"] for x in items), 3)}
    (OUT / "timings.json").write_text(json.dumps(timings, ensure_ascii=False, indent=1), encoding="utf-8")
    grand = sum(v["total"] for v in timings["scenes"].values())
    print("total speech: %.1fs" % grand)
    for name, v in timings["scenes"].items():
        print(" ", name, len(v["sentences"]), "sentences,", v["total"], "s")
    print("written", OUT / "timings.json")


if __name__ == "__main__":
    main()
