#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Synthesize the English voice-over for Episode 1, sentence by sentence.

Writes MP3s to _work/vo/ and timings.json (sentence durations in seconds),
used by record_ep01.mjs to time the screen actions and by assemble_ep01.py.
"""
from __future__ import annotations

import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts

VIDEO_ROOT = Path(__file__).resolve().parent.parent
OUT = VIDEO_ROOT / "_work" / "vo"
VOICE = "en-US-BrianNeural"
RATE = "+3%"

SCENES: dict[str, list[str]] = {
    "title": [
        "In this video we install Forgia on a Linux VPS in four commands.",
        "Forgia is open source and free: it gives you production, staging and development for Odoo, on your own server.",
    ],
    "site_need": [
        "You need a Linux server with Docker and at least four gigabytes of RAM, with ports twenty-two, eighty and four hundred forty-three open.",
        "A domain is optional: without one, the installer uses sslip.io and still gives you a valid HTTPS certificate.",
        "And you need the Forgia archive, from the GitHub repository.",
    ],
    "site_commands": [
        "On the Installation page, copy the four commands.",
        "Copy the archive to the server with scp. Connect with ssh. Extract the archive and enter the backend folder.",
        "Then run install-vps.sh with your email address: Let's Encrypt uses it for the HTTPS certificate.",
    ],
    "site_domain": [
        "If you have your own domain, first create a wildcard DNS record pointing to the server, and pass the domain as the second argument.",
        "Without a domain, Forgia answers on an sslip.io address, with a valid certificate.",
    ],
    "console_login": [
        "The installer does the rest: it installs Docker, starts the console, PostgreSQL and Traefik, and prints the console address and your admin token.",
        "Open the console, choose the emergency token, paste the token and sign in.",
    ],
    "console_project": [
        "This is your console: each project shows the production status, the Odoo version, the GitHub repository and its branches.",
        "Open the project to find production, staging and development on the left, and build, backup, monitoring and shell tools on the right.",
        "In the next video, we create a project and deploy it from GitHub.",
    ],
    "end": [
        "Forgia is open source and free. The code is on GitHub, and the full guide and manual are at forgiash dot com.",
        "Subscribe, and see you in the next video.",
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
            print(f"{scene}_{i}: {d:5.2f}s  {s[:70]}")
        timings["scenes"][scene] = {"sentences": items, "total": round(sum(x["dur"] for x in items), 3)}
    (OUT / "timings.json").write_text(json.dumps(timings, ensure_ascii=False, indent=1), encoding="utf-8")
    grand = sum(v["total"] for v in timings["scenes"].values())
    print("total speech: %.1fs" % grand)
    print("written", OUT / "timings.json")


if __name__ == "__main__":
    main()
