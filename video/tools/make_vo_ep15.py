#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Synthesize the English voice-over for Episode 15 (Advanced backups: S3/SFTP, retention and restore test)."""
from __future__ import annotations

import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts

VIDEO_ROOT = Path(__file__).resolve().parent.parent
OUT = VIDEO_ROOT / "_work" / "vo_ep15"
VOICE = "en-US-BrianNeural"
RATE = "+3%"

SCENES: dict[str, list[str]] = {
    "title": [
        "In this episode: advanced backups, off-site copies, retention and a restore test, on Forgia.",
        "We'll configure automatic backups, add an SFTP NAS and an S3 bucket, run a backup and restore it into staging.",
    ],
    "schedule": [
        "In the Project tab, Automatic backups sets the frequency: every 6 or 12 hours, every day, or every Sunday, with the time and how many days to keep automatic backups.",
        "Manual backups are never deleted, and every production deploy always takes a backup first.",
        "Under Copies off the VPS, add destinations: a NAS over SFTP with address, user and password, or S3 storage with endpoint, bucket and keys.",
        "Test each destination before saving; every backup goes to all active destinations, and if one does not answer the others still get the copy.",
    ],
    "backup": [
        "Now Back up production now: the bar shows the database, the attachments, then the copy off the VPS, destination by destination.",
        "The new manual backup appears in the list, copied off the VPS to both destinations; an older one shows when only some destinations received it.",
        "Retention deletes automatic backups older than the configured days, on the external destinations too; manual backups stay.",
    ],
    "restore": [
        "To test a restore without touching production, select another branch, like staging, and open its Backup tab.",
        "Next to a backup, press Restore here and confirm: Forgia replaces database and files of staging, then updates the modules and restarts it.",
        "Outside production the restored database is neutralized: no emails, scheduled actions or payments; the build log shows the result.",
    ],
    "end": [
        "A backup you never restored is only a hypothesis: schedule it, copy it off-site, and try a restore now and then.",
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
