#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Assemble the Forgia trailer ("Forgia in 60 seconds").

Inputs: _work/vo_trailer/timings.json + mp3s, clips cut from the episode MP4s in this folder.
Outputs in trailer-forgia-in-60-seconds/: forgia-in-60-seconds.mp4, .srt (English), thumbnail.png
Cards: intro (dark), end1 (dark), end2 (dark, links) drawn here with a slow zoom.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

VIDEO_ROOT = Path(__file__).resolve().parent.parent
WORK = VIDEO_ROOT / "_work"
VO = WORK / "vo_trailer"
EP = VIDEO_ROOT / "trailer-forgia-in-60-seconds"
BUILD = WORK / "build_trailer"
OUT_MP4 = EP / "forgia-in-60-seconds.mp4"
OUT_SRT = EP / "forgia-in-60-seconds.srt"
OUT_THUMB = EP / "thumbnail.png"
CARD_INTRO = BUILD / "card_intro.png"
CARD_END1 = BUILD / "card_end1.png"
CARD_END2 = BUILD / "card_end2.png"

W, H = 1600, 900
FPS = 30

BG = (251, 250, 247)
INK = (20, 26, 32)
SOFT = (61, 70, 80)
MUTED = (107, 114, 128)
LINE = (229, 224, 214)
ACCENT = (255, 74, 28)
ACCENT_D = (217, 58, 16)
ACCENT_L = (255, 128, 88)
NIGHT = (13, 19, 25)
PANEL = (20, 29, 38)
PANEL_LINE = (52, 68, 84)
CREAM = (245, 240, 230)
LIGHT = (196, 205, 214)
MUTED_D = (140, 154, 168)
GREEN = (120, 220, 160)

FD = Path(r"C:\Windows\Fonts")
SERIF = str(FD / "georgiab.ttf")
SANS = str(FD / "segoeui.ttf")
SANS_SB = str(FD / "seguisb.ttf")
SANS_B = str(FD / "segoeuib.ttf")
MONO = str(FD / "consolab.ttf")
MONO_R = str(FD / "consola.ttf")

_cache: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def font(path: str, size: int):
    k = (path, size)
    if k not in _cache:
        _cache[k] = ImageFont.truetype(path, size)
    return _cache[k]


def run(cmd: list[str]):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print(" ".join(cmd))
        print(r.stderr[-2500:])
        raise SystemExit(f"command failed: {cmd[0]}")
    return r


def duration(path: Path) -> float:
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)])
    return float(r.stdout.strip())


def fmt_ts(t: float) -> str:
    ms = int(round(max(0.0, t) * 1000))
    h, ms = divmod(ms, 3600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def wrap(d, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if d.textlength(test, font=fnt) <= max_w or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(d, x, y, text, fnt, fill, max_w, lh):
    lines = wrap(d, text, fnt, max_w)
    for i, line in enumerate(lines):
        d.text((x, y + i * lh), line, font=fnt, fill=fill)
    return y + len(lines) * lh


def ctext(d, cx, y, text, fnt, fill):
    d.text((cx - d.textlength(text, font=fnt) / 2, y), text, font=fnt, fill=fill)


# ---------------------------------------------------------------- cards

def dark_canvas(w, h):
    img = Image.new("RGBA", (w, h), NIGHT + (255,))
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dl = ImageDraw.Draw(layer)
    dl.ellipse((int(w * 0.62), -int(h * 0.55), int(w * 1.18), int(h * 0.62)), fill=(255, 110, 60, 34))
    dl.ellipse((-int(w * 0.22), int(h * 0.60), int(w * 0.34), int(h * 1.45)), fill=(50, 170, 150, 26))
    dl.ellipse((int(w * 0.80), int(h * 0.55), int(w * 1.12), int(h * 1.10)), fill=(255, 150, 90, 18))
    img.alpha_composite(layer)
    return img


def logo(d, x, y, s):
    d.rounded_rectangle((x, y, x + s, y + s), radius=int(s * 0.24), fill=ACCENT)
    k = s / 30.0
    d.polygon([(x + 8 * k, y + 21 * k), (x + 22 * k, y + 21 * k), (x + 20 * k, y + 16 * k), (x + 10 * k, y + 16 * k)], fill=CREAM)
    d.polygon([(x + 12 * k, y + 16 * k), (x + 15 * k, y + 8 * k), (x + 18 * k, y + 16 * k)], fill=CREAM)


def top_brand(img, badge):
    d = ImageDraw.Draw(img)
    w, h = img.size
    logo(d, 72, 46, 54)
    d.text((142, 40), "Forgia", font=font(SERIF, 38), fill=CREAM)
    d.text((144, 84), "ODOO HOSTING · OPEN SOURCE · 100% FREE", font=font(SANS_B, 15), fill=MUTED_D)
    f = font(SANS_B, 17)
    tw = d.textlength(badge, font=f)
    x1 = w - 72
    x0 = x1 - tw - 44
    d.rounded_rectangle((x0, 54, x1, 90), radius=18, fill=PANEL, outline=PANEL_LINE, width=2)
    d.text((x0 + 22, 61), badge, font=f, fill=ACCENT_L)
    return d


def dark_pill(d, x, y, text, fnt, pad_x=20, pad_y=12):
    tw = d.textlength(text, font=fnt)
    hh = fnt.size + pad_y * 2
    d.rounded_rectangle((x, y, x + tw + pad_x * 2, y + hh), radius=hh // 2, fill=PANEL, outline=PANEL_LINE, width=2)
    d.ellipse((x + pad_x - 2, y + hh // 2 - 5, x + pad_x + 8, y + hh // 2 + 5), fill=ACCENT)
    d.text((x + pad_x + 20, y + pad_y - 1), text, font=fnt, fill=CREAM)
    return x + tw + pad_x * 2 + 20


def make_intro():
    img = dark_canvas(W, H)
    d = top_brand(img, "FORGIA IN 60 SECONDS")
    d.text((80, 196), "SELF-HOSTED  ·  LIKE ODOO.SH, BUT YOURS", font=font(SANS_B, 21), fill=ACCENT_L)
    d.text((80, 236), "Odoo.sh showed the way.", font=font(SERIF, 82), fill=CREAM)
    d.text((80, 338), "Forgia does it on your server.", font=font(SERIF, 82), fill=ACCENT)
    para(d, 80, 478, "Production, staging and development from GitHub, off-site backups, an AI assistant, HTTPS and a full API — open source, on your server or NAS.", font(SANS, 29), LIGHT, 1260, 41)
    x = 80
    for t in ["GitHub → production", "Staging & development", "Off-site backups", "AI assistant", "HTTPS", "REST API"]:
        x = dark_pill(d, x, 610, t, font(SANS_SB, 20)) + 12
    d.text((80, 826), "forgiash.com  ·  github.com/Forgiash/Forgia", font=font(SANS, 20), fill=MUTED_D)
    img.convert("RGB").save(CARD_INTRO, "PNG", optimize=True)


def make_end1():
    img = dark_canvas(W, H)
    d = top_brand(img, "OPEN SOURCE · 100% FREE")
    d.text((80, 196), "FORGIA — YOUR OWN ODOO HOSTING", font=font(SANS_B, 21), fill=ACCENT_L)
    d.text((80, 236), "Your server. Your data.", font=font(SERIF, 82), fill=CREAM)
    d.text((80, 336), "100% free.", font=font(SERIF, 86), fill=ACCENT)
    para(d, 80, 478, "Install it in four commands on your Linux VPS or NAS: GitHub deploys, staging, off-site backups, AI assistant, HTTPS, standby server and API, all in one platform.", font(SANS, 29), LIGHT, 1300, 41)
    x = 80
    for t in ["GitHub deploys", "Staging & promotion", "Off-site backups", "AI assistant", "HTTPS", "Standby server", "REST API"]:
        x = dark_pill(d, x, 630, t, font(SANS_SB, 20), pad_y=11) + 10
    d.text((80, 826), "forgiash.com  ·  github.com/Forgiash/Forgia", font=font(SANS, 20), fill=MUTED_D)
    img.convert("RGB").save(CARD_END1, "PNG", optimize=True)


def make_end2():
    img = dark_canvas(W, H)
    d = top_brand(img, "INSTALL IN FOUR COMMANDS")
    cx = W // 2
    ctext(d, cx, 232, "THE GUIDE, THE CODE, THE TUTORIALS", font(SANS_B, 22), ACCENT_L)
    ctext(d, cx, 274, "forgiash.com", font(SERIF, 158), ACCENT)
    ctext(d, cx, 486, "Guide and tutorials: forgiash.com/en/install.html", font(SANS_SB, 32), CREAM)
    ctext(d, cx, 538, "Code and releases: github.com/Forgiash/Forgia", font(SANS_SB, 32), LIGHT)
    texts = ["Open source", "AGPL-3.0", "No platform fee", "Your server, your data"]
    f = font(SANS_SB, 21)
    total = sum(d.textlength(t, font=f) + 60 for t in texts) + 12 * (len(texts) - 1)
    x = int(cx - total / 2)
    for t in texts:
        x = dark_pill(d, x, 644, t, f, pad_y=12) + 12
    ctext(d, cx, 828, "Forgia is an independent project. Odoo is a registered trademark of Odoo S.A.", font(SANS, 18), MUTED_D)
    img.convert("RGB").save(CARD_END2, "PNG", optimize=True)


def make_thumb():
    w, h = 1280, 720
    img = dark_canvas(w, h)
    d = ImageDraw.Draw(img)
    logo(d, 56, 44, 58)
    d.text((126, 38), "Forgia", font=font(SERIF, 44), fill=CREAM)
    d.text((128, 86), "ODOO HOSTING · OPEN SOURCE · 100% FREE", font=font(SANS_B, 14), fill=MUTED_D)
    f = font(SANS_B, 18)
    badge = "FORGIA IN 60 SECONDS"
    tw = d.textlength(badge, font=f)
    x1 = w - 56; x0 = x1 - tw - 44
    d.rounded_rectangle((x0, 50, x1, 88), radius=19, fill=PANEL, outline=PANEL_LINE, width=2)
    d.text((x0 + 22, 58), badge, font=f, fill=ACCENT_L)
    d.text((56, 176), "OPEN SOURCE · 100% FREE · SELF-HOSTED", font=font(SANS_B, 20), fill=ACCENT_L)
    d.text((56, 208), "Odoo.sh showed the way.", font=font(SERIF, 60), fill=CREAM)
    d.text((56, 286), "Forgia does it", font=font(SERIF, 68), fill=ACCENT)
    d.text((56, 366), "on your server.", font=font(SERIF, 68), fill=ACCENT)
    d.text((58, 474), "GitHub deploys · Staging · Off-site backups · AI assistant · HTTPS · API", font=font(SANS_SB, 22), fill=LIGHT)
    x = 58
    for t in ["100% free", "Open source", "60 seconds"]:
        x = dark_pill(d, x, 540, t, font(SANS_SB, 20), pad_y=11) + 12
    d.text((58, 660), "forgiash.com  ·  github.com/Forgiash/Forgia", font=font(SANS, 20), fill=MUTED_D)
    img.convert("RGB").save(OUT_THUMB, "PNG", optimize=True)


# ---------------------------------------------------------------- audio and video

def make_silence(path: Path, seconds: float):
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", f"{seconds:.3f}", "-c:a", "pcm_s16le", str(path)])


def block_audio(name: str, timings: dict, lead: float, tail: float, out_wav: Path, tmp: Path) -> tuple[float, float]:
    """Build the WAV of one block (lead + speech + tail). Returns (speech_seconds, wav_duration)."""
    sentences = timings["blocks"][name]["sentences"]
    parts = []
    s_lead = tmp / f"sil_lead_{lead:.3f}.wav"
    s_tail = tmp / f"sil_tail_{tail:.3f}.wav"
    if not s_lead.exists():
        make_silence(s_lead, lead)
    if not s_tail.exists():
        make_silence(s_tail, tail)
    parts.append(s_lead)
    speech = 0.0
    for i, s in enumerate(sentences):
        wav = tmp / f"{name}_{i+1}.wav"
        run(["ffmpeg", "-y", "-i", str(VO / s["file"]), "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(wav)])
        parts.append(wav)
        speech += duration(wav)
    parts.append(s_tail)
    lst = tmp / f"{name}_audio_list.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts), encoding="utf-8")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c:a", "pcm_s16le", str(out_wav)])
    return speech, duration(out_wav)


# One block = one segment. "cuts": [(source mp4 relative to VIDEO_ROOT, start seconds, duration or None)]
# The last cut of a segment takes the remaining duration (None).
SEGMENTS = [
    dict(name="intro", kind="card", png=CARD_INTRO, lead=0.30, tail=0.90),
    dict(name="branches", kind="clips", lead=0.20, tail=0.45, cuts=[
        ("ep08-staging-branches-promotion/ep08-staging-branches-promotion.mp4", 21.60, None)]),
    dict(name="deploy", kind="clips", lead=0.20, tail=0.45, cuts=[
        ("ep08-staging-branches-promotion/ep08-staging-branches-promotion.mp4", 53.00, None)]),
    dict(name="backup", kind="clips", lead=0.20, tail=0.45, cuts=[
        ("ep15-advanced-backups/ep15-advanced-backups.mp4", 54.60, None)]),
    dict(name="assistant", kind="clips", lead=0.20, tail=0.45, cuts=[
        ("ep16-turn-on-the-ai-assistant/ep16-turn-on-the-ai-assistant.mp4", 64.85, 3.40),
        ("ep16-turn-on-the-ai-assistant/ep16-turn-on-the-ai-assistant.mp4", 75.00, None)]),
    dict(name="domains", kind="clips", lead=0.20, tail=0.45, cuts=[
        ("ep13-custom-domains-https/ep13-custom-domains-https.mp4", 54.60, 2.80),
        ("ep13-custom-domains-https/ep13-custom-domains-https.mp4", 93.20, None)]),
    dict(name="monitor", kind="clips", lead=0.20, tail=0.45, cuts=[
        ("ep06-monitoring-diagnostics/ep06-monitoring-diagnostics.mp4", 16.40, 2.30),
        ("ep06-monitoring-diagnostics/ep06-monitoring-diagnostics.mp4", 22.55, 1.40),
        ("ep10-standby-server-promote/ep10-standby-server-promote.mp4", 39.20, None)]),
    dict(name="api", kind="clips", lead=0.20, tail=0.45, cuts=[
        ("ep11-api-automation/ep11-api-automation.mp4", 41.60, None)]),
    dict(name="end1", kind="card", png=CARD_END1, lead=0.25, tail=0.50),
    dict(name="end2", kind="card", png=CARD_END2, lead=0.25, tail=1.90),
]


def render_card(png: Path, wav: Path, out: Path, dur: float):
    vf = ("[0:v]scale=2560:1440:flags=lanczos,"
          "zoompan=z='min(1+0.00030*on,1.06)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1600x900:fps=30,"
          "format=yuv420p[v]")
    run(["ffmpeg", "-y", "-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.3f}", "-i", str(png), "-i", str(wav),
         "-filter_complex", vf, "-map", "[v]", "-map", "1:a",
         "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-r", str(FPS), "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2", "-t", f"{dur:.3f}", str(out)])


def render_clips(cuts: list[tuple[str, float, float]], wav: Path, out: Path, dur: float):
    cmd = ["ffmpeg", "-y"]
    for src, start, d in cuts:
        cmd += ["-ss", f"{start:.3f}", "-t", f"{d:.3f}", "-i", str(VIDEO_ROOT / src)]
    cmd += ["-i", str(wav)]
    parts = []
    for i in range(len(cuts)):
        parts.append(f"[{i}:v]fps={FPS},scale={W}:{H}:flags=lanczos,setsar=1[v{i}]")
    if len(cuts) == 1:
        fc = parts[0] + ";[v0]format=yuv420p[v]"
    else:
        fc = ";".join(parts) + ";" + "".join(f"[v{i}]" for i in range(len(cuts))) + f"concat=n={len(cuts)}:v=1:a=0,format=yuv420p[v]"
    cmd += ["-filter_complex", fc, "-map", "[v]", "-map", f"{len(cuts)}:a",
            "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-r", str(FPS), "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2", "-t", f"{dur:.3f}", str(out)]
    run(cmd)


def main():
    EP.mkdir(parents=True, exist_ok=True)
    BUILD.mkdir(parents=True, exist_ok=True)
    tmp = BUILD / "audio"
    tmp.mkdir(exist_ok=True)
    timings = json.loads((VO / "timings.json").read_text(encoding="utf-8"))

    make_intro()
    make_end1()
    make_end2()
    make_thumb()

    scenes_out = []
    cues = []
    T = 0.0
    for seg in SEGMENTS:
        name = seg["name"]
        wav = tmp / f"{name}.wav"
        speech, d = block_audio(name, timings, seg["lead"], seg["tail"], wav, tmp)
        out = BUILD / f"{name}.mp4"
        if seg["kind"] == "card":
            render_card(seg["png"], wav, out, d)
        else:
            cuts = []
            used = 0.0
            for i, (src, start, cd) in enumerate(seg["cuts"]):
                if cd is None:
                    cd = round(d - used, 3)
                cuts.append((src, start, cd))
                used += cd
            render_clips(cuts, wav, out, d)
        text = " ".join(s["text"] for s in timings["blocks"][name]["sentences"])
        cues.append((T + seg["lead"], T + seg["lead"] + speech, text))
        scenes_out.append(out)
        cutinfo = "" if seg["kind"] == "card" else " cuts=" + ", ".join(f"{Path(s).stem[:6]}@{st:.2f}+{cd:.2f}" for s, st, cd in cuts)
        print(f"{name:10s} {d:6.2f}s  starts at {T:6.2f}{cutinfo}")
        T += d

    lst = BUILD / "concat.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in scenes_out), encoding="utf-8")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", "-movflags", "+faststart", str(OUT_MP4)])
    total = duration(OUT_MP4)
    print(f"VIDEO: {OUT_MP4}  {total:.2f}s  {OUT_MP4.stat().st_size / 1e6:.2f} MB")

    for target in (OUT_SRT, WORK / "trailer_base.srt"):
        with target.open("w", encoding="utf-8", newline="\n") as f:
            for n, (a, b, txt) in enumerate(cues, 1):
                f.write(f"{n}\n{fmt_ts(a)} --> {fmt_ts(b)}\n{txt}\n\n")
    print(f"SRT:   {OUT_SRT}  ({len(cues)} cues)")
    print(f"THUMB: {OUT_THUMB}")


if __name__ == "__main__":
    main()
