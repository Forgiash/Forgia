#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Synthesize the English voice-over for Episode 3 (Backups and restore).

Writes MP3s to _work/vo_ep03/ and timings.json (sentence durations in seconds).
"""
from __future__ import annotations

import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts

VIDEO_ROOT = Path(__file__).resolve().parent.parent
OUT = VIDEO_ROOT / "_work" / "vo_ep03"
VOICE = "en-US-BrianNeural"
RATE = "+3%"

SCENES: dict[str, list[str]] = {
    "title": [
        "In this episode: backups and restore on Forgia.",
        "Scheduled backups, off-site copies to your own storage, and a restore in a click.",
    ],
    "console": [
        "Every branch has its own backups. Open the Backup tab of the production branch: here are the backups already taken.",
        "Click Back up production now: Forgia takes a manual backup of the database and files and adds it to the list.",
        "Manual backups are never deleted automatically, and a pre-deploy backup is always taken before each production build. Automatic backups live in the Project tab: frequency, time and how many days to keep them.",
        "Here you can also add off-site copies: as many SFTP or S3 destinations as you like, even mixed.",
        "For an SFTP destination, enter a name, the address of your NAS or server, the user and the password: every backup is then copied there too.",
        "Press Save: from now on every backup is copied to all the active destinations; if one does not answer, the others still receive it.",
        "Now the restore. Go back to the Backup tab and press Restore here on a backup: Forgia replaces the database and files of the branch with those of the backup.",
        "Restores go to the branch you selected: outside production the database is neutralized. Press Confirm to start the restore.",
        "The restore is a build like any other: you can follow it in the Build tab and read the log, and the backup list is still there.",
        "Backups downloaded from Odoo.sh can be imported from System, Import from Odoo.sh, to bring your data here.",
    ],
    "end": [
        "In the next episode: Odoo updates and version migration.",
        "Forgia is open source and free: the code is on GitHub, and the guide is at forgiash.com.",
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
    for name, v in timings["scenes"].items():
        print(" ", name, len(v["sentences"]), "sentences,", v["total"], "s")
    print("written", OUT / "timings.json")


if __name__ == "__main__":
    main()
