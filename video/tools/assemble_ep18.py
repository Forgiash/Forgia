#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Assemble Episode 18 ("The build failed, now what? Read the log, copy it, fix, rebuild").

Inputs: _work/vo_ep18/timings.json + mp3s, _work/rec_ep18/rec.json + scene webms
Outputs in ep18-build-failed/: ep18-build-failed.mp4, .srt (English), thumbnail.png
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

VIDEO_ROOT = Path(__file__).resolve().parent.parent
WORK = VIDEO_ROOT / "_work"
VO = WORK / "vo_ep18"
REC = WORK / "rec_ep18"
EP = VIDEO_ROOT / "ep18-build-failed"
BUILD = WORK / "build_ep18"
OUT_MP4 = EP / "ep18-build-failed.mp4"
OUT_SRT = EP / "ep18-build-failed.srt"
OUT_THUMB = EP / "thumbnail.png"
OUT_TITLE = WORK / "ep18_card_title.png"
OUT_END = WORK / "ep18_card_end.png"

W, H = 1600, 900
FPS = 30
LEAD = 0.35
GAP = 0.28
TAIL = 0.8
FIX1 = WORK / "ep18_card_fix1.png"
FIX2 = WORK / "ep18_card_fix2.png"
FIX3 = WORK / "ep18_card_fix3.png"
SEQUENCE = [("title", "card", OUT_TITLE), ("read", "clip", None), ("fix1", "card", FIX1), ("fail2", "clip", None), ("fix2", "card", FIX2), ("fail3", "clip", None), ("fix3", "card", FIX3), ("green", "clip", None), ("end", "card", OUT_END)]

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
ERR = (255, 110, 100)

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


def make_title():
    img = canvas(W, H)
    chrome(img, "EP. 18 · THE BUILD FAILED, NOW WHAT?", 1, 3)
    d = ImageDraw.Draw(img)
    d.text((80, 178), "TUTORIAL · EPISODE 18", font=font(SANS_B, 21), fill=ACCENT_D)
    d.text((80, 228), "The build failed.", font=font(SERIF, 64), fill=INK)
    d.text((80, 308), "Now what?", font=font(SERIF, 66), fill=ACCENT)
    para(d, 80, 426, "Read the log from the bottom, copy it with one click, fix the cause and rebuild: three classic errors on a development branch, from a missing Python library to a wrong field in a view and a missing Odoo dependency.", font(SANS, 25), SOFT, 840, 36)
    x = 80
    for t in ["Read the log", "Copy the log", "Fix the code", "Rebuild"]:
        x = pill(d, x, 574, t, font(SANS_SB, 19)) + 10

    x0, y0, x1, y1 = 976, 196, 1540, 650
    ln = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(ln).rounded_rectangle((x0, y0 + 12, x1, y1 + 12), radius=24, fill=(13, 19, 25, 40))
    img.alpha_composite(ln)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((x0, y0, x1, y1), radius=24, fill=NIGHT, outline=NIGHT_LINE, width=2)
    for i, col in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        cx = x0 + 30 + i * 20
        d.ellipse((cx - 5, y0 + 21, cx + 5, y0 + 31), fill=col)
    d.text((x0 + 100, y0 + 16), "feature/invoicing · build log", font=font(MONO_R, 18), fill=(139, 152, 166))
    d.line((x0, y0 + 48, x1, y0 + 48), fill=NIGHT_LINE, width=2)
    rows = [
        ("No module named stdnum", "fix 1", ERR),
        ("ParseError near line 12", "fix 2", ERR),
        ("missing dependency", "fix 3", ERR),
        ("Build finished", "success", GREEN),
    ]
    y = y0 + 84
    for left, right, col in rows:
        d.ellipse((x0 + 30, y + 8, x0 + 42, y + 20), fill=col)
        d.text((x0 + 56, y), left, font=font(MONO, 18), fill=(236, 240, 245))
        f = font(MONO_R, 17)
        d.text((x1 - 28 - d.textlength(right, font=f), y + 2), right, font=f, fill=col)
        y += 82
    img.convert("RGB").save(OUT_TITLE, "PNG", optimize=True)


def make_fix(path, kicker, headline, sub, term_title, rows):
    img = canvas(W, H)
    chrome(img, "EP. 18 · THE BUILD FAILED, NOW WHAT?", 2, 3)
    d = ImageDraw.Draw(img)
    d.text((80, 170), kicker, font=font(SANS_B, 21), fill=ACCENT_D)
    d.text((80, 214), headline, font=font(SERIF, 58), fill=INK)
    para(d, 80, 310, sub, font(SANS, 25), SOFT, 1420, 34)
    x0, y0, x1, y1 = 80, 392, 1520, 772
    ln = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(ln).rounded_rectangle((x0, y0 + 12, x1, y1 + 12), radius=24, fill=(13, 19, 25, 40))
    img.alpha_composite(ln)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((x0, y0, x1, y1), radius=24, fill=NIGHT, outline=NIGHT_LINE, width=2)
    for i, col in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        cx = x0 + 30 + i * 20
        d.ellipse((cx - 5, y0 + 21, cx + 5, y0 + 31), fill=col)
    d.text((x0 + 100, y0 + 16), term_title, font=font(MONO_R, 18), fill=(139, 152, 166))
    d.line((x0, y0 + 48, x1, y0 + 48), fill=NIGHT_LINE, width=2)
    y = y0 + 72
    for sign, text in rows:
        col = GREEN if sign == "+" else ERR if sign == "-" else (200, 208, 218)
        if sign in "+-":
            d.text((x0 + 30, y), sign, font=font(MONO, 27), fill=col)
        d.text((x0 + 62, y), text, font=font(MONO_R if sign == " " else MONO, 27), fill=col)
        y += 49
    img.convert("RGB").save(path, "PNG", optimize=True)


def make_end():
    img = canvas(W, H)
    chrome(img, "EP. 18 · THE BUILD FAILED, NOW WHAT?", 3, 3)
    d = ImageDraw.Draw(img)
    d.text((80, 170), "THANK YOU FOR WATCHING", font=font(SANS_B, 21), fill=ACCENT_D)
    d.text((80, 208), "Read. Fix. Rebuild.", font=font(SERIF, 66), fill=INK)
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
    img.convert("RGB").save(OUT_END, "PNG", optimize=True)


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
    d.text((144, 100), "TUTORIAL · EP. 18 · THE BUILD FAILED, NOW WHAT?", font=font(SANS_B, 17), fill=MUTED)
    d.text((64, 172), "The build failed.", font=font(SERIF, 66), fill=INK)
    d.text((64, 260), "Now what?", font=font(SERIF, 66), fill=ACCENT)
    d.text((66, 388), "Read the log · copy it · fix the cause · rebuild", font=font(SANS_SB, 22), fill=SOFT)
    x = 64
    for t in ["Build log", "Copy log", "Fix", "Rebuild"]:
        x = pill(d, x, 452, t, font(SANS_SB, 21), pad_x=18, pad_y=11) + 10
    d.rounded_rectangle((852, 396, 1236, 660), radius=20, fill=NIGHT, outline=NIGHT_LINE, width=2)
    d.text((872, 414), "feature/invoicing", font=font(MONO_R, 15), fill=(139, 152, 166))
    y = 458
    for left, right, col in [("no module named stdnum", "fix 1", ERR), ("ParseError line 12", "fix 2", ERR), ("missing acme_core", "fix 3", ERR), ("Build finished", "success", GREEN)]:
        d.ellipse((872, y + 5, 884, y + 17), fill=col)
        d.text((894, y), left, font=font(MONO, 15), fill=(236, 240, 245))
        f = font(MONO_R, 15)
        d.text((1216 - d.textlength(right, font=f), y + 2), right, font=f, fill=col)
        y += 43
    EP.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(OUT_THUMB, "PNG", optimize=True)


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
    make_fix(FIX1, "FIX 1 · A MISSING PYTHON LIBRARY", "Add it to requirements.txt.",
             "At the repository root. Forgia installs the library once, in a project image reused by the next builds.",
             "acme/odoo-addons · requirements.txt",
             [(" ", "# requirements.txt at the repository root"), ("+", "python-stdnum==1.20")])
    make_fix(FIX2, "FIX 2 · A WRONG FIELD IN A VIEW", "Fix the field name in the view.",
             "The model's field is acme_priority; the view asked for acme_prioriti. One letter too many.",
             "acme/odoo-addons · acme_invoicing/views/account_move_views.xml",
             [(" ", "<group name=\"invoice\">"),
              ("-", "  <field name=\"acme_prioriti\" widget=\"priority\"/>"),
              ("+", "  <field name=\"acme_priority\" widget=\"priority\"/>"),
              (" ", "</group>")])
    make_fix(FIX3, "FIX 3 · A MISSING ODOO DEPENDENCY", "Remove the missing dependency.",
             "acme_core is not in the repository nor in Odoo Community: the module only needs account.",
             "acme/odoo-addons · acme_invoicing/__manifest__.py",
             [(" ", "'depends': ["),
              ("-", "    'account', 'acme_core',"),
              ("+", "    'account',"),
              (" ", "],")])
    make_end()
    make_thumb()

    tmp = BUILD / "audio"
    tmp.mkdir(exist_ok=True)
    scenes_out = []
    cues = []
    T = 0.0
    for name, kind, arg in SEQUENCE:
        wav = tmp / f"{name}.wav"
        marks, d = scene_voice(name, timings, wav, tmp)
        out = BUILD / f"{name}.mp4"
        if kind == "card":
            scene_video_still(arg, wav, out, d)
            info = "card"
        else:
            clip = Path(rec[name]["video"])
            start = rec[name]["lead"] - 0.18
            scene_video_clip(clip, start, wav, out, d)
            info = f"clip (from {name} @ {start:.2f}s)"
        for a, b, txt in marks:
            cues.append((T + a, T + b, txt))
        scenes_out.append(out)
        print(f"{name:10s} {info:34s} {d:5.2f}s  starts at {T:6.2f}")
        T += d

    lst = BUILD / "concat.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in scenes_out), encoding="utf-8")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", "-movflags", "+faststart", str(OUT_MP4)])
    print(f"VIDEO: {OUT_MP4}  {duration(OUT_MP4):.1f}s  {OUT_MP4.stat().st_size / 1e6:.2f} MB")

    with OUT_SRT.open("w", encoding="utf-8", newline="\n") as f:
        for n, (a, b, txt) in enumerate(cues, 1):
            f.write(f"{n}\n{fmt_ts(a)} --> {fmt_ts(b)}\n{txt}\n\n")
    base_srt = WORK / "ep18_base.srt"
    with base_srt.open("w", encoding="utf-8", newline="\n") as f:
        for n, (a, b, txt) in enumerate(cues, 1):
            f.write(f"{n}\n{fmt_ts(a)} --> {fmt_ts(b)}\n{txt}\n\n")
    print(f"SRT:   {OUT_SRT}  ({len(cues)} cues)")
    print(f"THUMB: {OUT_THUMB}")


if __name__ == "__main__":
    main()
