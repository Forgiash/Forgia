#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Multilingual subtitles for Episode 14 (IT / EN / FR / ES): SRT (YouTube) + VTT (website)."""
from __future__ import annotations

import re
from pathlib import Path

VIDEO_ROOT = Path(__file__).resolve().parent.parent
EP = VIDEO_ROOT / "ep14-nas-docker-compose"
SITE_VIDEO = Path(r"C:\Users\mauri\Documents\Progetto predefinito\forgia-site\assets\video")
BASE = "ep14-nas-docker-compose"

T = {
    "en": [
        "In this episode: Forgia on a NAS, or on a server with Docker.",
        "Requirements, ports, volumes and Docker Compose.",
        "Forgia needs x86_64 or 64-bit ARM, Docker with Compose, and 4 GB of RAM for a few instances.",
        "On a NAS, DSM keeps ports 80 and 443: Forgia uses 8000 for the console, 8080 for Odoo, 2222 for SSH.",
        "On Synology, install Container Manager, enable SSH, upload forgia.tar.gz, run install-nas.sh as root.",
        "The script checks the system, writes .env with random token and password, and starts docker-compose.nas.yml.",
        "It prints the console address and token; instances answer on the dashed NAS IP dot sslip.io, port 8080.",
        "In .env: dashed IP domain, no HTTPS, ports 8000 and 8080, data folder, SQLite, and no production workers.",
        "Postgres, Mailpit and instances keep data in Docker volumes; the data folder holds the platform database, backups and sources.",
        "On a server with Docker: wildcard DNS record, copy .env.example to .env, and set token, domain, passwords and ACME email.",
        "Run docker compose up for HTTPS on 80/443, or add docker-compose.local.yml: console on 8000, instances on project.forgia.localhost.",
        "In the console, System, Status shows Traefik, Postgres, the API, Mailpit and the instances.",
        "At home GitHub cannot reach the NAS: press Rebuild after a push; for sslip.io add a router DNS exception, and open ports 8000 and 8080.",
        "Next: advanced backups with S3 and SFTP, retention and a restore test.",
        "Forgia is open source and free: the code is on GitHub at Forgiash/Forgia, and the guide is at forgiash.com.",
    ],
    "it": [
        "In questo episodio: Forgia su un NAS o su un server con Docker.",
        "Requisiti, porte, volumi e Docker Compose.",
        "Forgia richiede x86_64 o ARM a 64 bit, Docker con Compose e 4 GB di RAM per qualche istanza.",
        "Su un NAS, DSM tiene le porte 80 e 443: Forgia usa la 8000 per la console, la 8080 per Odoo, la 2222 per SSH.",
        "Su Synology installa Container Manager, abilita SSH, carica forgia.tar.gz, esegui install-nas.sh come root.",
        "Lo script controlla il sistema, scrive .env con token e password casuali e avvia docker-compose.nas.yml.",
        "Stampa l'indirizzo della console e il token; le istanze rispondono sull'IP del NAS con i trattini, punto sslip.io, porta 8080.",
        "In .env: dominio con IP e trattini, niente HTTPS, porte 8000 e 8080, cartella dati, SQLite e nessun worker di produzione.",
        "Postgres, Mailpit e le istanze tengono i dati in volumi Docker; la cartella dati contiene il database della piattaforma, i backup e i sorgenti.",
        "Su un server con Docker: record DNS wildcard, copia .env.example in .env e imposta token, dominio, password ed email ACME.",
        "Avvia docker compose up per HTTPS sulle porte 80/443, oppure aggiungi docker-compose.local.yml: console sulla 8000, istanze su project.forgia.localhost.",
        "Nella console, System, Status mostra Traefik, Postgres, l'API, Mailpit e le istanze.",
        "Da casa GitHub non raggiunge il NAS: dopo un push premi Rebuild; per sslip.io aggiungi un'eccezione DNS nel router e apri le porte 8000 e 8080.",
        "Prossimo episodio: backup avanzati con S3 e SFTP, retention e prova di ripristino.",
        "Forgia è open source e gratuito: il codice è su GitHub, su Forgiash/Forgia, e la guida è su forgiash.com.",
    ],
    "fr": [
        "Dans cet épisode : Forgia sur un NAS, ou sur un serveur avec Docker.",
        "Prérequis, ports, volumes et Docker Compose.",
        "Forgia demande x86_64 ou ARM 64 bits, Docker avec Compose, et 4 Go de RAM pour quelques instances.",
        "Sur un NAS, DSM garde les ports 80 et 443 : Forgia utilise 8000 pour la console, 8080 pour Odoo, 2222 pour SSH.",
        "Sur Synology, installez Container Manager, activez SSH, déposez forgia.tar.gz, lancez install-nas.sh en root.",
        "Le script vérifie le système, écrit .env avec un jeton et un mot de passe aléatoires, et démarre docker-compose.nas.yml.",
        "Il affiche l'adresse de la console et le jeton ; les instances répondent sur l'IP du NAS avec des tirets, point sslip.io, port 8080.",
        "Dans .env : domaine avec l'IP à tirets, pas de HTTPS, ports 8000 et 8080, dossier de données, SQLite et aucun worker de production.",
        "Postgres, Mailpit et les instances gardent leurs données dans des volumes Docker ; le dossier de données contient la base de la plateforme, les sauvegardes et les sources.",
        "Sur un serveur avec Docker : enregistrement DNS générique, copiez .env.example en .env et définissez jeton, domaine, mots de passe et e-mail ACME.",
        "Lancez docker compose up pour HTTPS sur 80/443, ou ajoutez docker-compose.local.yml : console sur 8000, instances sur project.forgia.localhost.",
        "Dans la console, System, Status affiche Traefik, Postgres, l'API, Mailpit et les instances.",
        "Depuis chez vous, GitHub ne joint pas le NAS : après un push, cliquez sur Rebuild ; pour sslip.io ajoutez une exception DNS au routeur et ouvrez les ports 8000 et 8080.",
        "Ensuite : sauvegardes avancées avec S3 et SFTP, rétention et test de restauration.",
        "Forgia est open source et gratuit : le code est sur GitHub, sur Forgiash/Forgia, et le guide est sur forgiash.com.",
    ],
    "es": [
        "En este episodio: Forgia en un NAS o en un servidor con Docker.",
        "Requisitos, puertos, volúmenes y Docker Compose.",
        "Forgia necesita x86_64 o ARM de 64 bits, Docker con Compose y 4 GB de RAM para unas cuantas instancias.",
        "En un NAS, DSM conserva los puertos 80 y 443: Forgia usa 8000 para la consola, 8080 para Odoo y 2222 para SSH.",
        "En Synology instala Container Manager, activa SSH, sube forgia.tar.gz y ejecuta install-nas.sh como root.",
        "El script comprueba el sistema, escribe .env con token y contraseña aleatorios y arranca docker-compose.nas.yml.",
        "Muestra la dirección de la consola y el token; las instancias responden en la IP del NAS con guiones, punto sslip.io, puerto 8080.",
        "En .env: dominio con la IP y guiones, sin HTTPS, puertos 8000 y 8080, carpeta de datos, SQLite y ningún worker de producción.",
        "Postgres, Mailpit y las instancias guardan los datos en volúmenes Docker; la carpeta de datos contiene la base de la plataforma, las copias de seguridad y las fuentes.",
        "En un servidor con Docker: registro DNS comodín, copia .env.example a .env y define token, dominio, contraseñas y correo ACME.",
        "Ejecuta docker compose up para HTTPS en 80/443, o añade docker-compose.local.yml: consola en 8000, instancias en project.forgia.localhost.",
        "En la consola, System, Status muestra Traefik, Postgres, la API, Mailpit y las instancias.",
        "Desde casa GitHub no llega al NAS: tras un push pulsa Rebuild; para sslip.io añade una excepción DNS en el router y abre los puertos 8000 y 8080.",
        "Después: copias de seguridad avanzadas con S3 y SFTP, retención y una prueba de restauración.",
        "Forgia es open source y gratuito: el código está en GitHub, en Forgiash/Forgia, y la guía en forgiash.com.",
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
    src = VIDEO_ROOT / "_work" / "ep14_base.srt"
    cues = parse_srt(src)
    assert len(cues) == 15, len(cues)
    SITE_VIDEO.mkdir(parents=True, exist_ok=True)
    for lang, texts in T.items():
        assert len(texts) == 15, (lang, len(texts))
        srt_lines, vtt_lines = [], ["WEBVTT", ""]
        for (n, t0, t1), txt in zip(cues, texts):
            body = split_lines(txt)
            srt_lines += [str(n), f"{t0} --> {t1}", body, ""]
            vtt_lines += [f"{n}", f"{t0.replace(',', '.')} --> {t1.replace(',', '.')}", body, ""]
        (EP / f"{BASE}.{lang}.srt").write_text("\n".join(srt_lines) + "\n", encoding="utf-8", newline="\n")
        (EP / f"{BASE}.{lang}.vtt").write_text("\n".join(vtt_lines) + "\n", encoding="utf-8", newline="\n")
        if lang == "en":
            (EP / f"{BASE}.srt").write_text("\n".join(srt_lines) + "\n", encoding="utf-8", newline="\n")
        (SITE_VIDEO / f"{BASE}.{lang}.vtt").write_text("\n".join(vtt_lines) + "\n", encoding="utf-8", newline="\n")
        print("written", lang, "srt + vtt")


if __name__ == "__main__":
    main()
