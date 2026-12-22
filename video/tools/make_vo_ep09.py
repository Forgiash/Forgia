#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Synthesize the English voice-over for Episode 9 (JupyterLab editor and manual assistant)."""
from __future__ import annotations

import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts

VIDEO_ROOT = Path(__file__).resolve().parent.parent
OUT = VIDEO_ROOT / "_work" / "vo_ep09"
VOICE = "en-US-BrianNeural"
RATE = "+3%"

SCENES: dict[str, list[str]] = {
    "title": [
        "In this episode: the online editor, and the manual assistant, on Forgia.",
        "We'll open JupyterLab on a development branch, run a notebook on the Odoo shell, change the code, restart Odoo, and ask the assistant.",
    ],
    "console": [
        "This is a development branch: next to Open, Forgia adds Editor and Restart Odoo.",
        "Click Editor: the first time Forgia builds the editor image from the branch's own Odoo image, then JupyterLab opens in a new tab.",
    ],
    "lab": [
        "Here is the branch's code, the checkout of the last build, with a terminal and notebooks connected to its database.",
        "The Odoo shell kernel gives each notebook a superuser environment on the branch database, exactly like odoo shell.",
    ],
    "notebook": [
        "We run a query on partners, and the result appears right below the cell: changes are kept only after env.cr.commit().",
        "In the terminal, odoo-update with a module name applies changed views and fields to the database.",
    ],
    "restart": [
        "Back in the console, press Restart Odoo: Odoo reads the Python code again, as it is now.",
        "Remember that a Rebuild or a push puts back the repository's files, so commit and push your changes.",
    ],
    "assistant": [
        "Every user also has a manual assistant, next to the question mark: let's ask how to restart Odoo after editing the code.",
        "It answers only from the manual, in the console's language, and cites the sections: a click opens the PDF at the right page.",
        "Forgia Admins choose the provider, the key and the model in System, Assistant, and the model never sees projects, logs or databases.",
    ],
    "end": [
        "In the next episode: the standby server and how to promote it.",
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
