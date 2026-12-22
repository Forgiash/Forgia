#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Synthesize the English voice-over for Episode 19 (Development builds on your terms)."""
from __future__ import annotations

import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts

VIDEO_ROOT = Path(__file__).resolve().parent.parent
OUT = VIDEO_ROOT / "_work" / "vo_ep19"
VOICE = "en-US-BrianNeural"
RATE = "+3%"

SCENES: dict[str, list[str]] = {
    "title": [
        "In this episode: development builds made to measure: keep the data between builds, choose modules and tests, and run another Odoo version on one branch.",
        "Every development branch has its own options in the Branch tab, under Development builds.",
    ],
    "keep": [
        "Let's start with keeping the data: on the development branch feature/invoicing, open the Branch tab.",
        "Under Database between builds, choose Keep the database and update the modules, then press Save.",
        "Press Rebuild: the database stays, the modules are updated, and the data you entered is still there at the next push.",
    ],
    "modules": [
        "On feature/report, the same box decides what to install: set Modules to install to Only a list of modules.",
        "Type the technical names separated by commas: sale_management, acme_reports; Forgia installs them with their dependencies and leaves the other repository modules out.",
        "Under Tests choose Always, and in Test tags type /acme_reports, the same syntax as Odoo's --test-tags.",
        "Save and Rebuild: the log says which modules were chosen, and runs the tests on the new database.",
    ],
    "version": [
        "Now the Odoo version: in the same box, switch Version from As the project to 20.0.",
        "Forgia asks for confirmation: an Odoo database does not run on another version, so the branch database is deleted and recreated empty with the new version.",
        "The log says Odoo 20.0, and staging and production stay on 19.0; when the migration is ready, change the version in the project settings.",
    ],
    "end": [
        "Keep the data, pick the modules and the tests, try the next Odoo version on a branch: that's a development build made to measure.",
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
