#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Multilingual subtitles for Episode 1 (IT / EN / FR / ES).

Reads the cue times from ep01-installazione/ep01-install-forgia.srt (English),
translates the 17 cues and writes SRT (for YouTube) and WebVTT (for the website
<track> elements) in the four languages.

Usage: python tools/make_srt.py
"""
from __future__ import annotations

import re
from pathlib import Path

VIDEO_ROOT = Path(__file__).resolve().parent.parent
EP = VIDEO_ROOT / "ep01-installazione"
SITE_VIDEO = Path(r"C:\Users\mauri\Documents\Progetto predefinito\forgia-site\assets\video")
BASE = "ep01-install-forgia"

# Translations, index = cue number - 1. Sentences on separate lines for readability.
T = {
    "en": [
        "In this video we install Forgia on a Linux VPS in four commands.",
        "Forgia is open source and free: it gives you production, staging and development for Odoo, on your own server.",
        "You need a Linux server with Docker and at least four gigabytes of RAM, with ports 22, 80 and 443 open.",
        "A domain is optional: without one, the installer uses sslip.io and still gives you a valid HTTPS certificate.",
        "And you need the Forgia archive, from the GitHub repository.",
        "On the Installation page, copy the four commands.",
        "Copy the archive to the server with scp. Connect with ssh. Extract the archive and enter the backend folder.",
        "Then run install-vps.sh with your email address: Let's Encrypt uses it for the HTTPS certificate.",
        "If you have your own domain, first create a wildcard DNS record pointing to the server, and pass the domain as the second argument.",
        "Without a domain, Forgia answers on an sslip.io address, with a valid certificate.",
        "The installer does the rest: it installs Docker, starts the console, PostgreSQL and Traefik, and prints the console address and your admin token.",
        "Open the console, choose the emergency token, paste the token and sign in.",
        "This is your console: each project shows the production status, the Odoo version, the GitHub repository and its branches.",
        "Open the project to find production, staging and development on the left, and build, backup, monitoring and shell tools on the right.",
        "In the next video, we create a project and deploy it from GitHub.",
        "Forgia is open source and free. The code is on GitHub, and the full guide and manual are at forgiash.com.",
        "Subscribe, and see you in the next video.",
    ],
    "it": [
        "In questo video installiamo Forgia su una VPS Linux in quattro comandi.",
        "Forgia è open source e gratuito: ti dà produzione, staging e sviluppo per Odoo, sul tuo server.",
        "Ti serve un server Linux con Docker e almeno quattro gigabyte di RAM, con le porte 22, 80 e 443 aperte.",
        "Un dominio è facoltativo: senza dominio, l'installer usa sslip.io e ti dà comunque un certificato HTTPS valido.",
        "E ti serve l'archivio di Forgia, dal repository GitHub.",
        "Nella pagina Installazione, copia i quattro comandi.",
        "Copia l'archivio sul server con scp. Collega con ssh. Estrai l'archivio ed entra nella cartella backend.",
        "Poi esegui install-vps.sh con il tuo indirizzo email: Let's Encrypt lo usa per il certificato HTTPS.",
        "Se hai un dominio tuo, crea prima un record DNS jolly che punta al server e passa il dominio come secondo argomento.",
        "Senza dominio, Forgia risponde su un indirizzo sslip.io, con un certificato valido.",
        "L'installer fa il resto: installa Docker, avvia la console, PostgreSQL e Traefik, e stampa l'indirizzo della console e il tuo token amministratore.",
        "Apri la console, scegli il token di emergenza, incolla il token e accedi.",
        "Questa è la tua console: ogni progetto mostra lo stato della produzione, la versione di Odoo, il repository GitHub e i suoi branch.",
        "Apri il progetto: a sinistra trovi produzione, staging e sviluppo; a destra gli strumenti build, backup, monitoraggio e shell.",
        "Nel prossimo video creiamo un progetto e lo pubblichiamo da GitHub.",
        "Forgia è open source e gratuito. Il codice è su GitHub; la guida completa e il manuale sono su forgiash.com.",
        "Iscriviti e ci vediamo nel prossimo video.",
    ],
    "fr": [
        "Dans cette vidéo, nous installons Forgia sur un VPS Linux en quatre commandes.",
        "Forgia est open source et gratuit : il vous apporte production, staging et développement pour Odoo, sur votre propre serveur.",
        "Il vous faut un serveur Linux avec Docker et au moins quatre gigaoctets de RAM, avec les ports 22, 80 et 443 ouverts.",
        "Un domaine est facultatif : sans domaine, l'installateur utilise sslip.io et vous donne quand même un certificat HTTPS valide.",
        "Et il vous faut l'archive de Forgia, depuis le dépôt GitHub.",
        "Sur la page Installation, copiez les quatre commandes.",
        "Copiez l'archive sur le serveur avec scp. Connectez-vous avec ssh. Extrayez l'archive et entrez dans le dossier backend.",
        "Puis lancez install-vps.sh avec votre adresse e-mail : Let's Encrypt l'utilise pour le certificat HTTPS.",
        "Si vous avez votre propre domaine, créez d'abord un enregistrement DNS générique pointant vers le serveur, et passez le domaine comme deuxième argument.",
        "Sans domaine, Forgia répond sur une adresse sslip.io, avec un certificat valide.",
        "L'installateur fait le reste : il installe Docker, démarre la console, PostgreSQL et Traefik, et affiche l'adresse de la console et votre jeton admin.",
        "Ouvrez la console, choisissez le jeton d'urgence, collez le jeton et connectez-vous.",
        "Voici votre console : chaque projet affiche l'état de la production, la version d'Odoo, le dépôt GitHub et ses branches.",
        "Ouvrez le projet : à gauche la production, le staging et le développement ; à droite les outils build, sauvegarde, surveillance et shell.",
        "Dans la prochaine vidéo, nous créons un projet et le déployons depuis GitHub.",
        "Forgia est open source et gratuit. Le code est sur GitHub, et le guide complet et le manuel sont sur forgiash.com.",
        "Abonnez-vous et à bientôt dans la prochaine vidéo.",
    ],
    "es": [
        "En este vídeo instalamos Forgia en un VPS Linux en cuatro comandos.",
        "Forgia es open source y gratuito: te da producción, staging y desarrollo para Odoo, en tu propio servidor.",
        "Necesitas un servidor Linux con Docker y al menos cuatro gigas de RAM, con los puertos 22, 80 y 443 abiertos.",
        "Un dominio es opcional: sin dominio, el instalador usa sslip.io y te da igualmente un certificado HTTPS válido.",
        "Y necesitas el archivo de Forgia, del repositorio de GitHub.",
        "En la página Instalación, copia los cuatro comandos.",
        "Copia el archivo al servidor con scp. Conéctate con ssh. Extrae el archivo y entra en la carpeta backend.",
        "Después ejecuta install-vps.sh con tu dirección de correo: Let's Encrypt la usa para el certificado HTTPS.",
        "Si tienes tu propio dominio, crea primero un registro DNS comodín que apunte al servidor y pasa el dominio como segundo argumento.",
        "Sin dominio, Forgia responde en una dirección sslip.io, con un certificado válido.",
        "El instalador hace el resto: instala Docker, arranca la consola, PostgreSQL y Traefik, e imprime la dirección de la consola y tu token de administrador.",
        "Abre la consola, elige el token de emergencia, pega el token e inicia sesión.",
        "Esta es tu consola: cada proyecto muestra el estado de producción, la versión de Odoo, el repositorio de GitHub y sus ramas.",
        "Abre el proyecto: a la izquierda producción, staging y desarrollo; a la derecha las herramientas build, copia de seguridad, monitorización y shell.",
        "En el próximo vídeo creamos un proyecto y lo desplegamos desde GitHub.",
        "Forgia es open source y gratuito. El código está en GitHub, y la guía completa y el manual están en forgiash.com.",
        "Suscríbete y nos vemos en el próximo vídeo.",
    ],
}


def split_lines(text: str) -> str:
    """One sentence per line (keeps abbreviations/acronyms intact)."""
    parts = re.split(r"(?<=[.!?])\s+(?=[A-ZÀ-Ý])", text)
    parts = [p.strip() for p in parts if p.strip()]
    out: list[str] = []
    for p in parts:
        # if a part is still too long, split at sentence boundary inside it
        out.append(p)
    return "\n".join(out)


def parse_srt(path: Path):
    blocks = re.split(r"\r?\n\r?\n", path.read_text(encoding="utf-8").strip())
    cues = []
    for b in blocks:
        lines = b.splitlines()
        if len(lines) < 3:
            continue
        idx = int(lines[0])
        t0, t1 = [x.strip() for x in lines[2].split("-->")] if "-->" in lines[2] else [x.strip() for x in lines[1].split("-->")]
        cues.append((idx, t0, t1))
    return cues


def srt_ts_to_vtt(ts: str) -> str:
    return ts.replace(",", ".")


def main():
    src = EP / f"{BASE}.srt"
    cues = parse_srt(src)
    assert len(cues) == 17, len(cues)
    for i, (idx, _, _) in enumerate(cues):
        assert idx == i + 1
    EP.mkdir(parents=True, exist_ok=True)
    if SITE_VIDEO.exists():
        SITE_VIDEO.mkdir(parents=True, exist_ok=True)

    for lang, texts in T.items():
        assert len(texts) == 17, (lang, len(texts))
        srt_lines = []
        vtt_lines = ["WEBVTT", ""]
        for (idx, t0, t1), txt in zip(cues, texts):
            body = split_lines(txt)
            srt_lines += [str(idx), f"{t0} --> {t1}", body, ""]
            vtt_lines += [f"{idx}", f"{srt_ts_to_vtt(t0)} --> {srt_ts_to_vtt(t1)}", body, ""]
        (EP / f"{BASE}.{lang}.srt").write_text("\n".join(srt_lines) + "\n", encoding="utf-8", newline="\n")
        (EP / f"{BASE}.{lang}.vtt").write_text("\n".join(vtt_lines) + "\n", encoding="utf-8", newline="\n")
        # the plain name stays the English SRT (compatibility with earlier notes)
        if lang == "en":
            (EP / f"{BASE}.srt").write_text("\n".join(srt_lines) + "\n", encoding="utf-8", newline="\n")
        if SITE_VIDEO.exists():
            (SITE_VIDEO / f"{BASE}.{lang}.vtt").write_text("\n".join(vtt_lines) + "\n", encoding="utf-8", newline="\n")
        print("written", lang, "srt" + (" + vtt" if SITE_VIDEO.exists() else ""))


if __name__ == "__main__":
    main()
