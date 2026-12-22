#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Render the animated "update on the VPS" card for Episode 21 (Scene 4, voice-over "update").

Output: _work/rec_ep21/update.mp4 (1600x900, 30 fps, no audio, 27.03 s) aligned to the scene
timeline (t=0 is the start of the scene audio track, which already includes its lead).
It also adds the "update" entry (lead 0.18 so the clip starts at 0) to _work/rec_ep21/rec.json.
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

from PIL import ImageDraw

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import assemble_ep21 as A  # noqa: E402

W, H, FPS = A.W, A.H, A.FPS
WORK = A.WORK
REC = WORK / "rec_ep21"
OUT = REC / "update.mp4"
DUR = 27.03

CHECK = (30, 150, 85)
WARM = (255, 243, 238)

# timeline (seconds on the scene audio track)
S1_END, S2_START, S2_END, S3_START = 12.95, 13.23, 20.81, 21.09

LINES = [
    # (kind, text, start_reveal, end_reveal)
    ("comment", "# on the VPS, in the Forgia folder", 0.6, 1.9),
    ("cmd", "cp /srv/forgia/forgia.db /root/forgia.db.bak", 2.1, 4.6),
    ("comment", "# install the new files", 5.4, 6.5),
    ("cmd", "tar xzf forgia.tar.gz -C /tmp", 6.7, 8.2),
    ("cmd", "cp -a /tmp/forgia-backend/. /path/forgia-backend/", 8.6, 11.2),
    ("cmd", "cd /path/forgia-backend", 13.5, 14.8),
    ("cmd", "docker compose up -d --build", 15.3, 17.3),
]
BASE = A.canvas(W, H).convert("RGB")


def tick(d, cx, cy, r=14, fill=CHECK):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fill)
    d.line((cx - 6, cy, cx - 1, cy + 5, cx + 7, cy - 5), fill=(255, 255, 255), width=3, joint="curve")


def draw_step(d, x, y, w, h, num, title, desc, active, done):
    fill = WARM if active else A.PAPER
    outline = A.ACCENT if active else A.LINE
    d.rounded_rectangle((x, y, x + w, y + h), radius=18, fill=fill, outline=outline, width=3 if active else 2)
    d.ellipse((x + 22, y + 22, x + 58, y + 58), fill=A.ACCENT if active else A.LINE)
    f = A.font(A.SANS_B, 20)
    tw = d.textlength(str(num), font=f)
    d.text((x + 40 - tw / 2, y + 28), str(num), font=f, fill=(255, 255, 255) if active else A.SOFT)
    d.text((x + 76, y + 22), title, font=A.font(A.SANS_B, 25), fill=A.INK)
    A.para(d, x + 76, y + 62, desc, A.font(A.SANS, 19), A.SOFT, w - 110, 25)
    if done and not active:
        tick(d, x + w - 32, y + 40, 15)


def render(t: float):
    img = BASE.copy()
    d = ImageDraw.Draw(img)
    A.chrome(img, "EP. 21 · UPDATING FORGIA SAFELY: BACKUP, UPDATE, CHECKS", 2, 3)
    d = ImageDraw.Draw(img)

    # ----- left column: title + three steps
    d.text((80, 160), "TUTORIAL · EPISODE 21", font=A.font(A.SANS_B, 20), fill=A.ACCENT_D)
    d.text((80, 198), "The update on the VPS.", font=A.font(A.SERIF, 56), fill=A.INK)
    d.text((80, 266), "Three steps, no data lost.", font=A.font(A.SERIF, 42), fill=A.ACCENT)

    c1 = 0.5 <= t < S1_END
    c2 = S2_START <= t < 17.8
    c3 = 17.9 <= t < S3_START
    draw_step(d, 80, 350, 684, 134, 1, "Save the console database",
              "forgia.db holds the history of projects, builds and backups.",
              c1, t >= S2_START)
    draw_step(d, 80, 500, 684, 134, 2, "Install the new files",
              "unpack forgia.tar.gz, copy them over the old ones, rebuild the containers.",
              c2, t >= 17.9)
    draw_step(d, 80, 650, 684, 134, 3, "On Windows: installa-forgia.cmd",
              "does everything in one go and keeps the settings; on a NAS, rerun install-nas.sh.",
              c3, t >= S3_START + 0.1)

    # ----- right column: terminal
    tx, ty, tw, th = 796, 150, 744, 446
    d.rounded_rectangle((tx, ty, tx + tw, ty + th), radius=20, fill=A.NIGHT, outline=A.NIGHT_LINE, width=2)
    for i, col in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        cx = tx + 28 + i * 20
        d.ellipse((cx - 5, ty + 18, cx + 5, ty + 28), fill=col)
    d.text((tx + 98, ty + 13), "root@vps: ~/forgia-backend", font=A.font(A.MONO_R, 17), fill=(139, 152, 166))
    d.line((tx, ty + 44, tx + tw, ty + 44), fill=A.NIGHT_LINE, width=2)

    f_cmd = A.font(A.MONO, 20)
    f_com = A.font(A.MONO_R, 19)
    lx = tx + 26
    ly = ty + 66
    lh = 46
    prompt_w = d.textlength("$ ", font=f_cmd)
    last_y = None
    typing_now = False
    for i, (kind, text, a, b) in enumerate(LINES):
        y = ly + i * lh
        if t < a:
            break
        k = 1.0 if t >= b else (t - a) / max(0.001, b - a)
        shown = text[: max(1, int(math.ceil(len(text) * min(1.0, k))))]
        # active highlight behind the line being typed or just completed (the current step's line)
        active_line = (
            (i == 1 and 2.0 <= t < 5.2)
            or (i == 6 and 15.2 <= t < 18.0)
        )
        if active_line:
            d.rounded_rectangle((tx + 12, y - 5, tx + tw - 12, y + 31), radius=8, fill=(24, 33, 42), outline=(255, 122, 69), width=2)
        if kind == "comment":
            d.text((lx, y), shown, font=f_com, fill=(139, 152, 166))
            cw = d.textlength(shown, font=f_com)
            cur_x = lx + cw + 4
        else:
            d.text((lx, y), "$ ", font=f_cmd, fill=(120, 220, 160))
            d.text((lx + prompt_w, y), shown, font=f_cmd, fill=(236, 240, 245))
            cw = d.textlength(shown, font=f_cmd)
            cur_x = lx + prompt_w + cw + 4
        last_y = y
        if t < b:
            typing_now = True
            if int(t * 2.5) % 2 == 0:
                d.rectangle((cur_x, y + 1, cur_x + 11, y + 23), fill=(255, 122, 69))
    # cursor on the next free line when idle
    if not typing_now and last_y is not None:
        i_next = sum(1 for (_, _, a, _) in LINES if t >= a)
        y = ly + i_next * lh
        if y < ty + th - 28 and int(t * 2) % 2 == 0:
            d.rectangle((lx, y + 1, lx + 11, y + 23), fill=(255, 122, 69))

    # ----- Windows chip (step 3)
    wx, wy, ww, wh = 796, 614, 744, 78
    w_act = 17.9 <= t < S3_START
    d.rounded_rectangle((wx, wy, wx + ww, wy + wh), radius=16, fill=WARM if w_act else A.PAPER,
                        outline=A.ACCENT if w_act else A.LINE, width=3 if w_act else 2)
    d.text((wx + 24, wy + 12), "Windows: installa-forgia.cmd", font=A.font(A.SANS_B, 23), fill=A.INK)
    d.text((wx + 24, wy + 44), "copies the archive, reruns the installer and keeps the settings.",
           font=A.font(A.SANS, 18), fill=A.SOFT)

    # ----- data stays panel (step 3, sentence 3)
    if t >= S3_START + 0.15:
        px, py, pw, ph = 796, 706, 744, 96
        active = t < 26.5
        d.rounded_rectangle((px, py, px + pw, py + ph), radius=16, fill=A.NIGHT if active else A.PAPER,
                            outline=A.ACCENT if active else A.LINE, width=3 if active else 2)
        tick(d, px + 40, py + 36, 16, fill=CHECK)
        d.text((px + 70, py + 18), "The platform database and /srv/forgia stay",
               font=A.font(A.SANS_B, 23), fill=(236, 240, 245) if active else A.INK)
        d.text((px + 70, py + 52), "only the code is replaced: projects, data and backups are untouched.",
               font=A.font(A.SANS, 18), fill=(176, 188, 200) if active else A.SOFT)
    return img


def main():
    REC.mkdir(parents=True, exist_ok=True)
    n = int(round(DUR * FPS))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
           "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(OUT)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for k in range(n):
            frame = render(k / FPS)
            proc.stdin.write(frame.tobytes())
    finally:
        proc.stdin.close()
        rc = proc.wait()
    if rc != 0:
        raise SystemExit(f"ffmpeg failed ({rc})")
    meta_file = REC / "rec.json"
    meta = json.loads(meta_file.read_text(encoding="utf-8")) if meta_file.exists() else {}
    meta["update"] = {"video": str(OUT), "lead": 0.18, "wall": round(DUR, 2)}
    meta_file.write_text(json.dumps(meta, indent=1), encoding="utf-8")
    print(f"update clip: {OUT}  {DUR}s  {OUT.stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
