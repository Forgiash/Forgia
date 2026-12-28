#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Synthesize the English voice-over for Episode 22 (Odoo got slow: find when, and the line to blame).

--estimate writes silent placeholders of a plausible length: only to rehearse the recording without network."""
from __future__ import annotations

import asyncio
import json
import os
import subprocess
import sys
from pathlib import Path

VIDEO_ROOT = Path(__file__).resolve().parent.parent
OUT = VIDEO_ROOT / "_work" / "vo_ep22"
VOICE = "en-US-BrianNeural"
RATE = "+3%"
ESTIMATE = "--estimate" in sys.argv[1:]

SCENES: dict[str, list[str]] = {
    "title": [
        "In this episode: Odoo got slow. Let's find out when it happened, and which line of code is to blame.",
        "Forgia 1.3 brings two new tools for this: request charts in Monitoring, and a code profiler.",
    ],
    "monitoring": [
        "Users say that validating a delivery takes forever. Open the production branch, and the Monitoring tab.",
        "Below CPU and memory there are three new charts: requests, errors and response time.",
        "Requests look like a normal working day, and errors are few: so it's not the traffic.",
        "But look at the response time: at half past ten it jumps from about two hundred milliseconds to more than six hundred, and it stays there.",
        "What changed at that time? The Build tab has the answer: a deploy, with the new delivery rates.",
    ],
    "record": [
        "Now we know when. To find out why, open the new Profiler tab: it records what Odoo is doing, without restarting it.",
        "Press Start recording, go to Odoo and repeat the slow operation, then press Stop and show.",
        "Recording slows Odoo down a little, so in production keep it short.",
    ],
    "graph": [
        "Here is where the time went: almost three quarters of the work is waiting for the database, and most of it goes through our own modules.",
        "In the graph, the wider the box, the more time it took, and orange is your code. Click the widest orange box at the bottom.",
        "It's the delivery rate function, and Forgia shows the file and the line: stock picking, line 61.",
    ],
    "fix": [
        "On line 61 there is a search inside a loop: one query for every product in the delivery.",
        "The fix is to search once, before the loop. Push it, try it in staging, then deploy to production.",
    ],
    "after": [
        "The next day, the same chart tells you if it worked: after the deploy, the response time is back to where it was.",
    ],
    "end": [
        "From \"Odoo is slow\" to the line to fix, without guessing.",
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
    if ESTIMATE:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
                        "-t", f"{len(text) / 16.5 + 0.4:.2f}", str(out)], check=True)
        return
    import edge_tts
    for attempt in range(3):
        try:
            comm = edge_tts.Communicate(text, VOICE, rate=RATE, proxy=os.environ.get("HTTPS_PROXY"))
            await comm.save(str(out))
            if out.exists() and out.stat().st_size > 1500:
                return
        except Exception as e:  # network hiccup
            print("retry", attempt, e)
            await asyncio.sleep(1.5)
    raise SystemExit(f"TTS failed: {text[:60]}")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    voice = "estimate" if ESTIMATE else VOICE
    # sentences whose text did not change keep their recorded voice
    old = {}
    if (OUT / "timings.json").exists():
        prev = json.loads((OUT / "timings.json").read_text(encoding="utf-8"))
        if prev.get("voice") == voice and prev.get("rate") == RATE:
            old = {x["file"]: x["text"] for sc in prev["scenes"].values() for x in sc["sentences"]}
    timings = {"voice": voice, "rate": RATE, "scenes": {}}
    for scene, sentences in SCENES.items():
        items = []
        for i, s in enumerate(sentences, 1):
            mp3 = OUT / f"{scene}_{i}.mp3"
            if old.get(mp3.name) != s or not mp3.exists():
                asyncio.run(synth(s, mp3))
                print("new voice:", mp3.name)
            d = duration(mp3)
            items.append({"file": mp3.name, "text": s, "dur": round(d, 3)})
            print(f"{scene}_{i}: {d:5.2f}s  {s[:78]}")
        timings["scenes"][scene] = {"sentences": items, "total": round(sum(x["dur"] for x in items), 3)}
    (OUT / "timings.json").write_text(json.dumps(timings, ensure_ascii=False, indent=1), encoding="utf-8")
    print("total speech: %.1fs" % sum(v["total"] for v in timings["scenes"].values()))


if __name__ == "__main__":
    main()
