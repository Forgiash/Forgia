#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the Forgia website.

The Italian source pages live in src/*.html. Every translatable element carries
the Italian text plus a data-en="..." attribute; French and Spanish translations
live in tools/i18n/fr.json and tools/i18n/es.json, keyed by the Italian text.

Running this script writes the whole static site:

  /                    Italian (default language)
  /en/, /fr/, /es/     English, French, Spanish
  sitemap.xml          all language versions with hreflang alternates
  robots.txt           crawler rules + sitemap
  ../../assets, manuals are copied as they are (nothing to generate)

Usage:  python tools/build.py
"""
from __future__ import annotations

import html
import json
import posixpath
import re
import sys
from datetime import date
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
SRC = ROOT / "src"
I18N = TOOLS / "i18n"
sys.path.insert(0, str(TOOLS))
import guide  # noqa: E402
import manual  # noqa: E402
import seo  # noqa: E402
import videopage  # noqa: E402

LANGS = ["it", "en", "fr", "es"]
# Formspree form that receives the registrations (same address as FORGIA_REGISTER_URL in the console)
REGISTER_URL = "https://formspree.io/f/xaejpand"
# Formspree form that receives the reports (segnala.html): the same one, told apart by the email subject
REPORT_URL = REGISTER_URL
GITHUB_URL = "https://github.com/Forgiash/Forgia"

SLUGS = {
    "it": {"index": "index.html", "funzioni": "funzioni.html", "confronto": "confronto.html", "installazione": "installazione.html", "video": "video.html", "licenza": "licenza.html", "registrati": "registrati.html", "privacy": "privacy.html", "segnala": "segnala.html"},
    "en": {"index": "index.html", "funzioni": "features.html", "confronto": "comparison.html", "installazione": "install.html", "video": "videos.html", "licenza": "license.html", "registrati": "register.html", "privacy": "privacy.html", "segnala": "report.html"},
    "fr": {"index": "index.html", "funzioni": "fonctionnalites.html", "confronto": "comparaison.html", "installazione": "installation.html", "video": "videos.html", "licenza": "licence.html", "registrati": "inscription.html", "privacy": "confidentialite.html", "segnala": "signaler.html"},
    "es": {"index": "index.html", "funzioni": "funciones.html", "confronto": "comparacion.html", "installazione": "instalacion.html", "video": "videos.html", "licenza": "licencia.html", "registrati": "registro.html", "privacy": "privacidad.html", "segnala": "informar.html"},
}

SRC_PAGES = {
    "index.html": "index",
    "funzioni.html": "funzioni",
    "confronto.html": "confronto",
    "installazione.html": "installazione",
    "video.html": "video",
    "licenza.html": "licenza",
    "registrati.html": "registrati",
    "privacy.html": "privacy",
    "segnala.html": "segnala",
}

# the manual as web pages (tools/manual.py): one file per chapter, all framed by src/manuale.html
LINK_PAGES = dict(SRC_PAGES)
for _key, _slugs in manual.SLUGS.items():
    LINK_PAGES[_slugs["it"] + ".html"] = _key
    for _lang in LANGS:
        SLUGS[_lang][_key] = _slugs[_lang] + ".html"
        seo.META[_lang]["pages"][_key] = manual.seo_entry(_key, _lang)
# the how-to guides (tools/guide.py), framed by src/manuale.html too
for _key, _slugs in guide.SLUGS.items():
    LINK_PAGES[_slugs["it"] + ".html"] = _key
    for _lang in LANGS:
        SLUGS[_lang][_key] = _slugs[_lang] + ".html"
        seo.META[_lang]["pages"][_key] = guide.seo_entry(_key, _lang)
# one page per video (tools/videopage.py)
for _key, _slugs in videopage.SLUGS.items():
    LINK_PAGES[_slugs["it"] + ".html"] = _key
    for _lang in LANGS:
        SLUGS[_lang][_key] = _slugs[_lang] + ".html"
        seo.META[_lang]["pages"][_key] = videopage.seo_entry(_key, _lang)
ALL_PAGES = list(SRC_PAGES.values()) + videopage.PAGES + guide.PAGES + manual.PAGES

MANUALS = {
    "it": "Forgia-Manuale-IT.pdf",
    "en": "Forgia-Manual-EN.pdf",
    "es": "Forgia-Manual-ES.pdf",
    "fr": "Forgia-Manuel-FR.pdf",
}

COPY_LABELS = {
    "it": ("Copiato", "Premi Ctrl+C"),
    "en": ("Copied", "Press Ctrl+C"),
    "fr": ("Copié", "Appuyez sur Ctrl+C"),
    "es": ("Copiado", "Pulsa Ctrl+C"),
}

LANG_ARIA = {"it": "Lingua", "en": "Language", "fr": "Langue", "es": "Idioma"}
LANG_BADGE = {"it": "IT", "en": "EN", "fr": "FR", "es": "ES"}

missing: dict[str, set[str]] = {"fr": set(), "es": set()}


def out_rel(page: str, lang: str) -> str:
    folder = "" if lang == "it" else lang + "/"
    return folder + SLUGS[lang][page]


def page_url(page: str, lang: str) -> str:
    base = "/" if lang == "it" else "/" + lang + "/"
    if page == "index":
        return seo.SITE + base
    return seo.SITE + base + SLUGS[lang][page]


def rel_href(from_lang: str, from_page: str, to_lang: str, to_page: str, anchor: str = "") -> str:
    from_dir = posixpath.dirname(out_rel(from_page, from_lang)) or "."
    rel = posixpath.relpath(out_rel(to_page, to_lang), from_dir)
    return rel + (("#" + anchor) if anchor else "")


def esc_text(value: str) -> str:
    """Escape a plain translation for insertion as element content."""
    value = re.sub(r"&(?![a-zA-Z#][a-zA-Z0-9]*;)", "&amp;", value)
    return value


def esc_attr(value: str) -> str:
    return (
        value.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def translate_element(it_text: str, en_text: str, lang: str) -> str:
    if lang == "it":
        return it_text
    if lang == "en":
        return en_text
    table = I18N_TABLES[lang]
    if it_text not in table:
        missing[lang].add(it_text)
        return it_text
    return esc_text(table[it_text])


def translate_attr(base: str, en_value: str, lang: str) -> str:
    if lang == "it":
        return base
    if lang == "en":
        return en_value
    table = I18N_TABLES[lang]
    if base not in table:
        missing[lang].add(base)
        return base
    return esc_attr(table[base])


I18N_TABLES = {lang: json.loads((I18N / f"{lang}.json").read_text(encoding="utf-8")) for lang in ("fr", "es")}

TEXT_RE = re.compile(r'<([a-zA-Z][a-zA-Z0-9]*)\b([^<>]*?\sdata-en="([^"]*)"[^<>]*?)>(.*?)</\1>', re.S)
ATTR_RE = re.compile(r'\sdata-en-(content|placeholder|aria-label|title)="([^"]*)"')
TAG_RE = re.compile(r"<[a-zA-Z][^<>]*>")
HREF_RE = re.compile(r'(?<![\w])(href|src|poster|data-video)="([^"]*)"')


def translate_texts(s: str, lang: str) -> str:
    def repl(m: re.Match) -> str:
        tag, attrs, en_text, inner = m.group(1), m.group(2), m.group(3), m.group(4)
        if "<" in inner or ">" in inner:
            raise SystemExit(f"data-en element <{tag}> contains markup: {inner[:80]!r}")
        it_text = inner.strip()
        if not it_text:
            raise SystemExit(f"data-en element <{tag}> has no Italian text ({en_text[:50]!r})")
        out = translate_element(it_text, en_text, lang)
        attrs = re.sub(r'\sdata-en="[^"]*"', "", attrs)
        return f"<{tag}{attrs}>{out}</{tag}>"

    return TEXT_RE.sub(repl, s)


def translate_attributes(s: str, lang: str) -> str:
    def repl(m: re.Match) -> str:
        tag = m.group(0)
        if "data-en-" not in tag:
            return tag
        for am in ATTR_RE.finditer(tag):
            name, en_value = am.group(1), am.group(2)
            bm = re.search(r'(\s' + re.escape(name) + r'=")([^"]*)(")', tag)
            if not bm:
                raise SystemExit(f"data-en-{name} without matching {name} in: {tag[:120]}")
            value = translate_attr(bm.group(2), en_value, lang)
            tag = tag[: bm.start()] + bm.group(1) + value + bm.group(3) + tag[bm.end():]
        tag = re.sub(r'\sdata-en-(?:content|placeholder|aria-label|title)="[^"]*"', "", tag)
        return tag

    return TAG_RE.sub(repl, s)


def rewrite_url(url: str, lang: str) -> str:
    if not url or url.startswith(("#", "http://", "https://", "mailto:", "tel:", "//", "data:")):
        return url
    prefix = "" if lang == "it" else "../"
    base, sep, anchor = url.partition("#")
    if base.startswith("__MANUAL__:"):
        man = base.split(":", 1)[1]
        return prefix + "manuali/" + MANUALS[man] + (("#" + anchor) if sep else "")
    if base in LINK_PAGES:
        target = LINK_PAGES[base]
        return SLUGS[lang][target] + (("#" + anchor) if sep else "")
    if base.startswith("assets/video/covers/"):
        # covers are drawn once per language by tools/make_covers.py
        return prefix + base.replace("-it.jpg", f"-{lang}.jpg")
    if base.startswith("assets/"):
        return prefix + base
    if base.startswith("manuali/"):
        return prefix + "manuali/" + MANUALS[lang] + (("#" + anchor) if sep else "")
    return url


def rewrite_links(s: str, lang: str) -> str:
    # manual cards: each links to its own language manual
    def manual_tag(m: re.Match) -> str:
        tag, man = m.group(1), m.group(2)
        tag = re.sub(r'\bhref="[^"]*"', 'href="__MANUAL__:' + man + '"', tag, count=1)
        tag = re.sub(r'\sdata-manual="[^"]*"', "", tag)
        return tag

    s = re.sub(r'(<a\b[^<>]*\sdata-manual="(it|en|es|fr)"[^<>]*>)', manual_tag, s)

    def repl(m: re.Match) -> str:
        attr, url = m.group(1), m.group(2)
        return f'{attr}="{rewrite_url(url, lang)}"'

    return HREF_RE.sub(repl, s)


def lang_switch(page: str, lang: str) -> str:
    items = []
    for code in LANGS:
        href = rel_href(lang, page, code, page)
        active = code == lang
        cls = " is-active" if active else ""
        current = ' aria-current="true"' if active else ""
        items.append(
            f'<a class="lang-btn{cls}" href="{href}" lang="{code}" hreflang="{code}"{current}>{LANG_BADGE[code]}</a>'
        )
    return (
        f'<div class="lang-switch" role="group" aria-label="{LANG_ARIA[lang]}">\n'
        + "\n".join("          " + i for i in items)
        + "\n        </div>"
    )


def footer_lang_links(page: str, lang: str) -> str:
    out = []
    for code in LANGS:
        href = rel_href(lang, page, code, page)
        current = ' aria-current="true"' if code == lang else ""
        out.append(f'<a href="{href}" lang="{code}" hreflang="{code}"{current}>{LANG_BADGE[code]}</a>')
    return " · ".join(out)


def json_ld_script(obj: dict) -> str:
    data = json.dumps(obj, ensure_ascii=False, indent=2).replace("</", "<\\/")
    return '<script type="application/ld+json">\n' + data + "\n  </script>"


def strip_tags(fragment: str) -> str:
    text = re.sub(r"<[^>]+>", "", fragment)
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def extract_faq(page_html: str) -> list[dict]:
    faq = []
    for m in re.finditer(
        r'<details class="faq-item">\s*<summary[^>]*>(.*?)</summary>\s*<p[^>]*>(.*?)</p>\s*</details>',
        page_html,
        re.S,
    ):
        faq.append({"q": strip_tags(m.group(1)), "a": strip_tags(m.group(2))})
    return faq


def page_videos(page: str, lang: str) -> list[tuple[str, str, str, str]]:
    """(episode, name, description, anchor) of the videos shown in a page, for the structured data."""
    meta = seo.META[lang]
    pm = meta["pages"][page]
    if "video" in pm:
        return [(pm["video"], pm["nav"], pm["description"], "video")]
    first = meta["pages"]["installazione"]
    trailer = ("trailer", meta["video0"]["name"], meta["video0"]["description"], "trailer")
    install = ("ep01", first["video_name"], first["video_description"], "video")
    if page == "index":
        return [trailer]
    if page == "installazione":
        return [install]
    if page == "video":
        others = [ep for ep in videopage.EPISODES if ep not in ("trailer", "ep01")]
        return [trailer, install] + [(ep, meta[f"video{int(ep[2:])}"]["name"], meta[f"video{int(ep[2:])}"]["description"], ep) for ep in others]
    return []


def seo_block(page: str, lang: str) -> str:
    meta = seo.META[lang]
    pm = meta["pages"][page]
    canonical = page_url(page, lang)
    lines = []
    lines.append(f'  <link rel="canonical" href="{canonical}">')
    for code in LANGS:
        lines.append(f'  <link rel="alternate" hreflang="{code}" href="{page_url(page, code)}">')
    lines.append(f'  <link rel="alternate" hreflang="x-default" href="{page_url(page, "en")}">')
    lines.append(f'  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">')
    lines.append(f'  <meta name="author" content="Forgia">')
    lines.append(f'  <meta name="keywords" content="{esc_attr(pm["keywords"])}">')
    lines.append(f'  <meta property="og:site_name" content="Forgia">')
    lines.append(f'  <meta property="og:type" content="website">')
    lines.append(f'  <meta property="og:locale" content="{seo.OG_LOCALES[lang]}">')
    for code in LANGS:
        if code != lang:
            lines.append(f'  <meta property="og:locale:alternate" content="{seo.OG_LOCALES[code]}">')
    lines.append(f'  <meta property="og:title" content="{esc_attr(pm["title"])}">')
    lines.append(f'  <meta property="og:description" content="{esc_attr(pm["description"])}">')
    lines.append(f'  <meta property="og:url" content="{canonical}">')
    lines.append(f'  <meta property="og:image" content="{seo.OG_IMAGE}">')
    lines.append(f'  <meta property="og:image:width" content="1200">')
    lines.append(f'  <meta property="og:image:height" content="630">')
    lines.append(f'  <meta property="og:image:alt" content="{esc_attr(meta["tagline"])}">')
    lines.append(f'  <meta name="twitter:card" content="summary_large_image">')
    lines.append(f'  <meta name="twitter:title" content="{esc_attr(pm["title"])}">')
    lines.append(f'  <meta name="twitter:description" content="{esc_attr(pm["description"])}">')
    lines.append(f'  <meta name="twitter:image" content="{seo.OG_IMAGE}">')

    website = {
        "@type": "WebSite",
        "@id": seo.SITE + "/#website",
        "name": "Forgia",
        "url": seo.SITE + "/",
        "inLanguage": lang,
        "description": seo.META[lang]["pages"]["index"]["description"],
    }
    website_full = {"@context": "https://schema.org", **website}
    lines.append("  " + json_ld_script(website_full).replace("\n", "\n  "))

    if page == "index":
        app = {
            "@context": "https://schema.org",
            "@type": "SoftwareApplication",
            "@id": seo.SITE + "/#software",
            "name": "Forgia",
            "alternateName": "Forgia — hosting gestito per Odoo",
            "applicationCategory": "BusinessApplication",
            "applicationSubCategory": "Odoo hosting platform",
            "operatingSystem": meta["operating_system"],
            "url": canonical,
            "description": pm["description"],
            "inLanguage": lang,
            "isAccessibleForFree": True,
            "license": "https://www.gnu.org/licenses/agpl-3.0.html",
            "sameAs": [GITHUB_URL],
            "offers": {
                "@type": "Offer",
                "price": "0",
                "priceCurrency": "EUR",
                "description": meta["free_note"],
            },
            "featureList": meta["features"],
            "isPartOf": {"@id": website["@id"]},
        }
        lines.append("  " + json_ld_script(app).replace("\n", "\n  "))
    else:
        web_page = {
            "@context": "https://schema.org",
            "@type": pm.get("type", "WebPage"),
            "@id": canonical + "#webpage",
            "url": canonical,
            "name": pm["title"],
            "description": pm["description"],
            "inLanguage": lang,
            "isPartOf": {"@id": website["@id"]},
            "breadcrumb": {"@id": canonical + "#breadcrumb"},
            "about": {"@id": seo.SITE + "/#software"},
        }
        if pm.get("type") == "TechArticle":
            web_page["headline"] = pm["nav"]
            web_page["image"] = seo.OG_IMAGE
        if "date" in pm:
            web_page["datePublished"] = web_page["dateModified"] = pm["date"]
            web_page["author"] = {"@type": "Organization", "name": "Forgia", "url": seo.SITE + "/"}
        lines.append("  " + json_ld_script(web_page).replace("\n", "\n  "))
        trail = [("index", meta["home_name"])]
        if "parent" in pm:
            trail.append((pm["parent"], meta["pages"][pm["parent"]]["nav"]))
        trail.append((page, pm["nav"]))
        crumbs = {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "@id": canonical + "#breadcrumb",
            "itemListElement": [
                {"@type": "ListItem", "position": i, "name": name, "item": page_url(key, lang)}
                for i, (key, name) in enumerate(trail, 1)
            ],
        }
        lines.append("  " + json_ld_script(crumbs).replace("\n", "\n  "))
    for ep, name, description, anchor in page_videos(page, lang):
        node = videopage.video_ld(ep, name, description, f"{canonical}#{anchor}", seo.SITE, page_url("video-" + ep, lang), lang if "video" in pm else None)
        lines.append("  " + json_ld_script(node).replace("\n", "\n  "))
    return "\n".join(lines)


def add_faq_ld(page_html: str, lang: str) -> str:
    faq = extract_faq(page_html)
    if not faq:
        return page_html
    obj = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "inLanguage": lang,
        "mainEntity": [
            {
                "@type": "Question",
                "name": item["q"],
                "acceptedAnswer": {"@type": "Answer", "text": item["a"]},
            }
            for item in faq
        ],
    }
    return page_html.replace("</head>", "  " + json_ld_script(obj).replace("\n", "\n  ") + "\n</head>", 1)


# Example values shown inside commands. They are not sentences, so they have no
# data-en: the Italian sources use the left column and every other language gets
# its own value, the same ones used in the GitHub READMEs.
EXAMPLES = {
    "tua@email.it": {"en": "you@email.com", "fr": "vous@email.com", "es": "tu@correo.com"},
    "IP-DELLA-VPS": {"en": "YOUR-VPS-IP", "fr": "IP-DU-VPS", "es": "IP-DEL-VPS"},
    "tuoutente@IP-DEL-NAS": {"en": "youruser@NAS-IP", "fr": "votreutilisateur@IP-DU-NAS", "es": "tuusuario@IP-DEL-NAS"},
    "odoo.tuodominio.it": {"en": "odoo.yourdomain.com", "fr": "odoo.votredomaine.com", "es": "odoo.tudominio.com"},
    "TOKEN=il-tuo-token": {"en": "TOKEN=your-token", "fr": "TOKEN=votre-jeton", "es": "TOKEN=tu-token"},
    "FORGIA_API_TOKEN=prova": {"en": "FORGIA_API_TOKEN=test", "fr": "FORGIA_API_TOKEN=test", "es": "FORGIA_API_TOKEN=prueba"},
    "acme.example.it": {"en": "acme.example.com", "fr": "acme.example.com", "es": "acme.example.com"},
}


def translate_examples(s: str, lang: str) -> str:
    if lang == "it":
        return s
    for it_value, values in EXAMPLES.items():
        s = s.replace(it_value, values[lang])
    return s


# Only in the Italian home (/), which is where people arrive by typing the address: opens the home in the
# language chosen in the menu or, on the first visit, in the browser's language (English if it is not one of ours).
# Nobody is moved from the other pages, from links inside the site or from search results, and search engines
# are left on the page they asked for, so that the Italian home stays indexed.
HOME_LANG_SCRIPT = """<script>
  (function () {
    var homes = { it: "", en: "en/", fr: "fr/", es: "es/" };
    try {
      if (/bot|crawl|spider|slurp|inspection|lighthouse|facebookexternalhit|preview/i.test(navigator.userAgent)) return;
      if (/[?&]lang=/.test(location.search)) return;
      var from = document.referrer ? new URL(document.referrer).hostname : "";
      if (from === location.hostname || /(^|\\.)(google|bing|duckduckgo|yahoo|ecosia|qwant|startpage|yandex)\\./.test(from)) return;
      var lang = null;
      try { lang = localStorage.getItem("forgia-lang"); } catch (e) { /* storage not available */ }
      if (!homes.hasOwnProperty(lang)) {
        var wanted = navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || ""];
        lang = "en";
        for (var i = 0; i < wanted.length; i++) {
          var code = String(wanted[i]).slice(0, 2).toLowerCase();
          if (homes.hasOwnProperty(code)) { lang = code; break; }
        }
      }
      if (lang !== "it") location.replace(homes[lang] + location.search + location.hash);
    } catch (e) { /* the page stays in Italian */ }
  })();
  </script>"""


def build_page(page: str, lang: str) -> str:
    is_manual = page in manual.SLUGS
    is_guide = page in guide.SLUGS
    is_video = page in videopage.SLUGS
    s = (SRC / ("manuale.html" if is_manual or is_guide or is_video else page + ".html")).read_text(encoding="utf-8")
    if is_guide or is_video:
        s = s.replace(' aria-current="page"', "", 1)  # the frame marks "Manual" in the menu

    # html language
    s = s.replace('<html lang="it" data-lang="it">', f'<html lang="{lang}">', 1)
    if '<html lang="' + lang + '">' not in s:
        raise SystemExit(f"missing <html> tag in {page}")

    # copy buttons
    copied, fail = COPY_LABELS[lang]
    s = s.replace(
        'data-copied-it="Copiato" data-copied-en="Copied"',
        f'data-copied="{copied}" data-copy-fail="{fail}"',
    )

    # translations: attributes first, then element contents
    s = translate_attributes(s, lang)
    s = translate_texts(s, lang)
    s = translate_examples(s, lang)

    # remove any leftover data-en attributes
    s = re.sub(r'\sdata-en="[^"]*"', "", s)
    if "data-en" in s:
        for m in re.finditer(r".{0,60}data-en.{0,60}", s):
            print("leftover data-en:", m.group(0)[:140])

    # links
    s = rewrite_links(s, lang)

    # placeholders
    if is_manual:
        home = (rel_href(lang, page, lang, "index"), seo.META[lang]["home_name"])
        install = rewrite_url("installazione.html#installa", lang)
        pdf = rewrite_url("manuali/Forgia-Manuale-IT.pdf", lang)
        s = s.replace("<!--MANUAL-->", manual.body(page, lang, home, install, pdf, COPY_LABELS[lang]))
    if is_guide:
        s = s.replace("<!--MANUAL-->", guide.body(
            page, lang, lambda key: rel_href(lang, page, lang, key), lambda text: translate_examples(text, lang),
            COPY_LABELS[lang], seo.META[lang]["home_name"]))
    if is_video:
        s = s.replace("<!--MANUAL-->", videopage.body(
            page, lang, lambda key: rel_href(lang, page, lang, key), "" if lang == "it" else "../", seo.META[lang]["home_name"]))
    pm = seo.META[lang]["pages"][page]
    s = re.sub(r"<title>.*?</title>", lambda _: f"<title>{esc_text(pm['title'])}</title>", s, count=1, flags=re.S)
    s = re.sub(
        r'<meta name="description" content="[^"]*">',
        lambda _: f'<meta name="description" content="{esc_attr(pm["description"])}">',
        s,
        count=1,
    )
    s = s.replace("<!--LANGSWITCH-->", lang_switch(page, lang))
    s = s.replace("<!--LANGLINKS-->", footer_lang_links(page, lang))
    s = s.replace("{{REGISTER_URL}}", REGISTER_URL)
    s = s.replace("{{REPORT_URL}}", REPORT_URL)
    seo_html = seo_block(page, lang)
    if page == "index" and lang == "it":
        seo_html += "\n  " + HOME_LANG_SCRIPT
    s = s.replace("<!--SEO-->", seo_html)
    if page == "index":
        s = add_faq_ld(s, lang)
    return s


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def build_sitemap() -> str:
    today = date.today().isoformat()
    out = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml" xmlns:video="http://www.google.com/schemas/sitemap-video/1.1">',
    ]
    for page in ALL_PAGES:
        for lang in LANGS:
            out.append("  <url>")
            out.append(f"    <loc>{page_url(page, lang)}</loc>")
            out.append(f"    <lastmod>{today}</lastmod>")
            out.append(f"    <changefreq>{'weekly' if page == 'index' else 'monthly'}</changefreq>")
            out.append(f"    <priority>{'1.0' if page == 'index' else '0.8'}</priority>")
            for code in LANGS:
                out.append(f'    <xhtml:link rel="alternate" hreflang="{code}" href="{page_url(page, code)}"/>')
            out.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{page_url(page, "en")}"/>')
            pm = seo.META[lang]["pages"][page]
            if "video" in pm:
                ep = pm["video"]
                base = f"{seo.SITE}/assets/video/"
                out.append("    <video:video>")
                out.append(f"      <video:thumbnail_loc>{base}{videopage.poster(ep)}</video:thumbnail_loc>")
                out.append(f"      <video:title>{esc_attr(pm['nav'])}</video:title>")
                out.append(f"      <video:description>{esc_attr(pm['description'])}</video:description>")
                out.append(f"      <video:content_loc>{base}{videopage.CARDS[ep]['file']}.mp4</video:content_loc>")
                out.append(f"      <video:duration>{videopage.seconds(ep)}</video:duration>")
                out.append(f"      <video:publication_date>{videopage.DATES[ep]}</video:publication_date>")
                out.append("    </video:video>")
            out.append("  </url>")
    out.append("</urlset>")
    out.append("")
    return "\n".join(out)


def build_robots() -> str:
    return (
        "User-agent: *\n"
        "Allow: /\n"
        "\n"
        f"Sitemap: {seo.SITE}/sitemap.xml\n"
    )


def main() -> int:
    written = []
    for page in ALL_PAGES:
        for lang in LANGS:
            out = build_page(page, lang)
            write(ROOT / out_rel(page, lang), out)
            written.append(out_rel(page, lang))
    write(ROOT / "sitemap.xml", build_sitemap())
    write(ROOT / "robots.txt", build_robots())

    if any(missing.values()):
        for lang, items in missing.items():
            if items:
                print(f"MISSING {lang} translations ({len(items)}):")
                for item in sorted(items):
                    print("  -", item[:160])
        return 1

    print(f"Built {len(written)} pages + sitemap.xml + robots.txt")
    for w in written:
        print("  ", w)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
