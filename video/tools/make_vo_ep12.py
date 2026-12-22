#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Synthesize the English voice-over for Episode 12 (Forgia vs Odoo.sh)."""
from __future__ import annotations

import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts

VIDEO_ROOT = Path(__file__).resolve().parent.parent
OUT = VIDEO_ROOT / "_work" / "vo_ep12"
VOICE = "en-US-BrianNeural"
RATE = "+3%"

SCENES: dict[str, list[str]] = {
    "title": [
        "In this final episode: Forgia compared with Odoo.sh, honestly.",
        "Same workflow, different ownership: let's see where Forgia wins, where Odoo.sh wins, and what depends on you.",
    ],
    "intro": [
        "Odoo.sh is the official managed platform: zero infrastructure and many built-in developer tools, on Odoo's cloud.",
        "Forgia reproduces its branch-and-build model on a server you control; here is the feature-by-feature comparison.",
    ],
    "forgia": [
        "Where Forgia wins: predictable cost, no hosting fee per worker or staging, and backups with your own frequency: manual backups never expire, and every deploy takes a pre-deploy backup.",
        "Staging is free and unlimited, databases persist, local users get two-step verification without GitHub, and there is a full REST and WebSocket API with one year of audit log.",
        "And the console speaks four languages, with contextual PDF help and an optional manual assistant.",
    ],
    "odoosh": [
        "Where Odoo.sh wins: zero infrastructure to maintain, the online editor on production too, a profiler, deeper monitoring with HTTP and email metrics, and managed high availability.",
        "It depends on your needs: data sovereignty, update scheduling, public demo links and the version life cycle; GitHub integration and migrations are on par.",
        "And Forgia is honest about its limits: it is not a managed service, it does not include Enterprise sources, and high availability needs a second VPS you promote yourself.",
    ],
    "cards": [
        "Choose Odoo.sh for zero infrastructure and managed monitoring; choose Forgia for your data, your server and predictable costs, if you are comfortable running Docker.",
        "The full comparison is on forgiash.com, in four languages.",
    ],
    "end": [
        "That's all for the Forgia video series: Forgia is open source and free, the code is on GitHub at Forgiash/Forgia, and the guide is at forgiash.com.",
        "Install it on your server, and tell us what you build.",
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
