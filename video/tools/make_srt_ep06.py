#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Multilingual subtitles for Episode 6 (IT / EN / FR / ES): SRT (YouTube) + VTT (website)."""
from __future__ import annotations

import re
from pathlib import Path

VIDEO_ROOT = Path(__file__).resolve().parent.parent
EP = VIDEO_ROOT / "ep06-monitoring-diagnostics"
SITE_VIDEO = Path(r"C:\Users\mauri\Documents\Progetto predefinito\forgia-site\assets\video")
BASE = "ep06-monitoring-diagnostics"

T = {
    "en": [
        "In this episode: monitoring and diagnostics on Forgia.",
        "CPU and memory, slow queries, live logs, a shell in the container and the caught emails: everything you need when something goes wrong.",
        "Open the Monitoring tab of the branch: CPU and memory update every three seconds, with the history of the last 24 hours and its peaks.",
        "In Slow queries, choose a threshold: PostgreSQL logs every statement slower than 500 milliseconds.",
        "The same query is grouped with count, total, average and maximum time, and the list below shows the newest first.",
        "The Build log shows what happens during a build, live: checkout, module installation, service start and every Odoo line.",
        "The Server log shows what the running Odoo writes right now: requests, scheduled actions and warnings.",
        "The Shell runs one command at a time inside the container, as the odoo user: check the version, or query the database with psql.",
        "Finally, the Email tab catches everything this branch's Odoo sends: in production emails go out for real; here they stay in the console, ready to inspect.",
        "In the next episode: themes, roles and the audit log.",
        "Forgia is open source and free: the code is on GitHub at Forgiash/Forgia, and the guide is at forgiash.com.",
    ],
    "it": [
        "In questo episodio: monitoraggio e diagnostica su Forgia.",
        "CPU e memoria, query lente, log in diretta, una shell nel container e le email catturate: tutto quello che serve quando qualcosa non va.",
        "Apri la scheda Monitoraggio del branch: CPU e memoria si aggiornano ogni tre secondi, con lo storico delle ultime 24 ore e i suoi picchi.",
        "In Query lente scegli una soglia: PostgreSQL registra ogni istruzione più lenta di 500 millisecondi.",
        "La stessa query viene raggruppata con conteggio, totale, media e tempo massimo, e l'elenco sotto mostra prima le più recenti.",
        "Il Log build mostra cosa succede durante una build, in diretta: checkout, installazione dei moduli, avvio del servizio e ogni riga di Odoo.",
        "Il Log server mostra cosa scrive Odoo in esecuzione proprio ora: richieste, azioni pianificate e avvisi.",
        "La Shell esegue un comando alla volta dentro il container, come utente odoo: controlla la versione o interroga il database con psql.",
        "Infine, la scheda Email cattura tutto ciò che l'Odoo di questo branch invia: in produzione le email partono davvero; qui restano nella console, pronte da esaminare.",
        "Nel prossimo episodio: temi, ruoli e registro delle attività.",
        "Forgia è open source e gratuito: il codice è su GitHub, su Forgiash/Forgia, e la guida è su forgiash.com.",
    ],
    "fr": [
        "Dans cet épisode : supervision et diagnostic sur Forgia.",
        "CPU et mémoire, requêtes lentes, journaux en direct, un shell dans le conteneur et les e-mails capturés : tout ce qu'il faut quand quelque chose ne va pas.",
        "Ouvrez l'onglet Supervision de la branche : le CPU et la mémoire se mettent à jour toutes les trois secondes, avec l'historique des dernières 24 heures et ses pics.",
        "Dans Requêtes lentes, choisissez un seuil : PostgreSQL enregistre chaque instruction plus lente que 500 millisecondes.",
        "La même requête est regroupée avec le nombre, le total, la moyenne et le temps maximum, et la liste ci-dessous affiche d'abord les plus récentes.",
        "Le Journal du build montre ce qui se passe pendant un build, en direct : checkout, installation des modules, démarrage du service et chaque ligne d'Odoo.",
        "Le Journal du serveur montre ce qu'écrit Odoo en cours d'exécution en ce moment : requêtes, actions planifiées et avertissements.",
        "Le Shell exécute une commande à la fois dans le conteneur, en tant qu'utilisateur odoo : vérifiez la version ou interrogez la base de données avec psql.",
        "Enfin, l'onglet E-mail capture tout ce que l'Odoo de cette branche envoie : en production les e-mails partent vraiment ; ici ils restent dans la console, prêts à être examinés.",
        "Dans le prochain épisode : thèmes, rôles et journal des activités.",
        "Forgia est open source et gratuit : le code est sur GitHub, sur Forgiash/Forgia, et le guide est sur forgiash.com.",
    ],
    "es": [
        "En este episodio: monitorización y diagnóstico en Forgia.",
        "CPU y memoria, consultas lentas, registros en directo, una shell dentro del contenedor y los correos capturados: todo lo que hace falta cuando algo va mal.",
        "Abre la pestaña Monitorización de la rama: la CPU y la memoria se actualizan cada tres segundos, con el historial de las últimas 24 horas y sus picos.",
        "En Consultas lentas elige un umbral: PostgreSQL registra cada instrucción más lenta que 500 milisegundos.",
        "La misma consulta se agrupa con número de veces, total, media y tiempo máximo, y la lista de abajo muestra primero las más recientes.",
        "El Registro de build muestra lo que ocurre durante un build, en directo: checkout, instalación de módulos, arranque del servicio y cada línea de Odoo.",
        "El Registro del servidor muestra lo que escribe Odoo en ejecución ahora mismo: peticiones, acciones programadas y avisos.",
        "La Shell ejecuta un comando cada vez dentro del contenedor, como usuario odoo: comprueba la versión o consulta la base de datos con psql.",
        "Por último, la pestaña Correo captura todo lo que envía el Odoo de esta rama: en producción los correos salen de verdad; aquí se quedan en la consola, listos para revisar.",
        "En el próximo episodio: temas, roles y registro de actividad.",
        "Forgia es open source y gratuito: el código está en GitHub, en Forgiash/Forgia, y la guía está en forgiash.com.",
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
    src = VIDEO_ROOT / "_work" / "ep06_base.srt"
    cues = parse_srt(src)
    assert len(cues) == 11, len(cues)
    SITE_VIDEO.mkdir(parents=True, exist_ok=True)
    for lang, texts in T.items():
        assert len(texts) == 11, (lang, len(texts))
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
