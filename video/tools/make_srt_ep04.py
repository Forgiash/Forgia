#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Multilingual subtitles for Episode 4 (IT / EN / FR / ES): SRT (YouTube) + VTT (website)."""
from __future__ import annotations

import re
from pathlib import Path

VIDEO_ROOT = Path(__file__).resolve().parent.parent
EP = VIDEO_ROOT / "ep04-odoo-updates-migration"
SITE_VIDEO = Path(r"C:\Users\mauri\Documents\Progetto predefinito\forgia-site\assets\video")
BASE = "ep04-odoo-updates-migration"

T = {
    "en": [
        "In this episode: Odoo updates and version migration on Forgia.",
        "We'll see the update schedule and what changed, then test a major-version migration on a development branch before upgrading production.",
        "Forgia keeps Odoo up to date. Open System, Odoo updates: here is the schedule for Odoo 18.0 and the result of the last run.",
        "Click What changed to see the Odoo commits that arrived, grouped into security, bug fixes, improvements and other changes.",
        "You can change the schedule, choose which branches to rebuild, and save it. Production is never rebuilt automatically.",
        "Now the migration. Back to Projects, open acme-erp and its development branch feature report, still on Odoo 18.0 like production.",
        "In the Branch tab, change the Odoo version to 19.0 and press Save. The branch gets a fresh Odoo 19.0 database, while production stays on 18.0.",
        "Now the Database upgrade box sends a copy of the production database to Odoo's migration service and brings it back migrated to 19.0 on this branch.",
        "Enter the subscription code and press Test the upgrade, then confirm: the copy leaves the server for Odoo and comes back neutralized.",
        "The migration is a build like any other: follow it in the Build tab, and when it succeeds you can download the report.",
        "When the test has gone well, type the subscription code and the project name, then press Upgrade production to Odoo 19.0.",
        "Forgia takes a backup, stops production, migrates its database and starts it again on Odoo 19.0 with the code tested on the branch.",
        "In the next episode: public demo links for your customers.",
        "Forgia is open source and free: the code is on GitHub at Forgiash/Forgia, and the guide is at forgiash.com.",
    ],
    "it": [
        "In questo episodio: aggiornamenti Odoo e migrazione di versione su Forgia.",
        "Vediamo la pianificazione degli aggiornamenti e le novità, poi proviamo la migrazione a una nuova versione su un branch di sviluppo prima di aggiornare la produzione.",
        "Forgia tiene Odoo aggiornato. Apri Sistema, Aggiornamenti Odoo: ecco la pianificazione per Odoo 18.0 e il risultato dell'ultima esecuzione.",
        "Clicca Cosa è cambiato per vedere i commit Odoo arrivati, divisi tra sicurezza, correzioni di bug, migliorie e altre modifiche.",
        "Puoi cambiare la pianificazione, scegliere quali branch ricostruire e salvarla. La produzione non viene mai ricostruita automaticamente.",
        "Ora la migrazione. Torna a Progetti, apri acme-erp e il suo branch di sviluppo feature report, ancora su Odoo 18.0 come la produzione.",
        "Nella scheda Branch, cambia la versione di Odoo in 19.0 e premi Salva. Il branch riceve un nuovo database Odoo 19.0, mentre la produzione resta sulla 18.0.",
        "Ora il riquadro Migrazione del database invia una copia del database di produzione al servizio di migrazione di Odoo e la riporta migrata alla 19.0 su questo branch.",
        "Inserisci il codice di abbonamento e premi Prova la migrazione, poi conferma: la copia lascia il server per Odoo e torna neutralizzata.",
        "La migrazione è una build come le altre: la segui nella scheda Build e, quando riesce, puoi scaricare il rapporto.",
        "Quando la prova è andata bene, scrivi il codice di abbonamento e il nome del progetto, poi premi Migra la produzione a Odoo 19.0.",
        "Forgia fa un backup, ferma la produzione, migra il suo database e la riavvia su Odoo 19.0 con il codice provato sul branch.",
        "Nel prossimo episodio: link pubblici di prova per i clienti.",
        "Forgia è open source e gratuito: il codice è su GitHub, su Forgiash/Forgia, e la guida è su forgiash.com.",
    ],
    "fr": [
        "Dans cet épisode : mises à jour Odoo et migration de version sur Forgia.",
        "Nous voyons la planification des mises à jour et les nouveautés, puis nous testons la migration vers une nouvelle version sur une branche de développement avant de migrer la production.",
        "Forgia tient Odoo à jour. Ouvrez Système, Mises à jour Odoo : voici la planification pour Odoo 18.0 et le résultat de la dernière exécution.",
        "Cliquez sur Ce qui a changé pour voir les commits Odoo arrivés, classés en sécurité, corrections de bugs, améliorations et autres modifications.",
        "Vous pouvez modifier la planification, choisir les branches à reconstruire et l'enregistrer. La production n'est jamais reconstruite automatiquement.",
        "Maintenant la migration. Revenez à Projets, ouvrez acme-erp et sa branche de développement feature report, toujours sous Odoo 18.0 comme la production.",
        "Dans l'onglet Branche, passez la version d'Odoo à 19.0 et cliquez sur Enregistrer. La branche reçoit une nouvelle base de données Odoo 19.0, tandis que la production reste en 18.0.",
        "Maintenant, l'encadré Migration de la base de données envoie une copie de la base de données de production au service de migration d'Odoo et la renvoie migrée vers 19.0 sur cette branche.",
        "Saisissez le code d'abonnement et cliquez sur Tester la migration, puis confirmez : la copie quitte le serveur pour Odoo et revient neutralisée.",
        "La migration est un build comme les autres : suivez-le dans l'onglet Build et, lorsqu'il réussit, vous pouvez télécharger le rapport.",
        "Une fois le test réussi, saisissez le code d'abonnement et le nom du projet, puis cliquez sur Migrer la production vers Odoo 19.0.",
        "Forgia effectue une sauvegarde, arrête la production, migre sa base de données et la redémarre sous Odoo 19.0 avec le code testé sur la branche.",
        "Dans le prochain épisode : liens de démonstration publics pour vos clients.",
        "Forgia est open source et gratuit : le code est sur GitHub, sur Forgiash/Forgia, et le guide est sur forgiash.com.",
    ],
    "es": [
        "En este episodio: actualizaciones de Odoo y migración de versión en Forgia.",
        "Vemos la programación de las actualizaciones y las novedades, y luego probamos la migración a una nueva versión en una rama de desarrollo antes de migrar producción.",
        "Forgia mantiene Odoo actualizado. Abre Sistema, Actualizaciones de Odoo: aquí está la programación para Odoo 18.0 y el resultado de la última ejecución.",
        "Haz clic en Qué ha cambiado para ver los commits de Odoo que han llegado, agrupados en seguridad, correcciones de errores, mejoras y otros cambios.",
        "Puedes cambiar la programación, elegir qué ramas reconstruir y guardarla. Producción nunca se reconstruye automáticamente.",
        "Ahora la migración. Vuelve a Proyectos, abre acme-erp y su rama de desarrollo feature report, todavía en Odoo 18.0 como producción.",
        "En la pestaña Rama, cambia la versión de Odoo a 19.0 y pulsa Guardar. La rama recibe una base de datos nueva de Odoo 19.0, mientras producción sigue en la 18.0.",
        "Ahora el recuadro Migración de la base de datos envía una copia de la base de datos de producción al servicio de migración de Odoo y la devuelve migrada a la 19.0 en esta rama.",
        "Escribe el código de suscripción y pulsa Probar la migración, luego confirma: la copia sale del servidor hacia Odoo y vuelve neutralizada.",
        "La migración es un build como cualquier otro: lo sigues en la pestaña Build y, cuando termina bien, puedes descargar el informe.",
        "Cuando la prueba ha ido bien, escribe el código de suscripción y el nombre del proyecto, y pulsa Migrar la producción a Odoo 19.0.",
        "Forgia hace una copia de seguridad, detiene producción, migra su base de datos y la reinicia en Odoo 19.0 con el código probado en la rama.",
        "En el próximo episodio: enlaces públicos de demostración para tus clientes.",
        "Forgia es open source y gratuito: el código está en GitHub, en Forgiash/Forgia, y la guía está en forgiash.com.",
    ],
}


def _split_long(sentence: str, max_len: int = 110) -> list[str]:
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
    for m in re.finditer(r"\s+(and|or|but|while|with)\s+", sentence):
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
            lines.extend(_split_long(sent, 140))
    else:
        lines = _split_long(sentences[0] if sentences else text, 95)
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


def _secs(ts: str) -> float:
    h, m, rest = ts.split(":")
    s, ms = rest.split(",")
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000


def _ts(t: float) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def expand_cues(cues, texts):
    """14 spoken sentences -> 15 subtitle cues: cue 7 is split at its sentence boundary."""
    assert len(cues) == 14 and len(texts) == 14
    out = []
    for (idx, t0, t1), txt in zip(cues, texts):
        if idx == 7:
            a, b = [x.strip() for x in re.split(r"(?<=[.!?])\s+", txt, maxsplit=1)]
            dur = _secs(t1) - _secs(t0)
            cut = _secs(t0) + dur * (len(a) + 4) / (len(a) + len(b) + 8)
            out.append((_ts(_secs(t0)), _ts(cut), a))
            out.append((_ts(cut), t1, b))
        else:
            out.append((t0, t1, txt))
    return out


def main():
    src = VIDEO_ROOT / "_work" / "ep04_base.srt"
    cues = parse_srt(src)
    assert len(cues) == 14, len(cues)
    SITE_VIDEO.mkdir(parents=True, exist_ok=True)
    for lang, texts in T.items():
        assert len(texts) == 14, (lang, len(texts))
        srt_lines, vtt_lines = [], ["WEBVTT", ""]
        for n, (t0, t1, txt) in enumerate(expand_cues(cues, texts), 1):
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
