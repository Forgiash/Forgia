#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Synthesize the English voice-over for the Forgia trailer ("Forgia in 60 seconds")."""
from __future__ import annotations

import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts

VIDEO_ROOT = Path(__file__).resolve().parent.parent
OUT = VIDEO_ROOT / "_work" / "vo_trailer"
VOICE = "en-US-BrianNeural"
RATE = "+3%"

# One block = one segment of the trailer (a card or a montage clip).
BLOCKS: dict[str, list[str]] = {
    "intro": ["Odoo.sh showed the way. Forgia does it on your own server: open source, and 100% free."],
    "branches": ["Connect your GitHub repository: production, staging and development branches, built on every push."],
    "deploy": ["Test in staging, deploy to production in one click, with an automatic backup first."],
    "backup": ["Backups on your schedule, copied off-site to your NAS or S3 bucket, restored in a click."],
    "assistant": ["An AI assistant that answers only from the manual, and opens the page it cites."],
    "domains": ["Your own domains, with HTTPS certificates that renew by themselves."],
    "monitor": ["Monitor CPU, memory and slow queries, with a standby server ready to take over."],
    "api": ["And automate it all with the API."],
    "end1": ["Forgia is open source and 100% free: install it in four commands, on your Linux server or NAS."],
    "end2": ["forgiash.com. The code is on GitHub, at Forgiash/Forgia."],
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
    timings = {"voice": VOICE, "rate": RATE, "blocks": {}}
    for name, sentences in BLOCKS.items():
        items = []
        for i, s in enumerate(sentences, 1):
            mp3 = OUT / f"{name}_{i}.mp3"
            asyncio.run(synth(s, mp3))
            d = duration(mp3)
            items.append({"file": mp3.name, "text": s, "dur": round(d, 3)})
            print(f"{name}_{i}: {d:5.2f}s  {s[:78]}")
        timings["blocks"][name] = {"sentences": items, "total": round(sum(x["dur"] for x in items), 3)}
    (OUT / "timings.json").write_text(json.dumps(timings, ensure_ascii=False, indent=1), encoding="utf-8")
    grand = sum(v["total"] for v in timings["blocks"].values())
    print("total speech: %.1fs" % grand)
    print("written", OUT / "timings.json")


if __name__ == "__main__":
    main()
