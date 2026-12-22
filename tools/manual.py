#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The user manual as web pages.

The text is the same as the PDF manuals: tools/manual/{it,en,fr,es}.json are
copies of the content_*.py files the PDFs are generated from. After changing
the manuals, refresh them and rebuild the site:

    python tools/manual.py C:\\odoo\\Forgia\\docs
    python tools/build.py

One page per chapter, one for the appendices and one with the contents. The
frame (header and footer) is src/manuale.html; build.py puts the body in place
of <!--MANUAL-->.
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent / "manual"
LANGS = ["it", "en", "fr", "es"]

# page key -> file name per language. "manuale" is the contents page.
SLUGS = {
    "manuale": {"it": "manuale", "en": "manual", "fr": "manuel", "es": "manual"},
    "manuale-1": {"it": "manuale-cos-e-forgia", "en": "manual-what-is-forgia", "fr": "manuel-qu-est-ce-que-forgia", "es": "manual-que-es-forgia"},
    "manuale-2": {"it": "manuale-installazione", "en": "manual-installation", "fr": "manuel-installation", "es": "manual-instalacion"},
    "manuale-3": {"it": "manuale-configurazione", "en": "manual-configuration", "fr": "manuel-configuration", "es": "manual-configuracion"},
    "manuale-4": {"it": "manuale-progetti", "en": "manual-projects", "fr": "manuel-projets", "es": "manual-proyectos"},
    "manuale-5": {"it": "manuale-branch-ambienti", "en": "manual-branches-environments", "fr": "manuel-branches-environnements", "es": "manual-branches-entornos"},
    "manuale-6": {"it": "manuale-build-log-shell", "en": "manual-builds-logs-shell", "fr": "manuel-builds-logs-shell", "es": "manual-builds-logs-shell"},
    "manuale-7": {"it": "manuale-backup-ripristino", "en": "manual-backup-restore", "fr": "manuel-sauvegarde-restauration", "es": "manual-copias-restauracion"},
    "manuale-8": {"it": "manuale-monitoraggio-sistema", "en": "manual-monitoring-system", "fr": "manuel-supervision-systeme", "es": "manual-monitorizacion-sistema"},
    "manuale-9": {"it": "manuale-sicurezza-manutenzione", "en": "manual-security-maintenance", "fr": "manuel-securite-maintenance", "es": "manual-seguridad-mantenimiento"},
    "manuale-10": {"it": "manuale-api", "en": "manual-api", "fr": "manuel-api", "es": "manual-api"},
    "manuale-app": {"it": "manuale-appendici", "en": "manual-appendices", "fr": "manuel-annexes", "es": "manual-apendices"},
}
PAGES = list(SLUGS)

UI = {
    "it": {"manual": "Manuale", "h1": "Manuale di Forgia.", "apps": "Appendici", "chapter": "Capitolo", "contents": "Indice", "inpage": "In questa pagina",
           "intro": "Installare, configurare e usare Forgia sul tuo server: progetti, branch, build, backup, monitoraggio, sicurezza e API. È lo stesso testo del manuale PDF, un capitolo per pagina.",
           "pdf": "Scarica il PDF", "install": "Installa Forgia", "prev": "Precedente", "next": "Successivo", "copy": "Copia", "chapters": "Capitoli del manuale"},
    "en": {"manual": "Manual", "h1": "Forgia manual.", "apps": "Appendices", "chapter": "Chapter", "contents": "Contents", "inpage": "On this page",
           "intro": "Install, configure and use Forgia on your own server: projects, branches, builds, backups, monitoring, security and the API. The same text as the PDF manual, one chapter per page.",
           "pdf": "Download the PDF", "install": "Install Forgia", "prev": "Previous", "next": "Next", "copy": "Copy", "chapters": "Manual chapters"},
    "fr": {"manual": "Manuel", "h1": "Manuel de Forgia.", "apps": "Annexes", "chapter": "Chapitre", "contents": "Sommaire", "inpage": "Sur cette page",
           "intro": "Installer, configurer et utiliser Forgia sur votre serveur : projets, branches, builds, sauvegardes, supervision, sécurité et API. Le même texte que le manuel PDF, un chapitre par page.",
           "pdf": "Télécharger le PDF", "install": "Installer Forgia", "prev": "Précédent", "next": "Suivant", "copy": "Copier", "chapters": "Chapitres du manuel"},
    "es": {"manual": "Manual", "h1": "Manual de Forgia.", "apps": "Apéndices", "chapter": "Capítulo", "contents": "Índice", "inpage": "En esta página",
           "intro": "Instalar, configurar y usar Forgia en tu servidor: proyectos, branches, builds, copias de seguridad, monitorización, seguridad y API. El mismo texto que el manual PDF, un capítulo por página.",
           "pdf": "Descargar el PDF", "install": "Instalar Forgia", "prev": "Anterior", "next": "Siguiente", "copy": "Copiar", "chapters": "Capítulos del manual"},
}

# (title, description) for search engines
META = {
    "it": {
        "manuale": ("Manuale di Forgia: hosting Odoo sul tuo server, guida completa", "Il manuale completo di Forgia, l'alternativa open source a Odoo.sh: installazione, configurazione, progetti, branch, build, backup, monitoraggio, sicurezza e API."),
        "manuale-1": ("Che cos'è Forgia e come funziona | Manuale Forgia", "A chi serve Forgia, come funziona, produzione, staging e sviluppo per Odoo, differenze con Odoo.sh e limiti da conoscere prima di iniziare."),
        "manuale-2": ("Installare Odoo su VPS o NAS con Forgia | Manuale", "Requisiti e installazione di Forgia per ospitare Odoo su una VPS Linux, un NAS Synology o in locale: comandi, porte, HTTPS e certificati."),
        "manuale-3": ("Configurare Forgia: utenti, ruoli, GitHub | Manuale", "Variabili di configurazione, utenti, ruoli e collaboratori, token di emergenza e collegamento a GitHub: come preparare Forgia per ospitare Odoo."),
        "manuale-4": ("Creare un progetto Odoo da GitHub | Manuale Forgia", "Creare e gestire i progetti Odoo in Forgia: repository GitHub, versione di Odoo, webhook, domini e impostazioni del progetto."),
        "manuale-5": ("Branch Odoo: produzione, staging, sviluppo | Manuale Forgia", "Come funzionano i branch di produzione, staging e sviluppo per Odoo in Forgia: creazione, copia del database, merge e operazioni quotidiane."),
        "manuale-6": ("Build Odoo, log, shell ed editor online | Manuale Forgia", "Build automatiche di Odoo a ogni push, log in diretta, shell, accesso al database, email di prova ed editor online: il capitolo sul lavoro quotidiano."),
        "manuale-7": ("Backup e ripristino di Odoo | Manuale Forgia", "Backup automatici e manuali di Odoo, copie fuori sede su SFTP e S3, ripristino e import da Odoo.sh: come proteggere database e file con Forgia."),
        "manuale-8": ("Monitoraggio di Odoo e aggiornamenti | Manuale Forgia", "Controllare server e istanze Odoo da Forgia: monitoraggio, notifiche, aggiornamenti, server di riserva, strumenti per il database e assistente."),
        "manuale-9": ("Sicurezza e manutenzione di un server Odoo | Manuale Forgia", "Proteggere e mantenere un server Odoo con Forgia: accessi, token, aggiornamenti e controlli periodici."),
        "manuale-10": ("API di Forgia: gestire Odoo da script | Manuale", "Riferimento delle API di Forgia: autenticazione, endpoint per progetti, branch, build e backup, webhook ed esempi pronti con curl."),
        "manuale-app": ("Risoluzione problemi, variabili e comandi | Manuale Forgia", "Variabili d'ambiente, comandi utili, risoluzione dei problemi, glossario e struttura dei file di Forgia, l'hosting Odoo sul tuo server."),
    },
    "en": {
        "manuale": ("Forgia manual: self-hosted Odoo hosting, the complete guide", "The complete manual of Forgia, the open-source alternative to Odoo.sh: installation, configuration, projects, branches, builds, backups, monitoring, security, API."),
        "manuale-1": ("What Forgia is and how it works | Forgia manual", "Who Forgia is for, how it works, production, staging and development for Odoo, how it differs from Odoo.sh and the limits to know before you start."),
        "manuale-2": ("Install Odoo on a VPS or NAS with Forgia | Manual", "Requirements and installation of Forgia to host Odoo on a Linux VPS, a Synology NAS or locally: commands, ports, HTTPS and certificates."),
        "manuale-3": ("Configure Forgia: users, roles, GitHub | Manual", "Configuration variables, users, roles and collaborators, emergency token and GitHub connection: how to prepare Forgia to host Odoo."),
        "manuale-4": ("Create an Odoo project from GitHub | Forgia manual", "Create and manage Odoo projects in Forgia: GitHub repository, Odoo version, webhook, domains and project settings."),
        "manuale-5": ("Odoo branches: production, staging, development | Forgia", "How production, staging and development branches work for Odoo in Forgia: creation, database copies, merges and everyday operations."),
        "manuale-6": ("Odoo builds, logs, shell and online editor | Forgia manual", "Automatic Odoo builds on every push, live logs, shell, database access, test email and online editor: the chapter on everyday work."),
        "manuale-7": ("Odoo backup and restore | Forgia manual", "Automatic and manual Odoo backups, off-site copies over SFTP and S3, restore and import from Odoo.sh: protect databases and files with Forgia."),
        "manuale-8": ("Odoo monitoring and updates | Forgia manual", "Check servers and Odoo instances from Forgia: monitoring, notifications, updates, standby server, database tools and assistant."),
        "manuale-9": ("Security and maintenance of an Odoo server | Forgia manual", "Protect and maintain an Odoo server with Forgia: access, tokens, updates and periodic checks."),
        "manuale-10": ("Forgia API: manage Odoo from scripts | Manual", "Forgia API reference: authentication, endpoints for projects, branches, builds and backups, webhooks and ready-made curl examples."),
        "manuale-app": ("Troubleshooting, variables and commands | Forgia manual", "Environment variables, useful commands, troubleshooting, glossary and file layout of Forgia, Odoo hosting on your own server."),
    },
    "fr": {
        "manuale": ("Manuel de Forgia : hébergement Odoo sur votre serveur", "Le manuel complet de Forgia, l'alternative open source à Odoo.sh : installation, configuration, projets, branches, builds, sauvegardes, supervision, sécurité et API."),
        "manuale-1": ("Qu'est-ce que Forgia et comment ça marche | Manuel Forgia", "À qui s'adresse Forgia, comment il fonctionne, production, staging et développement pour Odoo, différences avec Odoo.sh et limites à connaître."),
        "manuale-2": ("Installer Odoo sur un VPS ou un NAS avec Forgia | Manuel", "Prérequis et installation de Forgia pour héberger Odoo sur un VPS Linux, un NAS Synology ou en local : commandes, ports, HTTPS et certificats."),
        "manuale-3": ("Configurer Forgia : utilisateurs, rôles, GitHub | Manuel", "Variables de configuration, utilisateurs, rôles et collaborateurs, jeton de secours et connexion à GitHub : préparer Forgia pour héberger Odoo."),
        "manuale-4": ("Créer un projet Odoo depuis GitHub | Manuel Forgia", "Créer et gérer les projets Odoo dans Forgia : dépôt GitHub, version d'Odoo, webhook, domaines et paramètres du projet."),
        "manuale-5": ("Branches Odoo : production, staging, développement | Forgia", "Comment fonctionnent les branches de production, de staging et de développement pour Odoo dans Forgia : création, copie de la base, merge et opérations courantes."),
        "manuale-6": ("Builds Odoo, logs, shell et éditeur en ligne | Manuel Forgia", "Builds Odoo automatiques à chaque push, logs en direct, shell, accès à la base, e-mails de test et éditeur en ligne : le travail quotidien."),
        "manuale-7": ("Sauvegarde et restauration d'Odoo | Manuel Forgia", "Sauvegardes Odoo automatiques et manuelles, copies hors site en SFTP et S3, restauration et import depuis Odoo.sh avec Forgia."),
        "manuale-8": ("Supervision d'Odoo et mises à jour | Manuel Forgia", "Surveiller les serveurs et les instances Odoo depuis Forgia : supervision, notifications, mises à jour, serveur de secours, outils de base de données et assistant."),
        "manuale-9": ("Sécurité et maintenance d'un serveur Odoo | Manuel Forgia", "Protéger et maintenir un serveur Odoo avec Forgia : accès, jetons, mises à jour et contrôles réguliers."),
        "manuale-10": ("API de Forgia : gérer Odoo par script | Manuel", "Référence de l'API de Forgia : authentification, points d'accès pour projets, branches, builds et sauvegardes, webhooks et exemples curl."),
        "manuale-app": ("Dépannage, variables et commandes | Manuel Forgia", "Variables d'environnement, commandes utiles, dépannage, glossaire et organisation des fichiers de Forgia, l'hébergement Odoo sur votre serveur."),
    },
    "es": {
        "manuale": ("Manual de Forgia: hosting Odoo en tu servidor, guía completa", "El manual completo de Forgia, la alternativa open source a Odoo.sh: instalación, configuración, proyectos, branches, builds, copias, monitorización, seguridad y API."),
        "manuale-1": ("Qué es Forgia y cómo funciona | Manual de Forgia", "Para quién es Forgia, cómo funciona, producción, staging y desarrollo para Odoo, diferencias con Odoo.sh y límites que conviene conocer."),
        "manuale-2": ("Instalar Odoo en un VPS o NAS con Forgia | Manual", "Requisitos e instalación de Forgia para alojar Odoo en un VPS Linux, un NAS Synology o en local: comandos, puertos, HTTPS y certificados."),
        "manuale-3": ("Configurar Forgia: usuarios, roles, GitHub | Manual", "Variables de configuración, usuarios, roles y colaboradores, token de emergencia y conexión con GitHub: cómo preparar Forgia para alojar Odoo."),
        "manuale-4": ("Crear un proyecto Odoo desde GitHub | Manual de Forgia", "Crear y gestionar proyectos Odoo en Forgia: repositorio de GitHub, versión de Odoo, webhook, dominios y ajustes del proyecto."),
        "manuale-5": ("Branches de Odoo: producción, staging, desarrollo | Forgia", "Cómo funcionan los branches de producción, staging y desarrollo para Odoo en Forgia: creación, copia de la base de datos, merge y operaciones diarias."),
        "manuale-6": ("Builds de Odoo, logs, shell y editor online | Manual Forgia", "Builds automáticos de Odoo con cada push, logs en directo, shell, acceso a la base de datos, correo de prueba y editor online: el trabajo diario."),
        "manuale-7": ("Copias de seguridad y restauración de Odoo | Manual Forgia", "Copias de seguridad de Odoo automáticas y manuales, copias externas por SFTP y S3, restauración e importación desde Odoo.sh con Forgia."),
        "manuale-8": ("Monitorización de Odoo y actualizaciones | Manual Forgia", "Controlar servidores e instancias Odoo desde Forgia: monitorización, notificaciones, actualizaciones, servidor de reserva, herramientas de base de datos y asistente."),
        "manuale-9": ("Seguridad y mantenimiento de un servidor Odoo | Manual Forgia", "Proteger y mantener un servidor Odoo con Forgia: accesos, tokens, actualizaciones y controles periódicos."),
        "manuale-10": ("API de Forgia: gestionar Odoo con scripts | Manual", "Referencia de la API de Forgia: autenticación, endpoints de proyectos, branches, builds y copias, webhooks y ejemplos con curl."),
        "manuale-app": ("Resolución de problemas, variables y comandos | Forgia", "Variables de entorno, comandos útiles, resolución de problemas, glosario y estructura de los archivos de Forgia, hosting Odoo en tu servidor."),
    },
}

KEYWORDS = {
    "it": "manuale Forgia, guida Odoo hosting, alternativa a Odoo.sh, Odoo self-hosted",
    "en": "Forgia manual, Odoo hosting guide, Odoo.sh alternative, self-hosted Odoo",
    "fr": "manuel Forgia, guide hébergement Odoo, alternative à Odoo.sh, Odoo auto-hébergé",
    "es": "manual Forgia, guía hosting Odoo, alternativa a Odoo.sh, Odoo self-hosted",
}

SECTION = re.compile(r"^(\d+\.\d+)\s+(.*)$", re.S)
# a section number inside the text: "(8.9)", "sezione 8.12", "6.10 e 7.2"; never a piece of a longer number or version
REF = re.compile(r"(?<![\w.,/:=-])(\d{1,2}\.\d{1,2})(?!:\d|[\w/%]|[.,]\d|\s?(?:GB|MB|TB|LTS)\b)")
TOKEN = re.compile(r"(<code>.*?</code>|<[^>]+>)", re.S)

ICON_DOWNLOAD = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 4v11M7 10l5 5 5-5M5 20h14"/></svg>'

_cache: dict[str, dict] = {}


def load(lang: str) -> dict:
    """The manual of one language, split into pages: {key: {title, num, blocks, sections}}."""
    if lang in _cache:
        return _cache[lang]
    raw = json.loads((DATA / f"{lang}.json").read_text(encoding="utf-8"))
    pages: dict[str, dict] = {}
    refs: dict[str, tuple[str, str]] = {}
    current = None
    for block in raw["blocks"]:
        kind = block[0]
        if kind == "ch":
            current = {"num": block[1], "title": block[2], "blocks": [], "sections": []}
            pages["manuale-" + block[1]] = current
            continue
        if kind == "app":
            current = pages.setdefault("manuale-app", {"num": None, "title": UI[lang]["apps"], "blocks": [], "sections": []})
            anchor = "app-" + block[1].lower()
            title = f"{raw['L']['appendix']} {block[1]}. {block[2]}"
            current["sections"].append((anchor, title))
            current["blocks"].append(["h2", anchor, title])
            continue
        if kind == "h2":
            m = SECTION.match(block[1])
            if not m:
                raise SystemExit(f"manual {lang}: section without a number: {block[1]!r}")
            anchor = "s" + m.group(1).replace(".", "-")
            current["sections"].append((anchor, block[1]))
            current["blocks"].append(["h2", anchor, block[1]])
            refs[m.group(1)] = (next(k for k, v in pages.items() if v is current), anchor)
            continue
        current["blocks"].append(block)
    if list(pages) != PAGES[1:]:
        raise SystemExit(f"manual {lang}: chapters {list(pages)} do not match SLUGS")
    _cache[lang] = {"L": raw["L"], "pages": pages, "refs": refs}
    return _cache[lang]


def href(page: str, lang: str) -> str:
    return SLUGS[page][lang] + ".html"


def inline(text: str, page: str, lang: str) -> str:
    """ReportLab markup to HTML, with links on the numbers of the other sections."""
    text = re.sub(r'<font name="Consolas">(.*?)</font>', r"<code>\1</code>", text, flags=re.S)
    text = re.sub(r"&(?!#?\w+;)", "&amp;", text)
    refs = load(lang)["refs"]

    def link(m: re.Match) -> str:
        if m.group(1) not in refs:
            return m.group(0)
        target, anchor = refs[m.group(1)]
        return f'<a href="{"" if target == page else href(target, lang)}#{anchor}">{m.group(1)}</a>'

    parts = TOKEN.split(text)
    out = "".join(p if p.startswith("<") else REF.sub(link, p) for p in parts)
    if re.search(r"<(?!/?(?:b|i|code|br|a)\b)", out):
        raise SystemExit(f"manual {lang}/{page}: unexpected markup in {out[:120]!r}")
    return out


def render_blocks(blocks: list, page: str, lang: str, copied: tuple[str, str]) -> str:
    ui = UI[lang]
    t = lambda s: inline(str(s), page, lang)  # noqa: E731
    out, n_code = [], 0
    for b in blocks:
        kind = b[0]
        if kind == "h2":
            out.append(f'<h2 id="{b[1]}">{html.escape(html.unescape(b[2]), quote=False)}</h2>')
        elif kind == "h3":
            out.append(f"<h3>{t(b[1])}</h3>")
        elif kind == "lead":
            out.append(f'<p class="man-lead">{t(b[1])}</p>')
        elif kind == "p":
            out.append(f"<p>{t(b[1])}</p>")
        elif kind in ("ul", "ol"):
            out.append(f"<{kind}>\n" + "\n".join(f"<li>{t(x)}</li>" for x in b[1]) + f"\n</{kind}>")
        elif kind == "table":
            head = "".join(f'<th scope="col">{t(h)}</th>' for h in b[1])
            rows = "\n".join("<tr>" + "".join(f"<td>{t(c)}</td>" for c in row) + "</tr>" for row in b[2])
            wide = " man-wide" if len(b[1]) > 3 else ""
            out.append(f'<div class="man-table{wide}" tabindex="0"><table>\n<thead><tr>{head}</tr></thead>\n<tbody>\n{rows}\n</tbody>\n</table></div>')
        elif kind in ("note", "warn", "tip"):
            out.append(f'<div class="man-box man-{kind}"><strong>{t(b[1])}</strong><p>{t(b[2])}</p></div>')
        elif kind == "code":
            n_code += 1
            code = html.escape(b[1].strip("\n"), quote=False)
            out.append(
                f'<div class="code-wrap"><pre class="code" id="code{n_code}"><code>{code}</code></pre>'
                f'<button class="copy-btn" type="button" data-copy="#code{n_code}" data-copied="{copied[0]}" data-copy-fail="{copied[1]}">{ui["copy"]}</button></div>'
            )
        elif kind not in ("sp", "pb"):
            raise SystemExit(f"manual {lang}: unknown block {kind!r}")
    return "\n".join(out)


def plain(text: str) -> str:
    return html.escape(html.unescape(re.sub(r"<[^>]+>", "", text)), quote=False)


def label(page: str, lang: str) -> str:
    p = load(lang)["pages"][page]
    return plain(f"{p['num']}. {p['title']}" if p["num"] else p["title"])


def body(page: str, lang: str, home: str, install: str, pdf: str, copied: tuple[str, str]) -> str:
    """Everything inside <main> for a manual page."""
    ui, man = UI[lang], load(lang)
    contents = href("manuale", lang)
    version = plain(man["L"]["header_right"])
    download = f'<a class="btn btn-primary" href="{pdf}" download>{ICON_DOWNLOAD}<span>{ui["pdf"]}</span></a>'
    if page == "manuale":
        cards = []
        for key in PAGES[1:]:
            p = man["pages"][key]
            items = "\n".join(f'<li><a href="{href(key, lang)}#{a}">{plain(s)}</a></li>' for a, s in p["sections"])
            cards.append(f'<section class="man-card">\n<h2><a href="{href(key, lang)}">{label(key, lang)}</a></h2>\n<ul>\n{items}\n</ul>\n</section>')
        return f'''<section class="page-hero">
      <div class="wrap">
        <div class="breadcrumb"><a href="{home[0]}">{home[1]}</a><span>/</span><span>{ui["manual"]}</span></div>
        <span class="kicker">{version}</span>
        <h1>{ui["h1"]}</h1>
        <p>{ui["intro"]}</p>
        <div class="page-hero-actions">
          {download}
          <a class="btn btn-ghost" href="{install}">{ui["install"]}</a>
        </div>
      </div>
    </section>
    <div class="wrap man-index">
{chr(10).join(cards)}
    </div>'''

    p = man["pages"][page]
    pos = PAGES.index(page)
    side = "\n".join(
        f'<li><a href="{href(k, lang)}"{" aria-current=" + chr(34) + "page" + chr(34) if k == page else ""}>{label(k, lang)}</a></li>' for k in PAGES[1:]
    )
    toc = "\n".join(f'<li><a href="#{a}">{plain(s)}</a></li>' for a, s in p["sections"])
    nav = []
    if pos > 1:
        nav.append(f'<a class="man-prev" rel="prev" href="{href(PAGES[pos - 1], lang)}"><small>{ui["prev"]}</small>{label(PAGES[pos - 1], lang)}</a>')
    if pos + 1 < len(PAGES):
        nav.append(f'<a class="man-next" rel="next" href="{href(PAGES[pos + 1], lang)}"><small>{ui["next"]}</small>{label(PAGES[pos + 1], lang)}</a>')
    kicker = f'{ui["chapter"]} {p["num"]} · {version}' if p["num"] else version
    return f'''<section class="page-hero page-hero-compact">
      <div class="wrap">
        <div class="breadcrumb"><a href="{home[0]}">{home[1]}</a><span>/</span><a href="{contents}">{ui["manual"]}</a><span>/</span><span>{plain(p["title"])}</span></div>
        <span class="kicker">{kicker}</span>
        <h1>{plain(p["title"])}</h1>
        <div class="page-hero-actions">
          {download}
        </div>
      </div>
    </section>
    <div class="wrap man-layout">
      <nav class="man-side" aria-label="{ui["chapters"]}">
        <a class="man-side-title" href="{contents}">{ui["contents"]}</a>
        <ul>
{side}
        </ul>
        <a class="man-side-pdf" href="{pdf}" download>{ui["pdf"]}</a>
      </nav>
      <article class="man-text">
        <nav class="man-toc" aria-label="{ui["inpage"]}">
          <strong>{ui["inpage"]}</strong>
          <ul>
{toc}
          </ul>
        </nav>
{render_blocks(p["blocks"], page, lang, copied)}
        <nav class="man-pager" aria-label="{ui["chapters"]}">
          {chr(10).join(nav)}
        </nav>
      </article>
    </div>'''


def seo_entry(page: str, lang: str) -> dict:
    title, description = META[lang][page]
    nav = UI[lang]["manual"] if page == "manuale" else html.unescape(load(lang)["pages"][page]["title"])
    entry = {"nav": nav, "title": title, "description": description, "keywords": KEYWORDS[lang]}
    if page != "manuale":
        entry["parent"] = "manuale"
        entry["type"] = "TechArticle"
    return entry


def import_docs(folder: str) -> None:
    """Copy the text of the PDF manuals (content_*.py) into tools/manual/*.json."""
    sys.path.insert(0, str(Path(folder).resolve()))
    sys.dont_write_bytecode = True
    shapes = {}
    DATA.mkdir(exist_ok=True)
    for lang in LANGS:
        mod = __import__("content_" + lang)
        shapes[lang] = [b[0] for b in mod.BLOCKS]
        if shapes[lang] != shapes["it"]:
            raise SystemExit(f"the {lang} manual does not have the same blocks as the Italian one")
        data = {"L": {k: mod.L[k] for k in ("appendix", "header_right")}, "blocks": mod.BLOCKS}
        (DATA / f"{lang}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        print("ok ", lang, len(mod.BLOCKS), "blocks")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python tools/manual.py <folder with content_it.py ...>")
    import_docs(sys.argv[1])
