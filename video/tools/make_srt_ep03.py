#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Multilingual subtitles for Episode 3 (IT / EN / FR / ES): SRT (YouTube) + VTT (website)."""
from __future__ import annotations

import re
from pathlib import Path

VIDEO_ROOT = Path(__file__).resolve().parent.parent
EP = VIDEO_ROOT / "ep03-backups-restore"
SITE_VIDEO = Path(r"C:\Users\mauri\Documents\Progetto predefinito\forgia-site\assets\video")
BASE = "ep03-backups-restore"

T = {
    "en": [
        "In this episode: backups and restore on Forgia.",
        "Scheduled backups, off-site copies to your own storage, and a restore in a click.",
        "Every branch has its own backups. Open the Backup tab of the production branch: here are the backups already taken.",
        "Click Back up production now: Forgia takes a manual backup of the database and files and adds it to the list.",
        "Manual backups are never deleted automatically, and a pre-deploy backup is always taken before each production build. Automatic backups live in the Project tab: frequency, time and how many days to keep them.",
        "Here you can also add off-site copies: as many SFTP or S3 destinations as you like, even mixed.",
        "For an SFTP destination, enter a name, the address of your NAS or server, the user and the password: every backup is then copied there too.",
        "Press Save: from now on every backup is copied to all the active destinations; if one does not answer, the others still receive it.",
        "Now the restore. Go back to the Backup tab and press Restore here on a backup: Forgia replaces the database and files of the branch with those of the backup.",
        "Restores go to the branch you selected: outside production the database is neutralized. Press Confirm to start the restore.",
        "The restore is a build like any other: you can follow it in the Build tab and read the log, and the backup list is still there.",
        "Backups downloaded from Odoo.sh can be imported from System, Import from Odoo.sh, to bring your data here.",
        "In the next episode: Odoo updates and version migration.",
        "Forgia is open source and free: the code is on GitHub, and the guide is at forgiash.com.",
    ],
    "it": [
        "In questo episodio: backup e ripristino su Forgia.",
        "Backup pianificati, copie fuori sede sul tuo storage e un ripristino in un clic.",
        "Ogni branch ha i suoi backup. Apri la scheda Backup del branch di produzione: ecco i backup già eseguiti.",
        "Clicca Back up production now: Forgia esegue un backup manuale di database e file e lo aggiunge all'elenco.",
        "I backup manuali non vengono mai eliminati automaticamente e prima di ogni build di produzione parte sempre un backup pre-deploy. I backup automatici sono nella scheda Progetto: frequenza, orario e per quanti giorni conservarli.",
        "Qui puoi aggiungere anche le copie fuori sede: quante destinazioni SFTP o S3 vuoi, anche miste.",
        "Per una destinazione SFTP inserisci un nome, l'indirizzo del tuo NAS o server, l'utente e la password: ogni backup viene copiato anche lì.",
        "Premi Salva: da ora ogni backup viene copiato su tutte le destinazioni attive; se una non risponde, le altre lo ricevono comunque.",
        "Ora il ripristino. Torna alla scheda Backup e premi Restore here su un backup: Forgia sostituisce database e file del branch con quelli del backup.",
        "Il ripristino va sul branch selezionato: fuori dalla produzione il database viene neutralizzato. Premi Conferma per avviare il ripristino.",
        "Il ripristino è una build come le altre: la segui nella scheda Build e leggi il log, e l'elenco dei backup è ancora lì.",
        "I backup scaricati da Odoo.sh si possono importare da Sistema, Importa da Odoo.sh, per portare qui i tuoi dati.",
        "Nel prossimo episodio: aggiornamenti Odoo e migrazione di versione.",
        "Forgia è open source e gratuito: il codice è su GitHub e la guida è su forgiash.com.",
    ],
    "fr": [
        "Dans cet épisode : sauvegardes et restauration sur Forgia.",
        "Sauvegardes planifiées, copies hors site sur votre propre stockage et une restauration en un clic.",
        "Chaque branche a ses propres sauvegardes. Ouvrez l'onglet Backup de la branche de production : voici les sauvegardes déjà effectuées.",
        "Cliquez sur Back up production now : Forgia effectue une sauvegarde manuelle de la base de données et des fichiers, et l'ajoute à la liste.",
        "Les sauvegardes manuelles ne sont jamais supprimées automatiquement, et une sauvegarde pré-déploiement est toujours effectuée avant chaque build de production. Les sauvegardes automatiques se trouvent dans l'onglet Projet : fréquence, heure et durée de conservation.",
        "Ici, vous pouvez aussi ajouter des copies hors site : autant de destinations SFTP ou S3 que vous voulez, même mixtes.",
        "Pour une destination SFTP, saisissez un nom, l'adresse de votre NAS ou serveur, l'utilisateur et le mot de passe : chaque sauvegarde y est alors copiée aussi.",
        "Cliquez sur Enregistrer : désormais chaque sauvegarde est copiée vers toutes les destinations actives ; si l'une ne répond pas, les autres la reçoivent quand même.",
        "Maintenant la restauration. Revenez à l'onglet Backup et cliquez sur Restore here sur une sauvegarde : Forgia remplace la base de données et les fichiers de la branche par ceux de la sauvegarde.",
        "La restauration s'effectue sur la branche sélectionnée : hors production, la base de données est neutralisée. Cliquez sur Confirmer pour lancer la restauration.",
        "La restauration est un build comme les autres : suivez-le dans l'onglet Build et lisez le journal, et la liste des sauvegardes est toujours là.",
        "Les sauvegardes téléchargées depuis Odoo.sh peuvent être importées depuis Système, Importer depuis Odoo.sh, pour apporter vos données ici.",
        "Dans le prochain épisode : mises à jour Odoo et migration de version.",
        "Forgia est open source et gratuit : le code est sur GitHub, et le guide est sur forgiash.com.",
    ],
    "es": [
        "En este episodio: copias de seguridad y restauración en Forgia.",
        "Copias programadas, copias fuera del sitio en tu propio almacenamiento y una restauración en un clic.",
        "Cada rama tiene sus propias copias de seguridad. Abre la pestaña Backup de la rama de producción: aquí están las copias ya realizadas.",
        "Haz clic en Back up production now: Forgia hace una copia manual de la base de datos y los archivos y la añade a la lista.",
        "Las copias manuales nunca se borran automáticamente y antes de cada build de producción se hace siempre una copia previa al despliegue. Las copias automáticas están en la pestaña Proyecto: frecuencia, hora y cuántos días conservarlas.",
        "Aquí también puedes añadir copias fuera del sitio: tantos destinos SFTP o S3 como quieras, incluso mezclados.",
        "Para un destino SFTP escribe un nombre, la dirección de tu NAS o servidor, el usuario y la contraseña: cada copia se copia también allí.",
        "Pulsa Guardar: a partir de ahora cada copia se copia a todos los destinos activos; si uno no responde, los demás la reciben igualmente.",
        "Ahora la restauración. Vuelve a la pestaña Backup y pulsa Restore here en una copia: Forgia sustituye la base de datos y los archivos de la rama por los de la copia.",
        "La restauración va a la rama seleccionada: fuera de producción la base de datos se neutraliza. Pulsa Confirmar para iniciar la restauración.",
        "La restauración es un build como cualquier otro: lo sigues en la pestaña Build y lees el registro, y la lista de copias sigue ahí.",
        "Las copias descargadas de Odoo.sh se pueden importar desde Sistema, Importar desde Odoo.sh, para traer aquí tus datos.",
        "En el próximo episodio: actualizaciones de Odoo y migración de versión.",
        "Forgia es open source y gratuito: el código está en GitHub y la guía está en forgiash.com.",
    ],
}


def split_lines(text: str) -> str:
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
    """Expand the 14 spoken sentences into 15 subtitle cues: cue 5 is split at its
    sentence boundary, using character count to estimate the split time."""
    assert len(cues) == 14 and len(texts) == 14
    out = []
    for (idx, t0, t1), txt in zip(cues, texts):
        if idx == 5:
            a, b = [x.strip() for x in re.split(r"(?<=[.!?])\s+", txt, maxsplit=1)]
            dur = _secs(t1) - _secs(t0)
            cut = _secs(t0) + dur * (len(a) + 4) / (len(a) + len(b) + 8)
            out.append((_ts(_secs(t0)), _ts(cut), a))
            out.append((_ts(cut), t1, b))
        else:
            out.append((t0, t1, txt))
    return out


def main():
    src = EP / f"{BASE}.srt"
    cues = parse_srt(src)
    assert len(cues) == 14, len(cues)
    if SITE_VIDEO.exists():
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
        if SITE_VIDEO.exists():
            (SITE_VIDEO / f"{BASE}.{lang}.vtt").write_text("\n".join(vtt_lines) + "\n", encoding="utf-8", newline="\n")
        print("written", lang, "srt" + (" + vtt" if SITE_VIDEO.exists() else ""))


if __name__ == "__main__":
    main()
