#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Synthesize the English voice-over for Episode 20 (Working as a team: SSH keys, roles, email alerts)."""
from __future__ import annotations

import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts

VIDEO_ROOT = Path(__file__).resolve().parent.parent
OUT = VIDEO_ROOT / "_work" / "vo_ep20"
VOICE = "en-US-BrianNeural"
RATE = "+3%"

SCENES: dict[str, list[str]] = {
    "title": [
        "In this episode: working as a team. SSH keys for every collaborator, roles per person, and email alerts when a build or a backup fails.",
        "Everyone signs in with their own account, and sees only what their role allows.",
    ],
    "ssh": [
        "On demo's account, open Your account from your name at the top, and find SSH keys.",
        "Import from GitHub takes your GitHub keys, or paste a public key, give it a name and press Add key.",
        "The console shows the fingerprint, when it was added and when it was last used; Remove disables it at once.",
        "In the branch's Shell tab, SSH access gives you the command to copy: a real shell in the container, from your PC, with odoo-shell, psql and the Odoo commands ready.",
    ],
    "roles": [
        "In the Collaborators tab you choose a person, choose the role, and add them to the project.",
        "Admin does everything: settings, backups, collaborators and deploy to production.",
        "Tester works on development and staging, Developer only on development; production is off limits for both.",
        "Sign in as marco, a Developer: on a development branch he can rebuild, open the shell and read the logs, but Backup, Project and Collaborators are gone.",
        "On staging and production he only sees Build and Build log: forbidden buttons are hidden, and the API refuses them anyway.",
    ],
    "alerts": [
        "When something fails and nobody is watching the console? In System, Notifications, Forgia emails you for failed builds, backups, off-site copies and Odoo updates.",
        "Tick Send email notifications, type the recipients, choose the language and when to write: production only, production and staging, or every branch.",
        "Then the SMTP server and the sender: press Save and send a test email.",
        "The same alert for the same branch arrives at most once every six hours; failed builds always arrive.",
        "SSH keys, roles and email alerts: now the whole team can work on Forgia, and you know when something breaks.",
    ],
    "end": [
        "Keys, roles and alerts: the whole team works together, safely.",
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
            print(f"{scene}_{i}: {d:5.2f}s  {s[:78]}")
        timings["scenes"][scene] = {"sentences": items, "total": round(sum(x["dur"] for x in items), 3)}
    (OUT / "timings.json").write_text(json.dumps(timings, ensure_ascii=False, indent=1), encoding="utf-8")
    grand = sum(v["total"] for v in timings["scenes"].values())
    print("total speech: %.1fs" % grand)
    for name, v in timings["scenes"].items():
        print(" ", name, len(v["sentences"]), "sentences,", v["total"], "s")
    print("written", OUT / "timings.json")


if __name__ == "__main__":
    main()
