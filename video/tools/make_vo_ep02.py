#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Synthesize the English voice-over for Episode 2 (Your first project and deploy from GitHub).

Writes MP3s to _work/vo_ep02/ and timings.json (sentence durations in seconds).
"""
from __future__ import annotations

import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts

VIDEO_ROOT = Path(__file__).resolve().parent.parent
OUT = VIDEO_ROOT / "_work" / "vo_ep02"
VOICE = "en-US-BrianNeural"
RATE = "+3%"

SCENES: dict[str, list[str]] = {
    "title": [
        "In this episode we create our first project on Forgia and deploy it from GitHub.",
        "Forgia is open source and free: let's see how projects, branches and builds work.",
    ],
    "console": [
        "This is the console, with a demo project already in the list. Click New project.",
        "Choose a name, for example acme-shop; the Odoo version — 18.0 here — and the edition: Community or Enterprise.",
        "Next, the GitHub repository, in owner slash name form. If the repository does not exist yet, you can tick Create the repository on GitHub: Forgia creates it with a first commit, the production branch and the webhook.",
        "If the repository already exists, paste a GitHub token with read and write access, and press Create and start.",
        "Forgia creates the production branch and starts the first build. The Build tab lists every build with its commit, author and result: the first one has already succeeded.",
        "Every branch has its own tools: build log, server log, slow queries, shell, monitoring and backup. Let's open the Project tab.",
        "Here you find the GitHub repository and the webhook: payload URL, secret, a button to check it, and Forgia can even fix it for you.",
        "Now a development branch: open Development in the sidebar, click plus Branch, type the same name as on GitHub — for example feature slash margins — and press Create.",
        "The new branch gets its own database, its own address and its own build. Open it to find the same tools, plus the editor, Restart Odoo and Deploy to production.",
        "When the branch is ready, Deploy to production merges it and rebuilds production, with a backup first and automatic rollback if something fails.",
    ],
    "end": [
        "In the next episode: backups and restore.",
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
