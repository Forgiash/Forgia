#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Synthesize the English voice-over for Episode 11 (API and automation)."""
from __future__ import annotations

import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts

VIDEO_ROOT = Path(__file__).resolve().parent.parent
OUT = VIDEO_ROOT / "_work" / "vo_ep11"
VOICE = "en-US-BrianNeural"
RATE = "+3%"

SCENES: dict[str, list[str]] = {
    "title": [
        "In this episode: the Forgia API, and how to automate it.",
        "We'll list projects, create a branch, start a build, follow its log over a WebSocket and run a command in the branch shell.",
    ],
    "intro": [
        "Everything the console does goes through a REST API; each request carries an Authorization header with the emergency token, or with a session token from the login endpoint.",
        "Here we list the projects: one GET call returns acme-erp and its branches.",
    ],
    "branch": [
        "Now we create a development branch with a POST request: Forgia queues its build and answers at once with the new branch.",
        "The same endpoints can rebuild a branch, take a backup, restore it or promote to production.",
    ],
    "docs": [
        "And every endpoint is documented at docs of your installation, where you can try it out.",
    ],
    "build": [
        "To rebuild a branch, POST to its builds endpoint: the answer is a queued build, and the work goes on in the background.",
        "Opening the WebSocket of the build, with the token in the query string, sends the log produced so far, then every new line live, until the build ends.",
        "No polling needed: it is the same stream the console shows.",
    ],
    "shell": [
        "The API also has a WebSocket for the branch shell: send one command per message and read the exit code and the output.",
        "Here the Odoo version and a psql query run inside the branch container.",
    ],
    "console": [
        "Back in the console, the new branch and its build are here, with the same log lines.",
        "The token's actions are in the activity log, like every other change.",
    ],
    "end": [
        "In the next episode: Forgia compared with Odoo.sh.",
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
