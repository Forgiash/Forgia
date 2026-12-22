#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Assemble Episode 1: real recordings + English voice-over -> final MP4 + SRT + thumbnail.

Inputs (produced by make_vo.py and tools/recorder/record_ep01.mjs):
  _work/vo/timings.json, _work/vo/<scene>_<n>.mp3
  _work/rec/rec.json, _work/rec/*.webm

Outputs:
  ep01-installazione/ep01-install-forgia.mp4   (1600x900, H.264 + AAC)
  ep01-installazione/ep01-install-forgia.srt
  ep01-installazione/thumbnail.png
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

VIDEO_ROOT = Path(__file__).resolve().parent.parent
WORK = VIDEO_ROOT / "_work"
VO = WORK / "vo"
REC = WORK / "rec"
EP = VIDEO_ROOT / "ep01-installazione"
BUILD = WORK / "build"
OUT_MP4 = EP / "ep01-install-forgia.mp4"
OUT_SRT = EP / "ep01-install-forgia.srt"
OUT_THUMB = EP / "thumbnail.png"
OUT_TITLE = WORK / "card_title.png"
OUT_END = WORK / "card_end.png"

W, H = 1600, 900
FPS = 30
LEAD = 0.35
GAP = 0.28
TAIL = 0.8

BG = (251, 250, 247)
INK = (20, 26, 32)
SOFT = (61, 70, 80)
MUTED = (107, 114, 128)
LINE = (229, 224, 214)
ACCENT = (255, 74, 28)
ACCENT_D = (217, 58, 16)
ACCENT_SOFT = (255, 240, 234)
TEAL = (15, 118, 110)
TEAL_SOFT = (230, 244, 241)
NIGHT = (13, 19, 25)
NIGHT_LINE = (38, 49, 60)
PAPER = (255, 255, 255)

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


# ------------------------------------------------------------------ cards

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
    for i, line in enumerate(wrap(d, text, fnt, max_w)):
        d.text((x, y + i * lh), line, font=fnt, fill=fill)
    return y + len(wrap(d, text, fnt, max_w)) * lh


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


def chrome(img, idx, total):
    d = ImageDraw.Draw(img)
    w, h = img.size
    logo(d, 64, 42, 54)
    d.text((134, 40), "Forgia", font=font(SERIF, 36), fill=INK)
    d.text((136, 82), "ODOO HOSTING · OPEN SOURCE · 100% FREE", font=font(SANS_B, 15), fill=MUTED)
    label = "EP. 01 · INSTALLATION"
    f = font(SANS_B, 17)
    tw = d.textlength(label, font=f)
    x1 = w - 64
    x0 = x1 - tw - 44
    d.rounded_rectangle((x0, 50, x1, 88), radius=19, fill=PAPER, outline=LINE, width=2)
    d.text((x0 + 22, 57), label, font=f, fill=ACCENT_D)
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


def draw_check(d, x, y, size, color, width=4):
    d.line([(x, y + size * 0.52), (x + size * 0.36, y + size * 0.88), (x + size, y + size * 0.08)], fill=color, width=width, joint="curve")


def terminal(img, box, title, radius=22):
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    ln = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(ln).rounded_rectangle((x0, y0 + 12, x1, y1 + 12), radius=radius, fill=(13, 19, 25, 40))
    img.alpha_composite(ln)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(box, radius=radius, fill=NIGHT, outline=NIGHT_LINE, width=2)
    for i, col in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        cx = x0 + 28 + i * 22
        d.ellipse((cx - 6, y0 + 21, cx + 6, y0 + 33), fill=col)
    d.text((x0 + 104, y0 + 15), title, font=font(MONO_R, 19), fill=(139, 152, 166))
    d.line((x0, y0 + 48, x1, y0 + 48), fill=NIGHT_LINE, width=2)
    return d


def make_title():
    img = canvas(W, H)
    chrome(img, 1, 7)
    d = ImageDraw.Draw(img)
    d.text((80, 184), "TUTORIAL · INSTALLATION", font=font(SANS_B, 21), fill=ACCENT_D)
    d.text((80, 222), "Install Forgia", font=font(SERIF, 96), fill=INK)
    d.text((80, 330), "in 4 commands", font=font(SERIF, 96), fill=ACCENT)
    para(d, 80, 464, "Open source Odoo hosting, 100% free, on your own Linux VPS. Production, staging and development, backups and automatic HTTPS.", font(SANS, 27), SOFT, 760, 38)
    x = 80
    for t in ["Linux VPS", "Docker", "Automatic HTTPS", "Four commands"]:
        x = pill(d, x, 602, t, font(SANS_SB, 20)) + 12

    d2 = terminal(img, (896, 196, 1536, 668), "root@vps  ~")
    y = 196 + 78
    for cmd in ["scp forgia.tar.gz root@IP:/root/", "ssh root@IP", "sh install-vps.sh you@email.com"]:
        d2.text((930, y), "$ ", font=font(MONO, 24), fill=TEAL)
        d2.text((958, y), cmd, font=font(MONO, 24), fill=(236, 240, 245))
        y += 50
    y += 4
    d2.line((930, y, 1500, y), fill=NIGHT_LINE, width=2)
    y += 22
    draw_check(d2, 930, y + 3, 24, (120, 220, 160), 4)
    d2.text((966, y), "Forgia is ready", font=font(MONO, 26), fill=(120, 220, 160))
    y += 42
    d2.text((930, y), "https://193-45-67-89.sslip.io", font=font(MONO_R, 22), fill=(139, 200, 235))
    img.convert("RGB").save(OUT_TITLE, "PNG", optimize=True)


def make_end():
    img = canvas(W, H)
    chrome(img, 7, 7)
    d = ImageDraw.Draw(img)
    d.text((80, 170), "NEXT STEPS", font=font(SANS_B, 21), fill=ACCENT_D)
    d.text((80, 208), "Forgia is ready.", font=font(SERIF, 86), fill=INK)
    d.text((80, 330), "Open source · 100% free · the code is on GitHub.", font=font(SANS_SB, 31), fill=ACCENT_D)
    cards = [
        ("Installation guide", "forgiash.com/install.html", "Commands to copy, requirements, API and security checklist."),
        ("PDF manuals", "EN · IT · ES · FR", "Every feature, explained in four languages."),
        ("Source code", "github.com/Forgiash/Forgia", "Open source: read it, download it, adapt it."),
    ]
    cw, gx, y0 = 458, 24, 430
    for i, (title, link, desc) in enumerate(cards):
        cx = 80 + i * (cw + gx)
        d.rounded_rectangle((cx, y0 + 8, cx + cw, y0 + 8 + 250), radius=20, fill=(20, 26, 32, 18))
        d.rounded_rectangle((cx, y0, cx + cw, y0 + 250), radius=20, fill=PAPER, outline=LINE, width=2)
        d.ellipse((cx + 28, y0 + 28, cx + 48, y0 + 48), fill=ACCENT)
        d.text((cx + 60, y0 + 25), title, font=font(SANS_B, 28), fill=INK)
        d.text((cx + 28, y0 + 88), link, font=font(MONO, 21), fill=ACCENT_D)
        para(d, cx + 28, y0 + 136, desc, font(SANS, 22), SOFT, cw - 56, 31)
    pill(d, 80, 738, "Next episode · First project and deploy from GitHub", font(SANS_SB, 24), bg=NIGHT, fg=PAPER, outline=NIGHT, pad_x=26, pad_y=14)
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
    d.text((144, 100), "TUTORIAL · EP. 01 · INSTALLATION", font=font(SANS_B, 18), fill=MUTED)
    d.text((64, 186), "Install Forgia", font=font(SERIF, 104), fill=INK)
    d.text((64, 300), "in 4 commands", font=font(SERIF, 104), fill=ACCENT)
    d.text((66, 452), "Open source Odoo hosting · on your VPS · 100% free", font=font(SANS_SB, 28), fill=SOFT)
    x = 64
    for t in ["Linux VPS", "Docker", "Automatic HTTPS"]:
        x = pill(d, x, 540, t, font(SANS_SB, 25), pad_x=24, pad_y=12) + 14
    d.rounded_rectangle((886, 470, 1218, 656), radius=20, fill=NIGHT, outline=NIGHT_LINE, width=2)
    d.text((908, 490), "root@vps ~", font=font(MONO_R, 20), fill=(139, 152, 166))
    d.text((908, 530), "$ scp forgia.tar.gz …", font=font(MONO, 23), fill=(236, 240, 245))
    d.text((908, 564), "$ ssh root@IP", font=font(MONO, 23), fill=(236, 240, 245))
    d.text((908, 598), "$ sh install-vps.sh …", font=font(MONO, 23), fill=(236, 240, 245))
    draw_check(d, 910, 636, 22, (120, 220, 160), 4)
    d.text((942, 632), "ready", font=font(MONO, 23), fill=(120, 220, 160))
    EP.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(OUT_THUMB, "PNG", optimize=True)


# ------------------------------------------------------------------ audio

def make_silence(path: Path, seconds: float):
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", f"{seconds:.3f}",
         "-c:a", "pcm_s16le", str(path)])


def scene_voice(scene: str, timings: dict, out_wav: Path, tmp: Path):
    """lead silence + sentences (mp3 -> wav) with gaps + tail silence -> one wav. Returns sentence timings."""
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


def scene_video_clip(clip: Path, start: float, max_dur: float, wav: Path, out: Path, dur: float):
    """Cut [start, start+dur] from clip; if the clip is shorter, hold the last frame."""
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
    make_end()
    make_thumb()

    tmp = BUILD / "audio"
    tmp.mkdir(exist_ok=True)
    scenes_out = []
    cues = []
    T = 0.0

    def add_still(name, png):
        nonlocal T
        wav = tmp / f"{name}.wav"
        marks, d = scene_voice(name, timings, wav, tmp)
        out = BUILD / f"{name}.mp4"
        scene_video_still(png, wav, out, d)
        for a, b, txt in marks:
            cues.append((T + a, T + b, txt))
        scenes_out.append(out)
        print(f"{name:15s} still   {d:5.2f}s")
        T += d

    def add_clip(name, name_vo, clip_key, start_rel, dur_override=None, cut_end=None):
        """start_rel: seconds after the 'ready' mark (lead) in the recording; clip length = voice length."""
        nonlocal T
        wav = tmp / f"{name_vo}.wav"
        marks, d = scene_voice(name_vo, timings, wav, tmp)
        if dur_override is not None:
            d = dur_override
        start = rec[clip_key]["lead"] + start_rel - 0.18  # small pre-roll before the voice
        clip = Path(rec[clip_key]["video"])
        out = BUILD / f"{name}.mp4"
        scene_video_clip(clip, start, d, wav, out, d)
        for a, b, txt in marks:
            if a < d:
                cues.append((T + a, T + min(b, d), txt))
        scenes_out.append(out)
        print(f"{name:15s} clip    {d:5.2f}s  (from {clip_key} @ {start:.2f}s)")
        T += d

    # 1. title card
    add_still("title", OUT_TITLE)

    # 2-4. real recordings of the website
    add_clip("site_need", "site_need", "site_need", 0.0)
    add_clip("site_commands", "site_commands", "site_commands", 0.0)
    add_clip("site_domain", "site_domain", "site_domain", 0.0)

    # 5-6. real recording of the console, cut at the moment the projects page appears
    login_wav = tmp / "console_login.wav"
    _, login_d = scene_voice("console_login", timings, login_wav, tmp)
    cut = rec["console"]["cut"]
    login_dur = min(login_d + 0.12, cut + 0.08)
    add_clip("console_login", "console_login", "console", 0.0, dur_override=login_dur)
    # tell scene_voice where to start for console_project: cut point
    proj_start_rel = cut - 0.10
    wav_p = tmp / "console_project.wav"
    marks_p, dur_p = scene_voice("console_project", timings, wav_p, tmp)
    out_p = BUILD / "console_project.mp4"
    scene_video_clip(Path(rec["console"]["video"]), rec["console"]["lead"] + proj_start_rel, dur_p, wav_p, out_p, dur_p)
    for a, b, txt in marks_p:
        cues.append((T + a, T + b, txt))
    scenes_out.append(out_p)
    print(f"{'console_project':15s} clip    {dur_p:5.2f}s  (from console @ {rec['console']['lead'] + proj_start_rel:.2f}s)")
    T += dur_p

    # 7. end card
    add_still("end", OUT_END)

    # concat
    lst = BUILD / "concat.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in scenes_out), encoding="utf-8")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", "-movflags", "+faststart", str(OUT_MP4)])
    print(f"VIDEO: {OUT_MP4}  {duration(OUT_MP4):.1f}s  {OUT_MP4.stat().st_size / 1e6:.2f} MB")

    # subtitles
    with OUT_SRT.open("w", encoding="utf-8", newline="\n") as f:
        for n, (a, b, txt) in enumerate(cues, 1):
            f.write(f"{n}\n{fmt_ts(a)} --> {fmt_ts(b)}\n{txt}\n\n")
    print(f"SRT:   {OUT_SRT}  ({len(cues)} cues)")
    print(f"THUMB: {OUT_THUMB}")


if __name__ == "__main__":
    main()
