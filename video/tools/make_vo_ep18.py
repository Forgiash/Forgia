#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Synthesize the English voice-over for Episode 18 (The build failed, now what?)."""
from __future__ import annotations

import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts

VIDEO_ROOT = Path(__file__).resolve().parent.parent
OUT = VIDEO_ROOT / "_work" / "vo_ep18"
VOICE = "en-US-BrianNeural"
RATE = "+3%"

SCENES: dict[str, list[str]] = {
    "title": [
        "The build failed. Now what? Read the log, copy it, fix the code, and rebuild.",
        "Three classic errors on a development branch: a missing Python library, a wrong field in a view, a missing Odoo dependency.",
    ],
    "read": [
        "Open the failed build's log: errors are red, warnings yellow, commands light blue.",
        "Read from the bottom: ModuleNotFoundError, no module named stdnum: a Python library is missing.",
        "Press Copy the whole log: it all goes to the clipboard, ready for a ticket or an email.",
    ],
    "fix1": [
        "Add it to requirements.txt, at the repository root: python-stdnum. Forgia installs it once and reuses it.",
        "Commit, push, rebuild: on GitHub a push builds by itself, or press Rebuild here.",
    ],
    "fail2": [
        "This time the library is there and Odoo goes further: a ParseError near line 12.",
        "The field acme_prioriti does not exist in the model: the view has one letter too many.",
    ],
    "fix2": [
        "The field in the model is acme_priority: correct the view, commit and push.",
        "Press Rebuild: Forgia tries the module again on a new database.",
    ],
    "fail3": [
        "Module not installable, skipped: missing dependency acme_core.",
        "The manifest depends on acme_core, which is not in the repository or in Odoo Community.",
    ],
    "fix3": [
        "Remove acme_core from depends in the manifest, commit, push, and rebuild.",
    ],
    "green": [
        "This time: Modules loaded, Service started, Build finished: success.",
        "The Build tab keeps the three failed attempts, each with its Copy log button.",
        "Production is not touched, and on a development branch no email leaves.",
    ],
    "end": [
        "Read the last lines, copy the log, fix the cause, rebuild.",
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
