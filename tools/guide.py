#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The how-to guides (guide.html and one page per guide).

Text: tools/guides/{it,en,fr,es}/<guide>.md, the same structure in every
language. Commands and files: tools/guides/code/*.txt, shared by the four
languages; example values are translated by VALUES here and EXAMPLES in
build.py. The frame (header and footer) is src/manuale.html.

Markup of the .md files:
    key: value              the lines before the first empty line (title, h1, ...)
    ## / ###                headings
    - item  /  1. item      lists
    | a | b |               table, the first row is the header
    > note Title | text     box (note, tip or warn)
    {{code:name}}           tools/guides/code/name.txt with a copy button
    **bold**  `code`  [text](target)
Link targets: page:<page key>, man:<manual section>, or an https address.
"""
from __future__ import annotations

import html
import re
from pathlib import Path

import manual

DATA = Path(__file__).resolve().parent / "guides"
LANGS = ["it", "en", "fr", "es"]
# day of the last check of commands and prices; also written in the text of "costi" and "migra"
UPDATED = "2026-12-23"
UPDATED_TEXT = {"it": "23 dicembre 2026", "en": "23 December 2026", "fr": "23 décembre 2026", "es": "23 de diciembre de 2026"}

# page key -> file name per language. "guide" is the contents page.
SLUGS = {
    "guide": {"it": "guide", "en": "guides", "fr": "guides", "es": "guias"},
    "guida-vps": {"it": "installare-odoo-vps-docker", "en": "install-odoo-vps-docker", "fr": "installer-odoo-vps-docker", "es": "instalar-odoo-vps-docker"},
    "guida-nas": {"it": "odoo-nas-synology", "en": "odoo-synology-nas", "fr": "odoo-nas-synology", "es": "odoo-nas-synology"},
    "guida-s3": {"it": "backup-odoo-s3", "en": "odoo-backup-s3", "fr": "sauvegarde-odoo-s3", "es": "copia-seguridad-odoo-s3"},
    "guida-migra": {"it": "da-odoo-sh-al-proprio-server", "en": "move-from-odoo-sh-to-own-server", "fr": "passer-odoo-sh-a-son-serveur", "es": "pasar-de-odoo-sh-a-tu-servidor"},
    "guida-costi": {"it": "quanto-costa-odoo-sh", "en": "odoo-sh-pricing", "fr": "prix-odoo-sh", "es": "cuanto-cuesta-odoo-sh"},
}
PAGES = list(SLUGS)

UI = {
    "it": {"guides": "Guide", "guide": "Guida", "all": "Tutte le guide", "read": "Leggi la guida", "updated": "Aggiornata il", "try": "Installa Forgia", "compare": "Confronta con Odoo.sh"},
    "en": {"guides": "Guides", "guide": "Guide", "all": "All guides", "read": "Read the guide", "updated": "Updated on", "try": "Install Forgia", "compare": "Compare with Odoo.sh"},
    "fr": {"guides": "Guides", "guide": "Guide", "all": "Tous les guides", "read": "Lire le guide", "updated": "Mis à jour le", "try": "Installer Forgia", "compare": "Comparer avec Odoo.sh"},
    "es": {"guides": "Guías", "guide": "Guía", "all": "Todas las guías", "read": "Leer la guía", "updated": "Actualizada el", "try": "Instalar Forgia", "compare": "Comparar con Odoo.sh"},
}

# example values used only in the guides, longest first
VALUES = {
    "azienda_prova": {"en": "company_test", "fr": "entreprise_test", "es": "empresa_prueba"},
    "azienda": {"en": "company", "fr": "entreprise", "es": "empresa"},
    "UNA-PASSWORD-LUNGA": {"en": "A-LONG-PASSWORD", "fr": "UN-LONG-MOT-DE-PASSE", "es": "UNA-CLAVE-LARGA"},
    "NOME-BUCKET": {"en": "BUCKET-NAME", "fr": "NOM-DU-BUCKET", "es": "NOMBRE-BUCKET"},
    "NOME": {"en": "NAME", "fr": "NOM", "es": "NOMBRE"},
    "ENDPOINT-S3": {"en": "S3-ENDPOINT", "fr": "ENDPOINT-S3", "es": "ENDPOINT-S3"},
    "REGIONE": {"en": "REGION", "fr": "REGION", "es": "REGION"},
    "IP-DEL-NAS": {"en": "NAS-IP", "fr": "IP-DU-NAS", "es": "IP-DEL-NAS"},
}
VALUES_RE = re.compile(r"(?<![\w-])(" + "|".join(VALUES) + r")(?![A-Za-z-])")

_cache: dict[tuple[str, str], dict] = {}


def load(page: str, lang: str) -> dict:
    """{meta, blocks} of a guide."""
    if (page, lang) in _cache:
        return _cache[page, lang]
    name = page.removeprefix("guida-")
    head, _, text = (DATA / lang / f"{name}.md").read_text(encoding="utf-8").partition("\n\n")
    meta = dict(line.split(": ", 1) for line in head.strip().splitlines())
    for key in ("nav", "title", "description", "keywords", "h1", "intro"):
        if key not in meta:
            raise SystemExit(f"guide {lang}/{name}: missing {key}")
    blocks: list[list] = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            blocks.append(["end"])
        elif m := re.match(r"(#{2,3}) (.+)", line):
            blocks.append(["h" + str(len(m.group(1))), m.group(2)])
        elif m := re.fullmatch(r"\{\{code:([\w-]+)\}\}", line):
            blocks.append(["code", m.group(1)])
        elif m := re.match(r"> (note|tip|warn) (.+?) \| (.+)", line):
            blocks.append([m.group(1), m.group(2), m.group(3)])
        elif m := re.match(r"(-|\d+\.) (.+)", line):
            kind = "ul" if m.group(1) == "-" else "ol"
            if not blocks or blocks[-1][0] != kind:
                blocks.append([kind, []])
            blocks[-1][1].append(m.group(2))
        elif line.startswith("|"):
            if not blocks or blocks[-1][0] != "table":
                blocks.append(["table", []])
            blocks[-1][1].append([c.strip() for c in line.strip("|").split("|")])
        else:
            blocks.append(["p", line])
    blocks = [b for b in blocks if b[0] != "end"]
    if lang != "it":
        shape = [(b[0], len(b[1]) if isinstance(b[1], list) else 0) for b in blocks]
        reference = [(b[0], len(b[1]) if isinstance(b[1], list) else 0) for b in load(page, "it")["blocks"]]
        if shape != reference:
            raise SystemExit(f"guide {lang}/{name}: not the same blocks as the Italian one")
    _cache[page, lang] = {"meta": meta, "blocks": blocks}
    return _cache[page, lang]


def body(page: str, lang: str, link, examples, copied: tuple[str, str], home_name: str) -> str:
    """Everything inside <main>. link(page key) gives an address, examples(text) translates the values."""
    ui, meta = UI[lang], load(page, lang)["meta"]

    def values(text: str) -> str:
        text = examples(text)
        return text if lang == "it" else VALUES_RE.sub(lambda m: VALUES[m.group(1)][lang], text)

    def target(m: re.Match) -> str:
        text, to = m.group(1), m.group(2)
        if to.startswith("page:"):
            return f'<a href="{link(to[5:])}">{text}</a>'
        if to.startswith("man:"):
            key, anchor = manual.load(lang)["refs"][to[4:]]
            return f'<a href="{link(key)}#{anchor}">{text}</a>'
        if not to.startswith("https://"):
            raise SystemExit(f"guide {lang}/{page}: unknown link {to!r}")
        return f'<a href="{to}" target="_blank" rel="noopener">{text}</a>'

    def t(text: str) -> str:
        text = html.escape(values(text), quote=False)
        text = re.sub(r"(?<=\d) (?=[€$])", "\u00a0", text)  # keep a price on one line
        text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
        text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
        return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", target, text)

    home = f'<a href="{link("index")}">{home_name}</a><span>/</span>'
    if page == "guide":
        cards = []
        for key in PAGES[1:]:
            m = load(key, lang)["meta"]
            cards.append(
                f'<section class="man-card">\n<h2><a href="{link(key)}">{t(m["nav"])}</a></h2>\n<p>{t(m["intro"])}</p>\n'
                f'<a class="guide-more" href="{link(key)}">{ui["read"]}<span class="sr-only">: {t(m["nav"])}</span></a>\n</section>'
            )
        return f'''<section class="page-hero">
      <div class="wrap">
        <div class="breadcrumb">{home}<span>{ui["guides"]}</span></div>
        <h1>{t(meta["h1"])}</h1>
        <p>{t(meta["intro"])}</p>
      </div>
    </section>
    <div class="wrap man-index">
{chr(10).join(cards)}
    </div>'''

    out, toc, n_code = [], [], 0
    for b in load(page, lang)["blocks"]:
        kind = b[0]
        if kind == "h2":
            toc.append((f"s{len(toc) + 1}", t(b[1])))
            out.append(f'<h2 id="{toc[-1][0]}">{toc[-1][1]}</h2>')
        elif kind in ("h3", "p"):
            out.append(f"<{kind}>{t(b[1])}</{kind}>")
        elif kind in ("ul", "ol"):
            out.append(f"<{kind}>\n" + "\n".join(f"<li>{t(x)}</li>" for x in b[1]) + f"\n</{kind}>")
        elif kind == "table":
            head = "".join(f'<th scope="col">{t(c)}</th>' for c in b[1][0])
            rows = "\n".join("<tr>" + "".join(f"<td>{t(c)}</td>" for c in row) + "</tr>" for row in b[1][1:])
            wide = " man-wide" if len(b[1][0]) > 3 else ""
            out.append(f'<div class="man-table{wide}" tabindex="0"><table>\n<thead><tr>{head}</tr></thead>\n<tbody>\n{rows}\n</tbody>\n</table></div>')
        elif kind in ("note", "warn", "tip"):
            out.append(f'<div class="man-box man-{kind}"><strong>{t(b[1])}</strong><p>{t(b[2])}</p></div>')
        elif kind == "code":
            n_code += 1
            code = html.escape(values((DATA / "code" / f"{b[1]}.txt").read_text(encoding="utf-8").strip("\n")), quote=False)
            out.append(
                f'<div class="code-wrap"><pre class="code" id="code{n_code}"><code>{code}</code></pre>'
                f'<button class="copy-btn" type="button" data-copy="#code{n_code}" data-copied="{copied[0]}" data-copy-fail="{copied[1]}">{manual.UI[lang]["copy"]}</button></div>'
            )
    side = "\n".join(
        f'<li><a href="{link(k)}"{" aria-current=" + chr(34) + "page" + chr(34) if k == page else ""}>{t(load(k, lang)["meta"]["nav"])}</a></li>' for k in PAGES[1:]
    )
    toc_html = "\n".join(f'<li><a href="#{a}">{s}</a></li>' for a, s in toc)
    pos = PAGES.index(page)
    nav = []
    if pos > 1:
        nav.append(f'<a class="man-prev" rel="prev" href="{link(PAGES[pos - 1])}"><small>{manual.UI[lang]["prev"]}</small>{t(load(PAGES[pos - 1], lang)["meta"]["nav"])}</a>')
    if pos + 1 < len(PAGES):
        nav.append(f'<a class="man-next" rel="next" href="{link(PAGES[pos + 1])}"><small>{manual.UI[lang]["next"]}</small>{t(load(PAGES[pos + 1], lang)["meta"]["nav"])}</a>')
    return f'''<section class="page-hero page-hero-compact">
      <div class="wrap">
        <div class="breadcrumb">{home}<a href="{link("guide")}">{ui["guides"]}</a><span>/</span><span>{t(meta["nav"])}</span></div>
        <span class="kicker">{ui["guide"]} · {ui["updated"]} <time datetime="{UPDATED}">{UPDATED_TEXT[lang]}</time></span>
        <h1>{t(meta["h1"])}</h1>
        <p>{t(meta["intro"])}</p>
        <div class="page-hero-actions">
          <a class="btn btn-primary" href="{link("installazione")}#installa">{ui["try"]}</a>
          <a class="btn btn-ghost" href="{link("confronto")}">{ui["compare"]}</a>
        </div>
      </div>
    </section>
    <div class="wrap man-layout">
      <nav class="man-side" aria-label="{ui["guides"]}">
        <a class="man-side-title" href="{link("guide")}">{ui["all"]}</a>
        <ul>
{side}
        </ul>
      </nav>
      <article class="man-text">
        <nav class="man-toc" aria-label="{manual.UI[lang]["inpage"]}">
          <strong>{manual.UI[lang]["inpage"]}</strong>
          <ul>
{toc_html}
          </ul>
        </nav>
{chr(10).join(out)}
        <nav class="man-pager" aria-label="{ui["guides"]}">
          {chr(10).join(nav)}
        </nav>
      </article>
    </div>'''


def seo_entry(page: str, lang: str) -> dict:
    meta = load(page, lang)["meta"]
    entry = {k: meta[k] for k in ("nav", "title", "description", "keywords")}
    if page != "guide":
        entry.update(parent="guide", type="TechArticle", date=UPDATED)
    return entry
