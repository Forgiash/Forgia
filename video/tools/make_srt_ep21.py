#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Multilingual subtitles for Episode 21 (IT / EN / FR / ES): SRT (YouTube) + VTT (website)."""
from __future__ import annotations

import re
from pathlib import Path

VIDEO_ROOT = Path(__file__).resolve().parent.parent
EP = VIDEO_ROOT / "ep21-safe-update"
SITE_VIDEO = Path(r"C:\Users\mauri\Documents\Progetto predefinito\forgia-site\assets\video")
BASE = "ep21-safe-update"

T = {
    "en": [
        "In this episode: updating Forgia without risks: a backup first, then the update, then the checks to see that everything still works.",
        "Projects, data and the console database stay where they are: let's protect them with care.",
        "Before updating, take a backup: on production, open the Backup tab and press Back up production now.",
        "Forgia exports the database and the files of production while the instance keeps working, and the bar shows the phase, the data written and the elapsed time.",
        "When it finishes, the backup is in the list, complete, with date and size: the scheduled backups stay there, and Restore here brings production back if needed.",
        "Then read the release notes: click the version number next to the logo to open What's new in Forgia.",
        "Every version lists what changed, what is new and what to do before upgrading; the same notes are on GitHub, in the changelog and releases.",
        "The update itself is simple: first copy the console database, /srv/forgia/forgia.db, then unpack forgia.tar.gz and copy the new files over the old ones.",
        "In the Forgia folder run docker compose up -d --build; on Windows, installa-forgia.cmd does everything in one go.",
        "The platform database and the data folder stay where they are: only the code is replaced.",
        "After the update, sign in again and check: System, Status shows every container running, the free space and the version.",
        "Then open the project: production answers, the branches are green, the last build succeeded and the backup is in the list.",
        "If you want to go back, Restore here brings production back to how it was before.",
        "Backup, update, check: updating Forgia without risks.",
        "Forgia is open source and free: the code is on GitHub at Forgiash/Forgia, and the guide is at forgiash.com."
    ],
    "it": [
        "In questo episodio: aggiornare Forgia senza rischi: prima un backup, poi l'aggiornamento, poi i controlli per vedere che tutto funzioni ancora.",
        "Progetti, dati e database della console restano dove sono: proteggiamoli con cura.",
        "Prima di aggiornare, fai un backup: sulla produzione, apri la scheda Backup e premi Backup della produzione ora.",
        "Forgia esporta il database e i file della produzione mentre l'istanza continua a lavorare, e la barra mostra la fase, i dati scritti e il tempo trascorso.",
        "Quando finisce, il backup è nell'elenco, completo, con data e dimensione: i backup pianificati restano lì, e Ripristina qui riporta la produzione com'era se serve.",
        "Poi leggi le note di rilascio: clicca il numero di versione accanto al logo per aprire Novità di Forgia.",
        "Ogni versione elenca cosa è cambiato, cosa c'è di nuovo e cosa fare prima di aggiornare; le stesse note sono su GitHub, nel changelog e nelle release.",
        "L'aggiornamento in sé è semplice: prima copia il database della console, /srv/forgia/forgia.db, poi decomprimi forgia.tar.gz e copia i nuovi file sopra i vecchi.",
        "Nella cartella di Forgia esegui docker compose up -d --build; su Windows installa-forgia.cmd fa tutto in un colpo solo.",
        "Il database della piattaforma e la cartella dati restano dove sono: viene sostituito solo il codice.",
        "Dopo l'aggiornamento, entra di nuovo e controlla: in Sistema, Stato mostra tutti i container in esecuzione, lo spazio libero e la versione.",
        "Poi apri il progetto: la produzione risponde, i branch sono verdi, l'ultima build è riuscita e il backup è nell'elenco.",
        "Se vuoi tornare indietro, Ripristina qui riporta la produzione a com'era prima.",
        "Backup, aggiornamento, controlli: aggiornare Forgia senza rischi.",
        "Forgia è open source e gratuito: il codice è su GitHub, su Forgiash/Forgia, e la guida è su forgiash.com."
    ],
    "fr": [
        "Dans cet épisode : mettre à jour Forgia sans risques : d'abord une sauvegarde, puis la mise à jour, puis les contrôles pour voir que tout fonctionne encore.",
        "Projets, données et base de données de la console restent où ils sont : protégeons-les avec soin.",
        "Avant de mettre à jour, faites une sauvegarde : sur la production, ouvrez l'onglet Backup et cliquez sur Sauvegarder la production maintenant.",
        "Forgia exporte la base de données et les fichiers de la production pendant que l'instance continue de travailler, et la barre montre la phase, les données écrites et le temps écoulé.",
        "Quand c'est fini, la sauvegarde est dans la liste, complète, avec date et taille : les sauvegardes planifiées restent là, et Restaurer ici remet la production comme avant si besoin.",
        "Lisez ensuite les notes de version : cliquez sur le numéro de version à côté du logo pour ouvrir Nouveautés de Forgia.",
        "Chaque version indique ce qui a changé, ce qui est nouveau et ce qu'il faut faire avant de mettre à jour ; les mêmes notes sont sur GitHub, dans le changelog et les releases.",
        "La mise à jour elle-même est simple : copiez d'abord la base de la console, /srv/forgia/forgia.db, puis décompressez forgia.tar.gz et copiez les nouveaux fichiers sur les anciens.",
        "Dans le dossier Forgia, lancez docker compose up -d --build ; sous Windows, installa-forgia.cmd fait tout d'un seul coup.",
        "La base de la plateforme et le dossier des données restent où ils sont : seul le code est remplacé.",
        "Après la mise à jour, reconnectez-vous et vérifiez : dans Système, État montre tous les conteneurs en cours d'exécution, l'espace libre et la version.",
        "Ouvrez ensuite le projet : la production répond, les branches sont vertes, le dernier build a réussi et la sauvegarde est dans la liste.",
        "Pour revenir en arrière, Restaurer ici remet la production comme avant.",
        "Sauvegarde, mise à jour, contrôles : mettre à jour Forgia sans risques.",
        "Forgia est open source et gratuit : le code est sur GitHub, sur Forgiash/Forgia, et le guide est sur forgiash.com."
    ],
    "es": [
        "En este episodio: actualizar Forgia sin riesgos: primero una copia de seguridad, luego la actualización y después las comprobaciones para ver que todo sigue funcionando.",
        "Proyectos, datos y la base de datos de la consola se quedan donde están: protejámoslos con cuidado.",
        "Antes de actualizar, haz una copia: en producción, abre la pestaña Backup y pulsa Hacer copia de producción ahora.",
        "Forgia exporta la base de datos y los archivos de producción mientras la instancia sigue trabajando, y la barra muestra la fase, los datos escritos y el tiempo transcurrido.",
        "Cuando termina, la copia está en la lista, completa, con fecha y tamaño: las copias programadas siguen ahí, y Restaurar aquí devuelve producción a como estaba si hace falta.",
        "Luego lee las notas de la versión: pulsa el número de versión junto al logo para abrir Novedades de Forgia.",
        "Cada versión lista qué ha cambiado, qué hay nuevo y qué hacer antes de actualizar; las mismas notas están en GitHub, en el changelog y en las releases.",
        "La actualización en sí es sencilla: primero copia la base de datos de la consola, /srv/forgia/forgia.db, luego descomprime forgia.tar.gz y copia los archivos nuevos sobre los antiguos.",
        "En la carpeta de Forgia ejecuta docker compose up -d --build; en Windows, installa-forgia.cmd lo hace todo de una vez.",
        "La base de datos de la plataforma y la carpeta de datos se quedan donde están: solo se sustituye el código.",
        "Después de actualizar, vuelve a entrar y comprueba: en Sistema, Estado muestra todos los contenedores en ejecución, el espacio libre y la versión.",
        "Luego abre el proyecto: producción responde, las ramas están en verde, la última build se completó y la copia está en la lista.",
        "Si quieres volver atrás, Restaurar aquí devuelve producción a como estaba antes.",
        "Copia de seguridad, actualización, comprobaciones: actualizar Forgia sin riesgos.",
        "Forgia es open source y gratuito: el código está en GitHub, en Forgiash/Forgia, y la guía en forgiash.com."
    ]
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
    src = VIDEO_ROOT / "_work" / "ep21_base.srt"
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
