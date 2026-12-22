#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Synthesize the English voice-over for Episode 13 (Custom domains and HTTPS)."""
from __future__ import annotations

import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts

VIDEO_ROOT = Path(__file__).resolve().parent.parent
OUT = VIDEO_ROOT / "_work" / "vo_ep13"
VOICE = "en-US-BrianNeural"
RATE = "+3%"

SCENES: dict[str, list[str]] = {
    "title": [
        "In this episode: custom domains and HTTPS, on Forgia.",
        "We'll add a domain to a branch, configure its DNS records, get a Let's Encrypt certificate and check the HTTPS redirect and the most common problems.",
    ],
    "domains": [
        "In the Branch tab of production, the Custom domains box makes the instance answer on your own addresses: one per line, without https or a path.",
        "In your DNS provider create a CNAME record to the branch address, or an A record to the server's IP; the bare domain usually needs the A record.",
        "Press Save domains, then Check DNS: here www points here, shop points to another server, and erp is not in the DNS yet.",
    ],
    "fix": [
        "Fix the records at your DNS provider: a domain pointing to another server has the wrong A or CNAME record; one not in the DNS yet needs time, from a few minutes to a few hours.",
        "Leave only the domain that points here, save again and check: now it is green, and the HTTPS certificate comes from Let's Encrypt by itself a few minutes later.",
        "Remember that Let's Encrypt always calls port 80: if another program uses it, forward public port 80 to Forgia, or no certificate can be issued.",
    ],
    "certificate": [
        "With Let's Encrypt there is nothing to install on your computers: certificates are issued and renewed automatically; the Certificate tab only matters with the private authority.",
    ],
    "verify": [
        "To verify HTTPS and the redirect, use curl: a request on HTTP answers 301 Moved Permanently to the HTTPS address.",
        "On HTTPS the page answers 200 OK, and the certificate is issued by Let's Encrypt for this domain.",
        "Traefik renews it before it expires; if the browser still shows a warning, check DNS and port 80 first.",
    ],
    "end": [
        "In the next episode: Forgia on a NAS or with Docker Compose.",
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
