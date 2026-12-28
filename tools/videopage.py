#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""One page per video: player, transcript and links to the manual and guides.

Sources: titles and texts come from the cards of src/video.html (French and
Spanish from tools/i18n), the transcript from the .vtt files in assets/video,
and tools/videos/pages.json holds file names, search titles, manual sections,
related guide and an optional note for each language. DATES below are the days
the files went online. The frame is src/manuale.html.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

import guide
import manual

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
LANGS = ["it", "en", "fr", "es"]
DATA = json.loads((TOOLS / "videos" / "pages.json").read_text(encoding="utf-8"))
_I18N = {lang: json.loads((TOOLS / "i18n" / f"{lang}.json").read_text(encoding="utf-8")) for lang in ("fr", "es")}

# publication date of each video; a new video needs its own line
DATES = {
    "ep01": "2026-12-21T14:30:00+01:00", "ep02": "2026-12-21T16:30:00+01:00", "ep03": "2026-12-21T18:00:00+01:00",
    "ep04": "2026-12-21T20:00:00+01:00", "ep05": "2026-12-21T21:30:00+01:00", "ep06": "2026-12-21T22:30:00+01:00",
    "ep07": "2026-12-21T23:30:00+01:00", "ep08": "2026-12-22T12:00:00+01:00", "ep09": "2026-12-22T18:00:00+01:00",
    "ep10": "2026-12-22T20:00:00+01:00", "ep21": "2026-12-22T21:34:34+01:00", "ep22": "2026-12-28T12:15:00+01:00",
}
DATES.update({k: "2026-12-22T21:11:03+01:00" for k in ("trailer", "ep11", "ep12", "ep13", "ep14", "ep15", "ep16", "ep17", "ep18", "ep19", "ep20")})

UI = {
    "it": {"videos": "Video", "audio": "audio inglese, sottotitoli in quattro lingue", "subs": "Sottotitoli", "subs_lang": "Lingua dei sottotitoli", "off": "Spenti",
           "transcript": "Trascrizione", "hint": "Segue la lingua scelta per i sottotitoli. Premi un orario per vedere il video da quel punto.", "more": "Per approfondire",
           "manual": "Manuale", "guide": "Guida", "all": "Tutti i video", "play": "Vai a", "seen": "Video di {t} con trascrizione."},
    "en": {"videos": "Videos", "audio": "English audio, subtitles in four languages", "subs": "Subtitles", "subs_lang": "Subtitle language", "off": "Off",
           "transcript": "Transcript", "hint": "It follows the language you choose for the subtitles. Press a time to watch the video from that point.", "more": "Read more",
           "manual": "Manual", "guide": "Guide", "all": "All videos", "play": "Go to", "seen": "A {t} video with transcript."},
    "fr": {"videos": "Vidéos", "audio": "audio en anglais, sous-titres en quatre langues", "subs": "Sous-titres", "subs_lang": "Langue des sous-titres", "off": "Désactivés",
           "transcript": "Transcription", "hint": "Elle suit la langue choisie pour les sous-titres. Cliquez sur un temps pour voir la vidéo à partir de ce moment.", "more": "Pour aller plus loin",
           "manual": "Manuel", "guide": "Guide", "all": "Toutes les vidéos", "play": "Aller à", "seen": "Vidéo de {t} avec transcription."},
    "es": {"videos": "Vídeos", "audio": "audio en inglés, subtítulos en cuatro idiomas", "subs": "Subtítulos", "subs_lang": "Idioma de los subtítulos", "off": "Desactivados",
           "transcript": "Transcripción", "hint": "Sigue el idioma elegido para los subtítulos. Pulsa un tiempo para ver el vídeo desde ese punto.", "more": "Para saber más",
           "manual": "Manual", "guide": "Guía", "all": "Todos los vídeos", "play": "Ir a", "seen": "Vídeo de {t} con transcripción."},
}
KEYWORDS = {"it": "video tutorial Odoo", "en": "Odoo video tutorial", "fr": "tutoriel vidéo Odoo", "es": "vídeo tutorial Odoo"}


def _cards() -> dict[str, dict]:
    """{episode: {file, time, title, short, long}} from the cards of src/video.html; texts as (Italian, English)."""
    out = {}
    source = (ROOT / "src" / "video.html").read_text(encoding="utf-8")
    for card in re.findall(r'<article class="ep-card.*?</article>', source, re.S):
        def pair(pattern: str) -> tuple[str, str]:
            m = re.search(pattern + r'[^>]*?data-en="([^"]*)">([^<]*)<', card)
            return html.unescape(m.group(2)), html.unescape(m.group(1))
        out[re.search(r'id="(\w+)"', card).group(1)] = {
            "file": re.search(r'data-video="assets/video/([^"]+)\.mp4"', card).group(1),
            "time": re.search(r'ep-card-time">([\d:]+)<', card).group(1),
            "title": pair("<h3><a"), "short": pair('<p class="ep-card-text"'), "long": pair(r'<div class="ep-card-more" hidden>\s*<p'),
            "remark": pair('<p class="ep-card-note"') if "ep-card-note" in card else None,
        }
    return out


CARDS = _cards()
if set(CARDS) != set(DATA) or set(CARDS) != set(DATES):
    raise SystemExit(f"videos: src/video.html, videos/pages.json and DATES differ: {set(CARDS) ^ set(DATA) | set(CARDS) ^ set(DATES)}")
EPISODES = list(CARDS)
SLUGS = {"video-" + ep: {lang: DATA[ep][lang]["slug"] for lang in LANGS} for ep in EPISODES}
PAGES = list(SLUGS)


def text(ep: str, field: str, lang: str) -> str:
    it, en = CARDS[ep][field]
    if lang in ("it", "en"):
        return it if lang == "it" else en
    if it not in _I18N[lang]:
        raise SystemExit(f"videos: no {lang} translation for {it[:80]!r}")
    return html.unescape(_I18N[lang][it])


def iso_duration(ep: str) -> str:
    minutes, seconds = CARDS[ep]["time"].split(":")
    return f"PT{int(minutes)}M{int(seconds)}S"


def seconds(ep: str) -> int:
    minutes, secs = CARDS[ep]["time"].split(":")
    return int(minutes) * 60 + int(secs)


def transcript(ep: str, lang: str) -> list[tuple[float, str]]:
    """[(start in seconds, sentence)] from the subtitles."""
    raw = (ROOT / "assets" / "video" / f"{CARDS[ep]['file']}.{lang}.vtt").read_text(encoding="utf-8").replace("\r\n", "\n")
    out = []
    for m in re.finditer(r"(\d+):(\d+):(\d+\.\d+) --> [^\n]*\n(.+?)(?=\n\n|\Z)", raw, re.S):
        out.append((int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)), " ".join(html.unescape(m.group(4)).split())))
    return out


for _ep in EPISODES:
    if len({len(transcript(_ep, _lang)) for _lang in LANGS}) != 1:  # the page swaps the sentences one by one
        raise SystemExit(f"videos: the subtitles of {_ep} do not have the same number of lines in the four languages")


def poster(ep: str) -> str:
    return "forgia-in-60-seconds-poster.jpg" if ep == "trailer" else f"{ep}-poster.jpg"


def video_ld(ep: str, name: str, description: str, node_id: str, site: str, url: str, lang: str | None = None) -> dict:
    """schema.org VideoObject; with lang the transcript is included (the page of the video)."""
    file = f"{site}/assets/video/{CARDS[ep]['file']}.mp4"
    out = {
        "@context": "https://schema.org", "@type": "VideoObject", "@id": node_id,
        "name": name, "description": description,
        "thumbnailUrl": [f"{site}/assets/video/{poster(ep)}"],
        "uploadDate": DATES[ep], "duration": iso_duration(ep),
        "url": url, "contentUrl": file, "encodingFormat": "video/mp4", "inLanguage": "en",
        "isPartOf": {"@id": site + "/#website"},
    }
    if lang:
        out["transcript"] = " ".join(s for _, s in transcript(ep, lang))
    return out


def body(page: str, lang: str, link, asset: str, home_name: str) -> str:
    """Everything inside <main>. link(page key) gives an address, asset is the path of the site root."""
    ep, ui = page.removeprefix("video-"), UI[lang]
    data, card = DATA[ep], CARDS[ep]
    t = lambda s: html.escape(s, quote=False)  # noqa: E731
    title = t(text(ep, "title", lang))
    base = f"{asset}assets/video/{card['file']}"
    names = {"en": "English", "it": "Italiano", "fr": "Français", "es": "Español"}
    tracks = "\n".join(
        f'          <track kind="subtitles" srclang="{c}" label="{n}" src="{base}.{c}.vtt"{" default" if c == lang else ""}>' for c, n in names.items())
    options = "".join(f'<option value="{c}">{names[c]}</option>' for c in LANGS)
    label = "Trailer" if ep == "trailer" else "Ep. " + ep[2:]
    note = ""
    if "note" in data[lang]:
        head, content = data[lang]["note"]
        content = re.sub(r"\[([^\]]+)\]\(page:([\w-]+)\)", lambda m: f'<a href="{link(m.group(2))}">{m.group(1)}</a>', t(content))
        note = f'<div class="man-box man-warn"><strong>{t(head)}</strong><p>{content}</p></div>'
    if card["remark"]:
        note += f'<div class="man-box man-tip"><p>{t(text(ep, "remark", lang))}</p></div>'
    lines = []
    for start, sentence in transcript(ep, lang):
        mark = f"{int(start) // 60}:{int(start) % 60:02d}"
        lines.append(f'<li><button class="vid-time" type="button" data-seek="{start:.2f}" aria-label="{ui["play"]} {mark}">{mark}</button><span>{t(sentence)}</span></li>')
    more = []
    if data["guide"]:
        more.append(f'<li>{ui["guide"]}: <a href="{link(data["guide"])}">{t(guide.load(data["guide"], lang)["meta"]["nav"])}</a></li>')
    man = manual.load(lang)
    for number in data["manual"]:
        key, anchor = man["refs"][number]
        section = dict(man["pages"][key]["sections"])[anchor]
        more.append(f'<li>{ui["manual"]}: <a href="{link(key)}#{anchor}">{manual.plain(section)}</a></li>')
    pos, nav = EPISODES.index(ep), []
    for step, cls, rel in ((-1, "man-prev", "prev"), (1, "man-next", "next")):
        if 0 <= pos + step < len(EPISODES):
            other = EPISODES[pos + step]
            nav.append(f'<a class="{cls}" rel="{rel}" href="{link("video-" + other)}"><small>{manual.UI[lang][rel]}</small>{t(text(other, "title", lang))}</a>')
    nl = "\n"
    return f'''<section class="page-hero page-hero-compact">
      <div class="wrap">
        <div class="breadcrumb"><a href="{link("index")}">{home_name}</a><span>/</span><a href="{link("video")}">{ui["videos"]}</a><span>/</span><span>{title}</span></div>
        <span class="kicker">{label} · {card["time"]} · {ui["audio"]}</span>
        <h1>{title}</h1>
        <p>{t(text(ep, "short", lang))}</p>
      </div>
    </section>
    <div class="wrap vid-page">
      <div class="video-wrap">
        <video class="video-player" id="video" controls preload="metadata" width="1600" height="900" playsinline poster="{asset}assets/video/{poster(ep)}" src="{base}.mp4" aria-label="{html.escape(text(ep, "title", lang))}">
{tracks}
        </video>
        <div class="video-sub-bar">
          <label class="video-sub-label" for="videoSubs">{ui["subs"]}</label>
          <select id="videoSubs" class="video-sub-select" aria-label="{ui["subs_lang"]}"><option value="off">{ui["off"]}</option>{options}</select>
        </div>
      </div>
      <article class="man-text">
        {note}
        <p>{t(text(ep, "long", lang))}</p>
        <h2 id="transcript">{ui["transcript"]}</h2>
        <p class="note">{ui["hint"]}</p>
        <ol class="vid-lines">
{nl.join(lines)}
        </ol>
        <h2 id="more">{ui["more"]}</h2>
        <ul>
{nl.join(more)}
          <li><a href="{link("video")}">{ui["all"]}</a></li>
        </ul>
        <nav class="man-pager" aria-label="{ui["videos"]}">
          {nl.join(nav)}
        </nav>
      </article>
    </div>'''


def seo_entry(page: str, lang: str) -> dict:
    ep = page.removeprefix("video-")
    title, short = DATA[ep][lang]["title"], text(ep, "short", lang)
    extra = " " + UI[lang]["seen"].format(t=CARDS[ep]["time"])
    return {
        "nav": text(ep, "title", lang),
        "title": f"{title} | Video Forgia" if len(title) <= 46 else f"{title} | Forgia",
        "description": short + extra if len(short + extra) <= 165 else short,
        "keywords": f"{title}, {KEYWORDS[lang]}, Forgia",
        "parent": "video", "video": ep,
    }
