#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Synthesize the English voice-over for Episode 21 (Updating Forgia safely: backup, update, checks)."""
from __future__ import annotations

import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts

VIDEO_ROOT = Path(__file__).resolve().parent.parent
OUT = VIDEO_ROOT / "_work" / "vo_ep21"
VOICE = "en-US-BrianNeural"
RATE = "+3%"

SCENES: dict[str, list[str]] = {
    "title": [
        "In this episode: updating Forgia without risks: a backup first, then the update, then the checks to see that everything still works.",
        "Projects, data and the console database stay where they are: let's protect them with care.",
    ],
    "backup": [
        "Before updating, take a backup: on production, open the Backup tab and press Back up production now.",
        "Forgia exports the database and the files of production while the instance keeps working, and the bar shows the phase, the data written and the elapsed time.",
        "When it finishes, the backup is in the list, complete, with date and size: the scheduled backups stay there, and Restore here brings production back if needed.",
    ],
    "notes": [
        "Then read the release notes: click the version number next to the logo to open What's new in Forgia.",
        "Every version lists what changed, what is new and what to do before upgrading; the same notes are on GitHub, in the changelog and releases.",
    ],
    "update": [
        "The update itself is simple: first copy the console database, /srv/forgia/forgia.db, then unpack forgia.tar.gz and copy the new files over the old ones.",
        "In the Forgia folder run docker compose up -d --build; on Windows, installa-forgia.cmd does everything in one go.",
        "The platform database and the data folder stay where they are: only the code is replaced.",
    ],
    "check": [
        "After the update, sign in again and check: System, Status shows every container running, the free space and the version.",
        "Then open the project: production answers, the branches are green, the last build succeeded and the backup is in the list.",
        "If you want to go back, Restore here brings production back to how it was before.",
    ],
    "end": [
        "Backup, update, check: updating Forgia without risks.",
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
