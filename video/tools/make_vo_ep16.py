#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Synthesize the English voice-over for Episode 16 (Turn on the AI assistant: provider, key, model)."""
from __future__ import annotations

import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts

VIDEO_ROOT = Path(__file__).resolve().parent.parent
OUT = VIDEO_ROOT / "_work" / "vo_ep16"
VOICE = "en-US-BrianNeural"
RATE = "+3%"

SCENES: dict[str, list[str]] = {
    "title": [
        "In this episode: how to turn on the AI assistant in Forgia, with the provider and the key you choose.",
        "We'll create an API key, save it in System, Assistant, test it, ask a question from the console, and switch it off.",
    ],
    "enable": [
        "The assistant is off until a Forgia Admin enables it: in the top bar open System, then choose the Assistant tab.",
        "Pick the provider: OpenRouter, with one key for hundreds of models, Anthropic, OpenAI, Google Gemini, DeepSeek, OpenCode, or any OpenAI-compatible service.",
        "Press Create the key to open the provider's website and create yours, then paste it into the Key field.",
        "Choose the model from the catalogue: type free to see the free ones, or keep the default, Claude Sonnet latest on OpenRouter.",
        "Press Save and test: Forgia sends a one-word request and tells you if the key, the address and the model work; the status turns On and the assistant button appears.",
    ],
    "ask": [
        "Now the speech bubble next to the question mark is there for every user: click it and ask a question in plain language.",
        "The assistant searches the manual, sends the model only the closest sections, and answers in the console's language with a citation after each sentence.",
        "Click a citation to open the PDF at the right page: it answers only from the manual, and never sees projects, logs or databases.",
    ],
    "off": [
        "To switch it off, tick Remove this provider's saved key and save: the assistant turns off and the bubble disappears.",
        "Each provider keeps its own key and model, so you can try another one and come back without typing the key again.",
    ],
    "end": [
        "One key, the manual at hand, and answers you can check: that's the AI assistant in Forgia.",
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
