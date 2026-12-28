#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Assemble Episode 22 ("Odoo is slow? Find the line": request charts and profiler, Forgia 1.3).

Inputs: _work/vo_ep22/timings.json + mp3s, _work/rec_ep22/rec.json + scene webms
Outputs in ep22-find-slow-code/: ep22-find-slow-code.mp4, .srt (English), thumbnail.png
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

VIDEO_ROOT = Path(__file__).resolve().parent.parent
WORK = VIDEO_ROOT / "_work"
VO = WORK / "vo_ep22"
REC = WORK / "rec_ep22"
EP = VIDEO_ROOT / "ep22-find-slow-code"
BUILD = WORK / "build_ep22"
OUT_MP4 = EP / "ep22-find-slow-code.mp4"
OUT_SRT = EP / "ep22-find-slow-code.srt"
OUT_THUMB = EP / "thumbnail.png"
OUT_TITLE = WORK / "ep22_card_title.png"
OUT_END = WORK / "ep22_card_end.png"
OUT_FIX = [WORK / "ep22_card_fix_before.png", WORK / "ep22_card_fix_after.png"]

W, H = 1600, 900
FPS = 30
LEAD = 0.35
GAP = 0.28
TAIL = 0.8
SCENES = ["title", "monitoring", "record", "graph", "fix", "after", "end"]

BG = (251, 250, 247)
INK = (20, 26, 32)
SOFT = (61, 70, 80)
MUTED = (107, 114, 128)
LINE = (229, 224, 214)
ACCENT = (255, 74, 28)
ACCENT_D = (217, 58, 16)
NIGHT = (13, 19, 25)
NIGHT_LINE = (38, 49, 60)
PAPER = (255, 255, 255)
GREEN = (120, 220, 160)
RED = (255, 120, 110)

WIN = Path(r"C:\Windows\Fonts")
FREE = WORK / "fonts"   # away from Windows: Gelasio, Selawik and Inconsolata, made to match the three families


def face(windows: str, free: str) -> str:
    return str(WIN / windows) if (WIN / windows).exists() else str(FREE / free)


SERIF = face("georgiab.ttf", "Gelasio-Bold.ttf")
SANS = face("segoeui.ttf", "Selawik-Regular.ttf")
SANS_SB = face("seguisb.ttf", "Selawik-Bold.ttf")
SANS_B = face("segoeuib.ttf", "Selawik-Bold.ttf")
MONO = face("consolab.ttf", "Inconsolata-Bold.ttf")
MONO_R = face("consola.ttf", "Inconsolata-Regular.ttf")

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


def canvas(w, h):
    img = Image.new("RGBA", (w, h), BG + (255,))
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dl = ImageDraw.Draw(layer)
    dl.ellipse((int(w * 0.74), int(-h * 0.34), int(w * 1.16), int(h * 0.52)), fill=(255, 228, 218, 160))
    dl.ellipse((-int(w * 0.12), int(h * 0.72), int(w * 0.26), int(h * 1.35)), fill=(233, 243, 240, 160))
    dl.ellipse((int(w * 0.86), int(h * 0.56), int(w * 1.14), int(h * 1.04)), fill=(244, 241, 234, 190))
    img.alpha_composite(layer)
    return img


def logo(d, x, y, s):
    d.rounded_rectangle((x, y, x + s, y + s), radius=int(s * 0.24), fill=ACCENT)
    k = s / 30.0
    d.polygon([(x + 8 * k, y + 21 * k), (x + 22 * k, y + 21 * k), (x + 20 * k, y + 16 * k), (x + 10 * k, y + 16 * k)], fill=PAPER)
    d.polygon([(x + 12 * k, y + 16 * k), (x + 15 * k, y + 8 * k), (x + 18 * k, y + 16 * k)], fill=PAPER)


def chrome(img, label_badge, idx, total):
    d = ImageDraw.Draw(img)
    w, h = img.size
    logo(d, 64, 42, 54)
    d.text((134, 40), "Forgia", font=font(SERIF, 36), fill=INK)
    d.text((136, 82), "ODOO HOSTING · OPEN SOURCE · 100% FREE", font=font(SANS_B, 15), fill=MUTED)
    f = font(SANS_B, 17)
    tw = d.textlength(label_badge, font=f)
    x1 = w - 64
    x0 = x1 - tw - 44
    d.rounded_rectangle((x0, 50, x1, 88), radius=19, fill=PAPER, outline=LINE, width=2)
    d.text((x0 + 22, 57), label_badge, font=f, fill=ACCENT_D)
    d.text((64, h - 52), "forgiash.com  ·  github.com/Forgiash/Forgia", font=font(SANS, 19), fill=MUTED)
    page = f"{idx:02d} / {total:02d}"
    f2 = font(SANS_B, 19)
    d.text((w - 64 - d.textlength(page, font=f2), h - 53), page, font=f2, fill=MUTED)


def pill(d, x, y, text, fnt, bg=PAPER, fg=INK, outline=LINE, pad_x=18, pad_y=9):
    tw = d.textlength(text, font=fnt)
    hh = fnt.size + pad_y * 2
    d.rounded_rectangle((x, y, x + tw + pad_x * 2, y + hh), radius=hh // 2, fill=bg, outline=outline, width=2)
    d.text((x + pad_x, y + pad_y - 1), text, font=fnt, fill=fg)
    return x + tw + pad_x * 2


TOPIC = "EP. 22 · ODOO IS SLOW? FIND THE LINE"
ORANGE = (255, 150, 110)


def window(img, x0, y0, x1, y1, name):
    ln = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(ln).rounded_rectangle((x0, y0 + 12, x1, y1 + 12), radius=24, fill=(13, 19, 25, 40))
    img.alpha_composite(ln)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((x0, y0, x1, y1), radius=24, fill=NIGHT, outline=NIGHT_LINE, width=2)
    for i, col in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        cx = x0 + 30 + i * 20
        d.ellipse((cx - 5, y0 + 21, cx + 5, y0 + 31), fill=col)
    d.text((x0 + 100, y0 + 16), name, font=font(MONO_R, 18), fill=(139, 152, 166))
    d.line((x0, y0 + 48, x1, y0 + 48), fill=NIGHT_LINE, width=2)
    return d


def curve(d, x0, y0, x1, y1, width=4):
    """The response time of the story: flat, then a step up."""
    ys = [.80, .77, .81, .78, .80, .76, .79, .22, .26, .20, .25, .21, .24]
    pts = [(x0 + (x1 - x0) * i / (len(ys) - 1), y0 + (y1 - y0) * y) for i, y in enumerate(ys)]
    for k in range(4):
        yy = y0 + (y1 - y0) * k / 3
        d.line((x0, yy, x1, yy), fill=NIGHT_LINE, width=1)
    d.line(pts, fill=ACCENT, width=width, joint="curve")


def make_title():
    img = canvas(W, H)
    chrome(img, TOPIC, 1, 3)
    d = ImageDraw.Draw(img)
    d.text((80, 178), "TUTORIAL · EPISODE 22 · NEW IN FORGIA 1.3", font=font(SANS_B, 21), fill=ACCENT_D)
    d.text((80, 228), "Odoo is slow?", font=font(SERIF, 66), fill=INK)
    d.text((80, 310), "Find the line.", font=font(SERIF, 66), fill=ACCENT)
    para(d, 80, 426, "The Monitoring charts show when a branch got slow. The profiler records what Odoo is doing and points to the line of code that takes the time.", font(SANS, 25), SOFT, 820, 36)
    x = 80
    for t in ["Requests", "Errors", "Response time", "Profiler"]:
        x = pill(d, x, 574, t, font(SANS_SB, 19)) + 10
    x0, y0, x1, y1 = 976, 196, 1540, 650
    d = window(img, x0, y0, x1, y1, "main · Monitoring")
    d.text((x0 + 30, y0 + 68), "Response time", font=font(MONO, 18), fill=(236, 240, 245))
    f = font(MONO_R, 17)
    d.text((x1 - 28 - d.textlength("200 to 650 ms", font=f), y0 + 69), "200 to 650 ms", font=f, fill=RED)
    curve(d, x0 + 30, y0 + 108, x1 - 30, y0 + 268)
    d.line((x0, y0 + 300, x1, y0 + 300), fill=NIGHT_LINE, width=2)
    y = y0 + 322
    for left, right, col in [("Waiting for the database", "73%", GREEN), ("_delivery_rate", "59%", ORANGE), ("stock_picking.py", "line 61", ORANGE)]:
        d.ellipse((x0 + 30, y + 5, x0 + 42, y + 17), fill=col)
        d.text((x0 + 56, y), left, font=font(MONO, 18), fill=(236, 240, 245))
        d.text((x1 - 28 - d.textlength(right, font=f), y + 1), right, font=f, fill=col)
        y += 42
    img.convert("RGB").save(OUT_TITLE, "PNG")


KEY, STR, TXT, DIM = (255, 150, 110), (150, 220, 170), (226, 232, 238), (110, 122, 135)
BEFORE = [
    (58, "def _delivery_rate(self):", ""),
    (59, '    Rate = self.env["acme.delivery.rate"]', ""),
    (60, "    for move in self.move_ids:", ""),
    (61, "        rate = Rate.search([", "x"),
    (62, '            ("category_id", "=", move.product_id.categ_id.id),', "x"),
    (63, "        ], limit=1)", "x"),
    (64, "        move.delivery_cost = rate.price * move.product_uom_qty", ""),
]
AFTER = [
    (58, "def _delivery_rate(self):", ""),
    (59, '    Rate = self.env["acme.delivery.rate"]', ""),
    (60, "    rates = Rate.search([", "+"),
    (61, '        ("category_id", "in", self.move_ids.product_id.categ_id.ids),', "+"),
    (62, "    ])", "+"),
    (63, "    price = {r.category_id: r.price for r in rates}", "+"),
    (64, "    for move in self.move_ids:", ""),
    (65, "        cost = price.get(move.product_id.categ_id, 0.0)", "+"),
    (66, "        move.delivery_cost = cost * move.product_uom_qty", ""),
]


def code(d, x, y, line):
    """Python in three colours."""
    import re
    f = font(MONO_R, 25)
    for tok in re.findall(r'"[^"]*"|\w+|\s+|.', line):
        col = STR if tok[0] == '"' else KEY if tok in ("def", "for", "in", "self") else TXT
        d.text((x, y), tok, font=f, fill=col)
        x += d.textlength(tok, font=f)


def make_fix():
    for path, rows, head, sub, tag, col in [
        (OUT_FIX[0], BEFORE, "One search per product.", "A search inside the loop: a delivery with 80 products asks the database 80 times.", "BEFORE", RED),
        (OUT_FIX[1], AFTER, "One search for all.", "The same rates, read once before the loop. Then staging, then production.", "AFTER", GREEN),
    ]:
        img = canvas(W, H)
        chrome(img, TOPIC, 2, 3)
        d = ImageDraw.Draw(img)
        d.text((80, 138), "THE FIX", font=font(SANS_B, 21), fill=ACCENT_D)
        d.text((80, 172), head, font=font(SERIF, 58), fill=INK)
        para(d, 80, 258, sub, font(SANS, 26), SOFT, 1400, 36)
        d = window(img, 80, 322, 1520, 812, "acme_delivery/models/stock_picking.py")
        f = font(MONO, 18)
        d.text((1492 - d.textlength(tag, font=f), 338), tag, font=f, fill=col)
        y = 390
        for n, line, mark in rows:
            if mark:
                d.rectangle((82, y - 6, 1518, y + 38), fill=(58, 28, 27) if mark == "x" else (20, 48, 38))
                d.rectangle((82, y - 6, 88, y + 38), fill=col)
            d.text((112, y), str(n), font=font(MONO_R, 25), fill=col if mark else DIM)
            code(d, 172, y, line)
            y += 44
        img.convert("RGB").save(path, "PNG")


def make_end():
    img = canvas(W, H)
    chrome(img, TOPIC, 3, 3)
    d = ImageDraw.Draw(img)
    d.text((80, 170), "THANK YOU FOR WATCHING", font=font(SANS_B, 21), fill=ACCENT_D)
    d.text((80, 208), "Measured, not guessed.", font=font(SERIF, 66), fill=INK)
    d.text((80, 310), "Open source · 100% free · the code is on GitHub.", font=font(SANS_SB, 31), fill=ACCENT_D)
    cards = [
        ("Get started", "forgiash.com/en/install.html", "Install Forgia in four commands on your Linux VPS or NAS."),
        ("All tutorials", "forgiash.com/video.html", "The whole Forgia video series, with subtitles in four languages."),
        ("Source code", "github.com/Forgiash/Forgia", "Open source: read it, download it, adapt it."),
    ]
    cw, gx, y0 = 458, 24, 430
    for i, (title, link, desc) in enumerate(cards):
        cx = 80 + i * (cw + gx)
        d.rounded_rectangle((cx, y0, cx + cw, y0 + 250), radius=20, fill=PAPER, outline=LINE, width=2)
        d.ellipse((cx + 28, y0 + 28, cx + 48, y0 + 48), fill=ACCENT)
        d.text((cx + 60, y0 + 25), title, font=font(SANS_B, 28), fill=INK)
        d.text((cx + 28, y0 + 88), link, font=font(MONO, 19), fill=ACCENT_D)
        para(d, cx + 28, y0 + 136, desc, font(SANS, 22), SOFT, cw - 56, 31)
    pill(d, 80, 738, "Install Forgia · forgiash.com/en/install.html", font(SANS_SB, 24), bg=NIGHT, fg=PAPER, outline=NIGHT, pad_x=26, pad_y=14)
    img.convert("RGB").save(OUT_END, "PNG")


def make_thumb():
    w, h = 1280, 720
    img = Image.new("RGBA", (w, h), BG + (255,))
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dl = ImageDraw.Draw(layer)
    dl.ellipse((900, -250, 1600, 450), fill=(255, 228, 218, 170))
    dl.ellipse((-200, 520, 320, 1040), fill=(233, 243, 240, 170))
    dl.ellipse((1000, 420, 1500, 920), fill=(244, 241, 234, 200))
    img.alpha_composite(layer)
    d = ImageDraw.Draw(img)
    logo(d, 64, 52, 62)
    d.text((142, 48), "Forgia", font=font(SERIF, 46), fill=INK)
    d.text((144, 100), "TUTORIAL · EP. 22 · MONITORING AND PROFILER", font=font(SANS_B, 17), fill=MUTED)
    d.text((64, 172), "Odoo is slow?", font=font(SERIF, 80), fill=INK)
    d.text((64, 270), "Find the line.", font=font(SERIF, 80), fill=ACCENT)
    d.text((66, 400), "When it got slow, and which line of code is to blame", font=font(SANS_SB, 24), fill=SOFT)
    x = 64
    for t in ["Requests", "Errors", "Response time", "Profiler"]:
        x = pill(d, x, 464, t, font(SANS_SB, 21), pad_x=18, pad_y=11) + 10
    d = window(img, 780, 220, 1230, 610, "main · Response time")
    curve(d, 806, 292, 1204, 480, 6)
    d.text((806, 520), "stock_picking.py", font=font(MONO, 24), fill=(236, 240, 245))
    f = font(MONO, 24)
    d.text((1204 - d.textlength("line 61", font=f), 520), "line 61", font=f, fill=ORANGE)
    d.text((806, 558), "_delivery_rate · 59% of the work", font=font(MONO_R, 20), fill=(139, 152, 166))
    EP.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(OUT_THUMB, "PNG")


def make_silence(path: Path, seconds: float):
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", f"{seconds:.3f}", "-c:a", "pcm_s16le", str(path)])


def scene_voice(scene: str, timings: dict, out_wav: Path, tmp: Path):
    sentences = timings["scenes"][scene]["sentences"]
    parts = []
    lead_wav = tmp / "sil_lead.wav"
    gap_wav = tmp / "sil_gap.wav"
    tail_wav = tmp / "sil_tail.wav"
    make_silence(lead_wav, LEAD)
    make_silence(gap_wav, GAP)
    make_silence(tail_wav, TAIL)
    parts.append(lead_wav)
    marks = []
    t = LEAD
    for i, s in enumerate(sentences):
        marks.append((t, t + s["dur"], s["text"]))
        wav = tmp / f"{scene}_{i+1}.wav"
        run(["ffmpeg", "-y", "-i", str(VO / s["file"]), "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(wav)])
        parts.append(wav)
        if i < len(sentences) - 1:
            parts.append(gap_wav)
        t += s["dur"] + (GAP if i < len(sentences) - 1 else 0)
    parts.append(tail_wav)
    lst = tmp / f"{scene}_audio_list.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts), encoding="utf-8")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c:a", "pcm_s16le", str(out_wav)])
    return marks, duration(out_wav)


def scene_video_still(png: Path, wav: Path, out: Path, dur: float):
    run(["ffmpeg", "-y", "-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.3f}", "-i", str(png), "-i", str(wav),
         "-vf", f"scale={W}:{H},fps={FPS},format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
         "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2", "-t", f"{dur:.3f}", str(out)])


def scene_video_two(pngs, switch: float, wav: Path, out: Path, dur: float):
    """Two stills with a short cross-fade at `switch` seconds."""
    run(["ffmpeg", "-y", "-loop", "1", "-framerate", str(FPS), "-t", f"{switch + 0.4:.3f}", "-i", str(pngs[0]),
         "-loop", "1", "-framerate", str(FPS), "-t", f"{dur - switch + 0.4:.3f}", "-i", str(pngs[1]), "-i", str(wav),
         "-filter_complex", f"[0:v][1:v]xfade=transition=fade:duration=0.4:offset={switch:.3f},fps={FPS},format=yuv420p[v]",
         "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-r", str(FPS),
         "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2", "-t", f"{dur:.3f}", str(out)])


def scene_video_clip(clip: Path, start: float, wav: Path, out: Path, dur: float):
    if start < 0:
        start = 0
    avail = max(0.05, duration(clip) - start)
    use = min(dur, avail)
    extra = max(0.0, dur - use)
    vf = f"[0:v]fps={FPS},scale={W}:{H}:flags=lanczos,setsar=1,format=yuv420p"
    if extra > 0.01:
        vf += f",tpad=stop_mode=clone:stop_duration={extra + 0.5:.3f}"
    vf += "[v]"
    run(["ffmpeg", "-y", "-ss", f"{start:.3f}", "-t", f"{use:.3f}", "-i", str(clip), "-i", str(wav),
         "-filter_complex", vf, "-map", "[v]", "-map", "1:a",
         "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS),
         "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2", "-t", f"{dur:.3f}", str(out)])


def main():
    EP.mkdir(parents=True, exist_ok=True)
    BUILD.mkdir(parents=True, exist_ok=True)
    timings = json.loads((VO / "timings.json").read_text(encoding="utf-8"))
    rec = json.loads((REC / "rec.json").read_text(encoding="utf-8"))

    make_title()
    make_fix()
    make_end()
    make_thumb()

    tmp = BUILD / "audio"
    tmp.mkdir(exist_ok=True)
    scenes_out = []
    cues = []
    T = 0.0

    for name in SCENES:
        wav = tmp / f"{name}.wav"
        marks, d = scene_voice(name, timings, wav, tmp)
        out = BUILD / f"{name}.mp4"
        if name == "fix":
            scene_video_two(OUT_FIX, marks[1][0] - 0.3, wav, out, d)
            kind = "two stills"
        elif name in ("title", "end"):
            scene_video_still({"title": OUT_TITLE, "end": OUT_END}[name], wav, out, d)
            kind = "still"
        else:
            clip = Path(rec[name]["video"])
            start = rec[name]["lead"] - 0.18
            scene_video_clip(clip, start, wav, out, d)
            kind = f"clip (from {name} @ {start:.2f}s)"
        for a, b, txt in marks:
            cues.append((T + a, T + b, txt))
        scenes_out.append(out)
        print(f"{name:10s} {kind:34s} {d:5.2f}s  starts at {T:6.2f}")
        T += d

    lst = BUILD / "concat.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in scenes_out), encoding="utf-8")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", "-movflags", "+faststart", str(OUT_MP4)])
    print(f"VIDEO: {OUT_MP4}  {duration(OUT_MP4):.1f}s  {OUT_MP4.stat().st_size / 1e6:.2f} MB")

    with OUT_SRT.open("w", encoding="utf-8", newline="\n") as f:
        for n, (a, b, txt) in enumerate(cues, 1):
            f.write(f"{n}\n{fmt_ts(a)} --> {fmt_ts(b)}\n{txt}\n\n")
    base_srt = WORK / "ep22_base.srt"
    with base_srt.open("w", encoding="utf-8", newline="\n") as f:
        for n, (a, b, txt) in enumerate(cues, 1):
            f.write(f"{n}\n{fmt_ts(a)} --> {fmt_ts(b)}\n{txt}\n\n")
    print(f"SRT:   {OUT_SRT}  ({len(cues)} cues)")
    print(f"THUMB: {OUT_THUMB}")


if __name__ == "__main__":
    main()
