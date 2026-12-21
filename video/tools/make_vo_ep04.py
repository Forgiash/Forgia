#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Synthesize the English voice-over for Episode 4 (Odoo updates and version migration).

Writes MP3s to _work/vo_ep04/ and timings.json (sentence durations in seconds).
"""
from __future__ import annotations

import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts

VIDEO_ROOT = Path(__file__).resolve().parent.parent
OUT = VIDEO_ROOT / "_work" / "vo_ep04"
VOICE = "en-US-BrianNeural"
RATE = "+3%"

SCENES: dict[str, list[str]] = {
    "title": [
        "In this episode: Odoo updates and version migration on Forgia.",
        "We'll see the update schedule and what changed, then test a major-version migration on a development branch before upgrading production.",
    ],
    "console": [
        "Forgia keeps Odoo up to date. Open System, Odoo updates: here is the schedule for Odoo 18.0 and the result of the last run.",
        "Click What changed to see the Odoo commits that arrived, grouped into security, bug fixes, improvements and other changes.",
        "You can change the schedule, choose which branches to rebuild, and save it. Production is never rebuilt automatically.",
        "Now the migration. Back to Projects, open acme-erp and its development branch feature report, still on Odoo 18.0 like production.",
        "In the Branch tab, change the Odoo version to 19.0 and press Save. The branch gets a fresh Odoo 19.0 database, while production stays on 18.0.",
        "Now the Database upgrade box sends a copy of the production database to Odoo's migration service and brings it back migrated to 19.0 on this branch.",
        "Enter the subscription code and press Test the upgrade, then confirm: the copy leaves the server for Odoo and comes back neutralized.",
        "The migration is a build like any other: follow it in the Build tab, and when it succeeds you can download the report.",
        "When the test has gone well, type the subscription code and the project name, then press Upgrade production to Odoo 19.0.",
        "Forgia takes a backup, stops production, migrates its database and starts it again on Odoo 19.0 with the code tested on the branch.",
    ],
    "end": [
        "In the next episode: public demo links for your customers.",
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
