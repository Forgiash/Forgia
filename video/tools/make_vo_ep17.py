#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Synthesize the English voice-over for Episode 17 (From Odoo.sh to Forgia: code, database and files)."""
from __future__ import annotations

import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts

VIDEO_ROOT = Path(__file__).resolve().parent.parent
OUT = VIDEO_ROOT / "_work" / "vo_ep17"
VOICE = "en-US-BrianNeural"
RATE = "+3%"

SCENES: dict[str, list[str]] = {
    "title": [
        "In this episode: moving an Odoo instance from Odoo.sh to Forgia: code, database and files, into a new project.",
        "We'll create the project from GitHub, import the Odoo.sh zip, and check the data in a staging branch.",
    ],
    "project": [
        "Your Odoo.sh instance already lives in a GitHub repository: in Forgia, press New project and connect that repository.",
        "Choose a name, the Odoo version, Community or Enterprise, and the production branch, usually main.",
        "A GitHub token is enough for private code: Forgia builds production from your repository, with staging, backups and domains.",
    ],
    "branch": [
        "Before touching production, create a staging branch: it starts from a neutralized copy of the new production database.",
        "Then open System, and the Import from Odoo.sh tab.",
    ],
    "import": [
        "In Odoo.sh open Backups, pick a backup and press Download, choosing the testing option: you get a zip with the database and the attachments.",
        "Here press Upload a zip and import, select the file, and choose the target branch: staging, not production.",
        "Press Continue: the console sums up what will be replaced and asks for confirmation; the zip is deleted from the server after the import.",
        "The upload goes in 8 megabyte chunks, with a bar, speed and time left; if the connection drops, it resumes from where it got to.",
        "Then Forgia restores the dump, copies the attachments, neutralizes the database, updates the modules and starts the service; the log shows every step.",
    ],
    "check": [
        "When the build is green, open the branch: the database and files of your Odoo.sh instance are there, neutralized, so no email leaves.",
        "When the data is right, import the same zip into production and point your domain to Forgia: the move is done.",
    ],
    "end": [
        "Code, database and files: from Odoo.sh to Forgia, without starting over.",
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
