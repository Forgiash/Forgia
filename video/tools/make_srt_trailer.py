#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Multilingual subtitles for the Forgia trailer (IT / EN / FR / ES): SRT + VTT, and the LinkedIn cut with burned-in English captions."""
from __future__ import annotations

import re
from pathlib import Path

VIDEO_ROOT = Path(__file__).resolve().parent.parent
EP = VIDEO_ROOT / "trailer-forgia-in-60-seconds"
SITE_VIDEO = Path(r"C:\Users\mauri\Documents\Progetto predefinito\forgia-site\assets\video")
BASE = "forgia-in-60-seconds"

T = {
    "en": [
        "Odoo.sh showed the way. Forgia does it on your own server: open source, and 100% free.",
        "Connect your GitHub repository: production, staging and development branches, built on every push.",
        "Test in staging, deploy to production in one click, with an automatic backup first.",
        "Backups on your schedule, copied off-site to your NAS or S3 bucket, restored in a click.",
        "An AI assistant that answers only from the manual, and opens the page it cites.",
        "Your own domains, with HTTPS certificates that renew by themselves.",
        "Monitor CPU, memory and slow queries, with a standby server ready to take over.",
        "And automate it all with the API.",
        "Forgia is open source and 100% free: install it in four commands, on your Linux server or NAS.",
        "forgiash.com. The code is on GitHub, at Forgiash/Forgia.",
    ],
    "it": [
        "Odoo.sh ha mostrato la strada. Forgia lo fa sul tuo server: open source e 100% gratuito.",
        "Collega il tuo repository GitHub: branch di produzione, staging e sviluppo, ricostruiti a ogni push.",
        "Prova in staging, deploy in produzione con un clic, con prima un backup automatico.",
        "Backup con la tua pianificazione, copiati fuori sede sul tuo NAS o bucket S3, ripristinati con un clic.",
        "Un assistente AI che risponde solo dal manuale e apre la pagina che cita.",
        "I tuoi domini, con certificati HTTPS che si rinnovano da soli.",
        "Monitora CPU, memoria e query lente, con un server di riserva pronto a subentrare.",
        "E automatizza tutto con l'API.",
        "Forgia è open source e 100% gratuito: si installa in quattro comandi, sul tuo server Linux o NAS.",
        "forgiash.com. Il codice è su GitHub, su Forgiash/Forgia.",
    ],
    "fr": [
        "Odoo.sh a montré la voie. Forgia le fait sur votre propre serveur : open source et 100 % gratuit.",
        "Connectez votre dépôt GitHub : branches de production, staging et développement, reconstruites à chaque push.",
        "Testez dans staging, déployez en production en un clic, avec d'abord une sauvegarde automatique.",
        "Des sauvegardes selon votre calendrier, copiées hors site sur votre NAS ou votre bucket S3, restaurées en un clic.",
        "Un assistant IA qui répond uniquement à partir du manuel et ouvre la page qu'il cite.",
        "Vos propres domaines, avec des certificats HTTPS qui se renouvellent tout seuls.",
        "Surveillez CPU, mémoire et requêtes lentes, avec un serveur de secours prêt à prendre le relais.",
        "Et automatisez tout avec l'API.",
        "Forgia est open source et 100 % gratuit : il s'installe en quatre commandes, sur votre serveur Linux ou NAS.",
        "forgiash.com. Le code est sur GitHub, sur Forgiash/Forgia.",
    ],
    "es": [
        "Odoo.sh marcó el camino. Forgia lo hace en tu propio servidor: open source y 100% gratuito.",
        "Conecta tu repositorio de GitHub: ramas de producción, staging y desarrollo, reconstruidas en cada push.",
        "Prueba en staging, despliega a producción con un clic, con una copia de seguridad automática antes.",
        "Copias de seguridad a tu ritmo, copiadas fuera de la VPS a tu NAS o bucket S3, restauradas con un clic.",
        "Un asistente de IA que responde solo desde el manual y abre la página que cita.",
        "Tus propios dominios, con certificados HTTPS que se renuevan solos.",
        "Monitoriza CPU, memoria y consultas lentas, con un servidor de reserva listo para tomar el relevo.",
        "Y automatízalo todo con la API.",
        "Forgia es open source y 100% gratuito: se instala en cuatro comandos, en tu servidor Linux o NAS.",
        "forgiash.com. El código está en GitHub, en Forgiash/Forgia.",
    ],
}


def _split_long(sentence: str, max_len: int = 100) -> list[str]:
    if len(sentence) <= max_len:
        return [sentence]
    mid = len(sentence) / 2
    best = None
    for m in re.finditer(r"[,:;]", sentence):
        if m.start() < 18 or m.start() > len(sentence) - 18:
            continue
        if best is None or abs(m.start() - mid) < abs(best - mid):
            best = m.start()
    if best is not None:
        return [sentence[:best + 1].strip(), sentence[best + 1:].strip()]
    conj = None
    for m in re.finditer(r"\s+(and|or|but|while|with|without)\s+", sentence):
        if m.start() < 20 or m.start() > len(sentence) - 20:
            continue
        if conj is None or abs(m.start() - mid) < abs(conj - mid):
            conj = m.start()
    if conj is None:
        return [sentence]
    return [sentence[:conj].strip(), sentence[conj:].strip()]


def split_lines(text: str) -> str:
    sentences = [p.strip() for p in re.split(r"(?<=[.!?])\s+(?=[A-ZÀ-Ý])", text) if p.strip()]
    lines = []
    if len(sentences) > 1:
        for sent in sentences:
            lines.extend(_split_long(sent, 145))
    else:
        lines = _split_long(sentences[0] if sentences else text, 100)
    return "\n".join(lines)


def parse_srt(path: Path):
    blocks = re.split(r"\r?\n\r?\n", path.read_text(encoding="utf-8").strip())
    cues = []
    for b in blocks:
        lines = b.splitlines()
        if len(lines) < 3:
            continue
        idx = int(lines[0])
        times = next(l for l in lines if "-->" in l)
        t0, t1 = [x.strip() for x in times.split("-->")]
        cues.append((idx, t0, t1))
    return cues


def main():
    src = VIDEO_ROOT / "_work" / "trailer_base.srt"
    cues = parse_srt(src)
    assert len(cues) == 10, len(cues)
    SITE_VIDEO.mkdir(parents=True, exist_ok=True)
    en_bodies = {}
    for lang, texts in T.items():
        assert len(texts) == 10, (lang, len(texts))
        srt_lines, vtt_lines = [], ["WEBVTT", ""]
        for (n, t0, t1), txt in zip(cues, texts):
            body = split_lines(txt)
            if lang == "en":
                en_bodies[n] = body
            srt_lines += [str(n), f"{t0} --> {t1}", body, ""]
            vtt_lines += [f"{n}", f"{t0.replace(',', '.')} --> {t1.replace(',', '.')}", body, ""]
        (EP / f"{BASE}.{lang}.srt").write_text("\n".join(srt_lines) + "\n", encoding="utf-8", newline="\n")
        (EP / f"{BASE}.{lang}.vtt").write_text("\n".join(vtt_lines) + "\n", encoding="utf-8", newline="\n")
        if lang == "en":
            (EP / f"{BASE}.srt").write_text("\n".join(srt_lines) + "\n", encoding="utf-8", newline="\n")
        (SITE_VIDEO / f"{BASE}.{lang}.vtt").write_text("\n".join(vtt_lines) + "\n", encoding="utf-8", newline="\n")
        print("written", lang, "srt + vtt")
    make_linkedin(en_bodies, cues)


BUILD = VIDEO_ROOT / "_work" / "build_trailer"
OUT_LI = EP / f"{BASE}-linkedin.mp4"


def ass_time(t0: str) -> str:
    h, m, rest = t0.split(":")
    s, ms = rest.split(",")
    return f"{int(h)}:{m}:{s}.{int(ms) // 10:02d}"


def make_linkedin(bodies: dict[int, str], cues):
    """LinkedIn cut: the same video with the English captions burned in (readable when muted)."""
    import subprocess
    BUILD.mkdir(parents=True, exist_ok=True)
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1600
PlayResY: 900
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Segoe UI,40,&H00FFFFFF,&H00FFFFFF,&H8C000000,&H8C000000,-1,0,0,0,100,100,0,0,3,10,0,2,110,110,44,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    from PIL import ImageFont
    fnt = ImageFont.truetype(r"C:\Windows\Fonts\seguisb.ttf", 40)

    def wrap_px(text: str, max_w: int = 1320) -> str:
        words = text.replace("\n", " ").split()
        out, cur = [], ""
        for w in words:
            test = (cur + " " + w).strip()
            if fnt.getlength(test) <= max_w or not cur:
                cur = test
            else:
                out.append(cur)
                cur = w
        if cur:
            out.append(cur)
        return "\\N".join(out)

    lines = [head]
    for (n, t0, t1) in cues:
        body = wrap_px(bodies[n])
        lines.append(f"Dialogue: 0,{ass_time(t0)},{ass_time(t1)},Cap,,0,0,0,,{body}\n")
    ass = BUILD / "trailer_linkedin_en.ass"
    ass.write_text("".join(lines), encoding="utf-8", newline="\n")
    r = subprocess.run(["ffmpeg", "-y", "-i", str(EP / f"{BASE}.mp4"), "-vf", f"ass={ass.name}",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                        "-c:a", "copy", "-movflags", "+faststart", str(OUT_LI)],
                       cwd=str(BUILD), capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print(r.stderr[-2000:])
        raise SystemExit("linkedin cut failed")
    print("written linkedin cut", OUT_LI.name)


if __name__ == "__main__":
    main()
