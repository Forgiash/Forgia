#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Synthesize the English voice-over for Episode 10 (Standby server and promote)."""
from __future__ import annotations

import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts

VIDEO_ROOT = Path(__file__).resolve().parent.parent
OUT = VIDEO_ROOT / "_work" / "vo_ep10"
VOICE = "en-US-BrianNeural"
RATE = "+3%"

SCENES: dict[str, list[str]] = {
    "title": [
        "In this episode: the standby server, and how to promote it, on Forgia.",
        "We'll install a standby on a second VPS, watch it replicate the database and copy the files, then promote it when the primary is down.",
    ],
    "install": [
        "In System, Standby server, Forgia explains it: a second VPS, ideally in another datacenter, keeps a streaming replica of the database and a copy of the files.",
        "Enter the new VPS's IP and its root password: Forgia logs in once with the password, adds its own SSH key, installs itself as a standby, copies the files and the database and starts the replication.",
        "The steps and the log scroll in the tab; when it is done, the standby shows replication streaming and a successful file copy.",
    ],
    "paired": [
        "Back in the Standby server tab you choose how often the files are copied, update the standby after a Forgia update, or disconnect it.",
        "If this server stops, open the standby's console, press Promote, then move the DNS record to its IP.",
    ],
    "standby": [
        "This is the standby's console: until it is promoted it starts no instance; it shows the replication, the last file copy and the domain.",
        "To confirm, type PROMOTE and press Promote.",
        "The standby stops the automatic copy, isolates the old primary if it still answers, promotes Postgres and starts the full Forgia.",
        "Every instance restarts with the replicated data, production first, as a failover build.",
        "It takes a few minutes: at most you lose a few seconds of database data and the attachments added after the last file copy, then users are back when the DNS points to the new IP.",
    ],
    "end": [
        "In the next episode: the API and automation.",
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
