#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Multilingual subtitles for Episode 10 (IT / EN / FR / ES): SRT (YouTube) + VTT (website)."""
from __future__ import annotations

import re
from pathlib import Path

VIDEO_ROOT = Path(__file__).resolve().parent.parent
EP = VIDEO_ROOT / "ep10-standby-server-promote"
SITE_VIDEO = Path(r"C:\Users\mauri\Documents\Progetto predefinito\forgia-site\assets\video")
BASE = "ep10-standby-server-promote"

T = {
    "en": [
        "In this episode: the standby server, and how to promote it, on Forgia.",
        "We'll install a standby on a second VPS, watch it replicate the database and copy the files, then promote it when the primary is down.",
        "In System, Standby server, Forgia explains it: a second VPS, ideally in another datacenter, keeps a streaming replica of the database and a copy of the files.",
        "Enter the new VPS's IP and its root password: Forgia logs in once with the password, adds its own SSH key, installs itself as a standby, copies the files and the database and starts the replication.",
        "The steps and the log scroll in the tab; when it is done, the standby shows replication streaming and a successful file copy.",
        "Back in the Standby server tab you choose how often the files are copied, update the standby after a Forgia update, or disconnect it.",
        "If this server stops, open the standby's console, press Promote, then move the DNS record to its IP.",
        "This is the standby's console: until it is promoted it starts no instance; it shows the replication, the last file copy and the domain.",
        "To confirm, type PROMOTE and press Promote.",
        "The standby stops the automatic copy, isolates the old primary if it still answers, promotes Postgres and starts the full Forgia.",
        "Every instance restarts with the replicated data, production first, as a failover build.",
        "It takes a few minutes: at most you lose a few seconds of database data and the attachments added after the last file copy, then users are back when the DNS points to the new IP.",
        "In the next episode: the API and automation.",
        "Forgia is open source and free: the code is on GitHub at Forgiash/Forgia, and the guide is at forgiash.com.",
    ],
    "it": [
        "In questo episodio: il server di riserva e come promuoverlo, su Forgia.",
        "Installiamo una riserva su una seconda VPS, la vediamo replicare il database e copiare i file, poi la promuoviamo quando il principale è fermo.",
        "In System, Standby server, Forgia lo spiega: una seconda VPS, meglio in un altro datacenter, tiene una replica in streaming del database e una copia dei file.",
        "Scrivi l'IP della nuova VPS e la sua password di root: Forgia entra una volta con la password, aggiunge la propria chiave SSH, si installa come riserva, copia file e database e avvia la replica.",
        "I passi e il log scorrono nella scheda; a fine installazione la riserva mostra la replica in streaming e la copia dei file riuscita.",
        "Tornati nella scheda Standby server scegli ogni quanto copiare i file, aggiorni la riserva dopo un aggiornamento di Forgia, oppure la scolleghi.",
        "Se questo server si ferma, apri la console della riserva, premi Promote e poi sposta il record DNS sul suo IP.",
        "Questa è la console della riserva: finché non viene promossa non avvia nessuna istanza; mostra la replica, l'ultima copia dei file e il dominio.",
        "Per confermare scrivi PROMOTE e premi Promote.",
        "La riserva ferma la copia automatica, isola il vecchio principale se risponde ancora, promuove Postgres e avvia Forgia completa.",
        "Ogni istanza riparte con i dati replicati, prima la produzione, come build failover.",
        "Ci vogliono pochi minuti: perdi al massimo pochi secondi di dati del database e gli allegati arrivati dopo l'ultima copia dei file; gli utenti tornano quando il DNS punta al nuovo IP.",
        "Nel prossimo episodio: l'API e l'automazione.",
        "Forgia è open source e gratuito: il codice è su GitHub, su Forgiash/Forgia, e la guida è su forgiash.com.",
    ],
    "fr": [
        "Dans cet épisode : le serveur de secours et comment le promouvoir, sur Forgia.",
        "Nous installons un serveur de secours sur un second VPS, le regardons répliquer la base de données et copier les fichiers, puis le promouvons quand le principal est arrêté.",
        "Dans System, Standby server, Forgia l'explique : un second VPS, idéalement dans un autre datacenter, garde une réplique en streaming de la base de données et une copie des fichiers.",
        "Saisissez l'IP du nouveau VPS et son mot de passe root : Forgia se connecte une fois avec le mot de passe, ajoute sa propre clé SSH, s'installe comme serveur de secours, copie les fichiers et la base de données et démarre la réplication.",
        "Les étapes et le journal défilent dans l'onglet ; une fois terminé, le secours affiche la réplication en streaming et la copie des fichiers réussie.",
        "De retour dans l'onglet Standby server, vous choisissez la fréquence de copie des fichiers, mettez le secours à jour après une mise à jour de Forgia, ou le déconnectez.",
        "Si ce serveur s'arrête, ouvrez la console du secours, cliquez sur Promote, puis déplacez l'enregistrement DNS vers son IP.",
        "Ceci est la console du serveur de secours : jusqu'à sa promotion, il ne démarre aucune instance ; il affiche la réplication, la dernière copie des fichiers et le domaine.",
        "Pour confirmer, tapez PROMOTE et cliquez sur Promote.",
        "Le secours arrête la copie automatique, isole l'ancien principal s'il répond encore, promeut Postgres et démarre Forgia complète.",
        "Chaque instance redémarre avec les données répliquées, la production d'abord, sous forme de build failover.",
        "Cela prend quelques minutes : vous perdez au plus quelques secondes de données de la base et les pièces jointes arrivées après la dernière copie, puis les utilisateurs reviennent quand le DNS pointe vers la nouvelle IP.",
        "Dans le prochain épisode : l'API et l'automatisation.",
        "Forgia est open source et gratuit : le code est sur GitHub, sur Forgiash/Forgia, et le guide est sur forgiash.com.",
    ],
    "es": [
        "En este episodio: el servidor de reserva y cómo promoverlo, en Forgia.",
        "Instalamos una reserva en una segunda VPS, la vemos replicar la base de datos y copiar los archivos, y después la promovemos cuando el principal está parado.",
        "En System, Standby server, Forgia lo explica: una segunda VPS, mejor en otro centro de datos, mantiene una réplica en streaming de la base de datos y una copia de los archivos.",
        "Escribe la IP de la nueva VPS y su contraseña de root: Forgia entra una vez con la contraseña, añade su propia clave SSH, se instala como reserva, copia archivos y base de datos y arranca la réplica.",
        "Los pasos y el log se desplazan en la pestaña; al terminar, la reserva muestra la réplica en streaming y la copia de los archivos correcta.",
        "De vuelta en la pestaña Standby server eliges cada cuánto se copian los archivos, actualizas la reserva tras una actualización de Forgia o la desconectas.",
        "Si este servidor se para, abre la consola de la reserva, pulsa Promote y después mueve el registro DNS a su IP.",
        "Esta es la consola de la reserva: hasta que se promueve no arranca ninguna instancia; muestra la réplica, la última copia de archivos y el dominio.",
        "Para confirmar escribe PROMOTE y pulsa Promote.",
        "La reserva detiene la copia automática, aísla al antiguo principal si aún responde, promueve Postgres y arranca Forgia completa.",
        "Cada instancia se reinicia con los datos replicados, primero producción, como build failover.",
        "Tarda unos minutos: como mucho pierdes unos segundos de datos de la base de datos y los adjuntos llegados tras la última copia; los usuarios vuelven cuando el DNS apunta a la nueva IP.",
        "En el próximo episodio: la API y la automatización.",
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
    src = VIDEO_ROOT / "_work" / "ep10_base.srt"
    cues = parse_srt(src)
    assert len(cues) == 14, len(cues)
    SITE_VIDEO.mkdir(parents=True, exist_ok=True)
    for lang, texts in T.items():
        assert len(texts) == 14, (lang, len(texts))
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
