#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Multilingual subtitles for Episode 2 (IT / EN / FR / ES).

Reads the cue times from ep02-first-project/ep02-first-project.srt (English),
translates the 14 cues and writes SRT (YouTube) and WebVTT (website <track>) files.
"""
from __future__ import annotations

import re
from pathlib import Path

VIDEO_ROOT = Path(__file__).resolve().parent.parent
EP = VIDEO_ROOT / "ep02-first-project"
SITE_VIDEO = Path(r"C:\Users\mauri\Documents\Progetto predefinito\forgia-site\assets\video")
BASE = "ep02-first-project"

T = {
    "en": [
        "In this episode we create our first project on Forgia and deploy it from GitHub.",
        "Forgia is open source and free: let's see how projects, branches and builds work.",
        "This is the console, with a demo project already in the list. Click New project.",
        "Choose a name, for example acme-shop; the Odoo version - 18.0 here - and the edition: Community or Enterprise.",
        "Next, the GitHub repository, in owner slash name form. If the repository does not exist yet, you can tick Create the repository on GitHub: Forgia creates it with a first commit, the production branch and the webhook.",
        "If the repository already exists, paste a GitHub token with read and write access, and press Create and start.",
        "Forgia creates the production branch and starts the first build. The Build tab lists every build with its commit, author and result: the first one has already succeeded.",
        "Every branch has its own tools: build log, server log, slow queries, shell, monitoring and backup. Let's open the Project tab.",
        "Here you find the GitHub repository and the webhook: payload URL, secret, a button to check it, and Forgia can even fix it for you.",
        "Now a development branch: open Development in the sidebar, click plus Branch, type the same name as on GitHub - for example feature slash margins - and press Create.",
        "The new branch gets its own database, its own address and its own build. Open it to find the same tools, plus the editor, Restart Odoo and Deploy to production.",
        "When the branch is ready, Deploy to production merges it and rebuilds production, with a backup first and automatic rollback if something fails.",
        "In the next episode: backups and restore.",
        "Forgia is open source and free: the code is on GitHub, and the guide is at forgiash.com.",
    ],
    "it": [
        "In questo episodio creiamo il nostro primo progetto su Forgia e lo pubblichiamo da GitHub.",
        "Forgia è open source e gratuito: vediamo come funzionano progetti, branch e build.",
        "Questa è la console, con un progetto demo già in elenco. Clicca Nuovo progetto.",
        "Scegli un nome, per esempio acme-shop; la versione di Odoo — 18.0 qui — e l'edizione: Community o Enterprise.",
        "Poi il repository GitHub, nella forma proprietario/nome. Se il repository non esiste ancora, puoi spuntare Crea il repository su GitHub: Forgia lo crea con un primo commit, il branch di produzione e il webhook.",
        "Se il repository esiste già, incolla un token GitHub con accesso in lettura e scrittura e premi Crea e avvia.",
        "Forgia crea il branch di produzione e avvia la prima build. La scheda Build elenca ogni build con commit, autore ed esito: la prima è già riuscita.",
        "Ogni branch ha i suoi strumenti: log della build, log del server, query lente, shell, monitoraggio e backup. Apriamo la scheda Progetto.",
        "Qui trovi il repository GitHub e il webhook: payload URL, secret, un pulsante per verificarlo e Forgia può anche sistemarlo per te.",
        "Ora un branch di sviluppo: apri Sviluppo nella barra laterale, clicca + Branch, scrivi lo stesso nome che hai su GitHub — per esempio feature/margins — e premi Crea.",
        "Il nuovo branch ha il suo database, il suo indirizzo e la sua build. Aprilo per trovare gli stessi strumenti, più l'editor, Riavvia Odoo e Deploy to production.",
        "Quando il branch è pronto, Deploy to production lo unisce e ricostruisce la produzione, con un backup prima e ritorno indietro automatico se qualcosa va storto.",
        "Nel prossimo episodio: backup e ripristino.",
        "Forgia è open source e gratuito: il codice è su GitHub e la guida è su forgiash.com.",
    ],
    "fr": [
        "Dans cet épisode, nous créons notre premier projet sur Forgia et le déployons depuis GitHub.",
        "Forgia est open source et gratuit : voyons comment fonctionnent projets, branches et builds.",
        "Voici la console, avec un projet de démonstration déjà dans la liste. Cliquez sur Nouveau projet.",
        "Choisissez un nom, par exemple acme-shop ; la version d'Odoo — 18.0 ici — et l'édition : Community ou Enterprise.",
        "Ensuite, le dépôt GitHub, sous la forme propriétaire/nom. Si le dépôt n'existe pas encore, vous pouvez cocher Créer le dépôt sur GitHub : Forgia le crée avec un premier commit, la branche de production et le webhook.",
        "Si le dépôt existe déjà, collez un jeton GitHub avec accès en lecture et écriture, et cliquez sur Créer et démarrer.",
        "Forgia crée la branche de production et lance le premier build. L'onglet Build liste chaque build avec son commit, son auteur et son résultat : le premier a déjà réussi.",
        "Chaque branche a ses outils : journal du build, journal du serveur, requêtes lentes, shell, surveillance et sauvegarde. Ouvrons l'onglet Projet.",
        "Ici vous trouvez le dépôt GitHub et le webhook : URL de payload, secret, un bouton pour le vérifier, et Forgia peut même le réparer pour vous.",
        "Maintenant une branche de développement : ouvrez Développement dans la barre latérale, cliquez sur + Branch, saisissez le même nom que sur GitHub — par exemple feature/margins — et cliquez sur Créer.",
        "La nouvelle branche a sa base de données, sa propre adresse et son propre build. Ouvrez-la pour retrouver les mêmes outils, plus l'éditeur, Redémarrer Odoo et Deploy to production.",
        "Quand la branche est prête, Deploy to production la fusionne et reconstruit la production, avec une sauvegarde au préalable et un retour arrière automatique en cas de problème.",
        "Dans le prochain épisode : sauvegardes et restauration.",
        "Forgia est open source et gratuit : le code est sur GitHub, et le guide est sur forgiash.com.",
    ],
    "es": [
        "En este episodio creamos nuestro primer proyecto en Forgia y lo desplegamos desde GitHub.",
        "Forgia es open source y gratuito: veamos cómo funcionan proyectos, ramas y builds.",
        "Esta es la consola, con un proyecto de demostración ya en la lista. Haz clic en Nuevo proyecto.",
        "Elige un nombre, por ejemplo acme-shop; la versión de Odoo — 18.0 aquí — y la edición: Community o Enterprise.",
        "Después, el repositorio de GitHub, con la forma propietario/nombre. Si el repositorio aún no existe, puedes marcar Crear el repositorio en GitHub: Forgia lo crea con un primer commit, la rama de producción y el webhook.",
        "Si el repositorio ya existe, pega un token de GitHub con acceso de lectura y escritura y pulsa Crear e iniciar.",
        "Forgia crea la rama de producción y lanza el primer build. La pestaña Build lista cada build con su commit, autor y resultado: el primero ya ha terminado con éxito.",
        "Cada rama tiene sus herramientas: registro del build, registro del servidor, consultas lentas, shell, monitorización y copia de seguridad. Abramos la pestaña Proyecto.",
        "Aquí encuentras el repositorio de GitHub y el webhook: URL de payload, secret, un botón para comprobarlo y Forgia puede incluso corregirlo por ti.",
        "Ahora una rama de desarrollo: abre Desarrollo en la barra lateral, pulsa + Branch, escribe el mismo nombre que tienes en GitHub — por ejemplo feature/margins — y pulsa Crear.",
        "La nueva rama tiene su base de datos, su propia dirección y su propio build. Ábrela para encontrar las mismas herramientas, más el editor, Reiniciar Odoo y Deploy to production.",
        "Cuando la rama está lista, Deploy to production la fusiona y reconstruye producción, con una copia de seguridad antes y retorno automático si algo falla.",
        "En el próximo episodio: copias de seguridad y restauración.",
        "Forgia es open source y gratuito: el código está en GitHub y la guía está en forgiash.com.",
    ],
}


def split_lines(text: str) -> str:
    """One sentence per line (keeps abbreviations intact)."""
    # protect things like "18.0" and "+ Branch"
    parts = re.split(r"(?<=[.!?])\s+(?=[A-ZÀ-Ý])", text)
    return "\n".join(p.strip() for p in parts if p.strip())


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
    src = EP / f"{BASE}.srt"
    cues = parse_srt(src)
    assert len(cues) == 14, len(cues)
    if SITE_VIDEO.exists():
        SITE_VIDEO.mkdir(parents=True, exist_ok=True)
    for lang, texts in T.items():
        assert len(texts) == 14, (lang, len(texts))
        srt_lines, vtt_lines = [], ["WEBVTT", ""]
        for (idx, t0, t1), txt in zip(cues, texts):
            body = split_lines(txt)
            srt_lines += [str(idx), f"{t0} --> {t1}", body, ""]
            vtt_lines += [f"{idx}", f"{t0.replace(',', '.')} --> {t1.replace(',', '.')}", body, ""]
        (EP / f"{BASE}.{lang}.srt").write_text("\n".join(srt_lines) + "\n", encoding="utf-8", newline="\n")
        (EP / f"{BASE}.{lang}.vtt").write_text("\n".join(vtt_lines) + "\n", encoding="utf-8", newline="\n")
        if lang == "en":
            (EP / f"{BASE}.srt").write_text("\n".join(srt_lines) + "\n", encoding="utf-8", newline="\n")
        if SITE_VIDEO.exists():
            (SITE_VIDEO / f"{BASE}.{lang}.vtt").write_text("\n".join(vtt_lines) + "\n", encoding="utf-8", newline="\n")
        print("written", lang, "srt" + (" + vtt" if SITE_VIDEO.exists() else ""))


if __name__ == "__main__":
    main()
