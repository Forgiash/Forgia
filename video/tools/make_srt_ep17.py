#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Multilingual subtitles for Episode 17 (IT / EN / FR / ES): SRT (YouTube) + VTT (website)."""
from __future__ import annotations

import re
from pathlib import Path

VIDEO_ROOT = Path(__file__).resolve().parent.parent
EP = VIDEO_ROOT / "ep17-odoosh-to-forgia"
SITE_VIDEO = Path(r"C:\Users\mauri\Documents\Progetto predefinito\forgia-site\assets\video")
BASE = "ep17-odoosh-to-forgia"

T = {
    "en": [
        "In this episode: moving an Odoo instance from Odoo.sh to Forgia: code, database and files, into a new project.",
        "We'll create the project from GitHub, import the Odoo.sh zip, and check the data in a staging branch.",
        "Your Odoo.sh instance already lives in a GitHub repository: in Forgia, press New project and connect that repository.",
        "Choose a name, the Odoo version, Community or Enterprise, and the production branch, usually main.",
        "A GitHub token is enough for private code: Forgia builds production from your repository, with staging, backups and domains.",
        "Before touching production, create a staging branch: it starts from a neutralized copy of the new production database.",
        "Then open System, and the Import from Odoo.sh tab.",
        "In Odoo.sh open Backups, pick a backup and press Download, choosing the testing option: you get a zip with the database and the attachments.",
        "Here press Upload a zip and import, select the file, and choose the target branch: staging, not production.",
        "Press Continue: the console sums up what will be replaced and asks for confirmation; the zip is deleted from the server after the import.",
        "The upload goes in 8 megabyte chunks, with a bar, speed and time left; if the connection drops, it resumes from where it got to.",
        "Then Forgia restores the dump, copies the attachments, neutralizes the database, updates the modules and starts the service; the log shows every step.",
        "When the build is green, open the branch: the database and files of your Odoo.sh instance are there, neutralized, so no email leaves.",
        "When the data is right, import the same zip into production and point your domain to Forgia: the move is done.",
        "Code, database and files: from Odoo.sh to Forgia, without starting over.",
        "Forgia is open source and free: the code is on GitHub at Forgiash/Forgia, and the guide is at forgiash.com.",
    ],
    "it": [
        "In questo episodio: come spostare un'istanza Odoo da Odoo.sh a Forgia: codice, database e file, in un progetto nuovo.",
        "Creiamo il progetto da GitHub, importiamo lo zip di Odoo.sh e controlliamo i dati in un branch di staging.",
        "La tua istanza Odoo.sh vive già in un repository GitHub: in Forgia premi Nuovo progetto e collega quel repository.",
        "Scegli un nome, la versione di Odoo, Community o Enterprise, e il branch di produzione, di solito main.",
        "Per il codice privato basta un token GitHub: Forgia costruisce la produzione dal tuo repository, con staging, backup e domini.",
        "Prima di toccare la produzione, crea un branch di staging: parte da una copia neutralizzata del nuovo database di produzione.",
        "Poi apri Sistema e la scheda Importa da Odoo.sh.",
        "In Odoo.sh apri Backups, scegli un backup e premi Download, scegliendo l'opzione per i test: ottieni uno zip con il database e gli allegati.",
        "Qui premi Carica uno zip e importa, seleziona il file e scegli il branch di destinazione: staging, non produzione.",
        "Premi Continua: la console riassume cosa verrà sostituito e chiede conferma; lo zip viene eliminato dal server dopo l'importazione.",
        "Il caricamento va a blocchi da 8 megabyte, con barra, velocità e tempo rimanente; se la connessione cade, riprende da dove era arrivato.",
        "Poi Forgia ripristina il dump, copia gli allegati, neutralizza il database, aggiorna i moduli e avvia il servizio; il log mostra ogni passo.",
        "Quando la build è verde, apri il branch: il database e i file della tua istanza Odoo.sh sono lì, neutralizzati, così nessuna email esce.",
        "Quando i dati sono giusti, importa lo stesso zip in produzione e punta il dominio a Forgia: il passaggio è fatto.",
        "Codice, database e file: da Odoo.sh a Forgia, senza ricominciare da zero.",
        "Forgia è open source e gratuito: il codice è su GitHub, su Forgiash/Forgia, e la guida è su forgiash.com.",
    ],
    "fr": [
        "Dans cet épisode : déplacer une instance Odoo d'Odoo.sh vers Forgia : code, base de données et fichiers, dans un nouveau projet.",
        "Nous créons le projet depuis GitHub, importons le zip d'Odoo.sh et vérifions les données dans une branche staging.",
        "Votre instance Odoo.sh vit déjà dans un dépôt GitHub : dans Forgia, cliquez sur Nouveau projet et connectez ce dépôt.",
        "Choisissez un nom, la version d'Odoo, Community ou Enterprise, et la branche de production, généralement main.",
        "Pour le code privé, un jeton GitHub suffit : Forgia construit la production depuis votre dépôt, avec staging, sauvegardes et domaines.",
        "Avant de toucher à la production, créez une branche staging : elle part d'une copie neutralisée de la nouvelle base de production.",
        "Puis ouvrez Système et l'onglet Importer depuis Odoo.sh.",
        "Dans Odoo.sh, ouvrez Backups, choisissez une sauvegarde et cliquez sur Download, en choisissant l'option pour les tests : vous obtenez un zip avec la base de données et les pièces jointes.",
        "Ici, cliquez sur Envoyer un zip et importer, sélectionnez le fichier et choisissez la branche cible : staging, pas production.",
        "Cliquez sur Continuer : la console résume ce qui sera remplacé et demande confirmation ; le zip est supprimé du serveur après l'import.",
        "L'envoi se fait par blocs de 8 mégaoctets, avec une barre, la vitesse et le temps restant ; si la connexion tombe, il reprend là où il en était.",
        "Puis Forgia restaure le dump, copie les pièces jointes, neutralise la base de données, met à jour les modules et démarre le service ; le journal montre chaque étape.",
        "Quand la build est verte, ouvrez la branche : la base de données et les fichiers de votre instance Odoo.sh sont là, neutralisés, pour qu'aucun e-mail ne parte.",
        "Quand les données sont bonnes, importez le même zip en production et pointez votre domaine vers Forgia : le transfert est fait.",
        "Code, base de données et fichiers : d'Odoo.sh à Forgia, sans repartir de zéro.",
        "Forgia est open source et gratuit : le code est sur GitHub, sur Forgiash/Forgia, et le guide est sur forgiash.com.",
    ],
    "es": [
        "En este episodio: mover una instancia de Odoo desde Odoo.sh a Forgia: código, base de datos y archivos, a un proyecto nuevo.",
        "Creamos el proyecto desde GitHub, importamos el zip de Odoo.sh y comprobamos los datos en una rama de staging.",
        "Tu instancia de Odoo.sh ya vive en un repositorio de GitHub: en Forgia pulsa Nuevo proyecto y conecta ese repositorio.",
        "Elige un nombre, la versión de Odoo, Community o Enterprise, y la rama de producción, normalmente main.",
        "Para el código privado basta un token de GitHub: Forgia construye la producción desde tu repositorio, con staging, copias de seguridad y dominios.",
        "Antes de tocar producción, crea una rama de staging: parte de una copia neutralizada de la nueva base de datos de producción.",
        "Luego abre Sistema y la pestaña Importar desde Odoo.sh.",
        "En Odoo.sh abre Backups, elige una copia y pulsa Download, eligiendo la opción para pruebas: obtienes un zip con la base de datos y los adjuntos.",
        "Aquí pulsa Subir un zip e importar, selecciona el archivo y elige la rama de destino: staging, no producción.",
        "Pulsa Continuar: la consola resume lo que se sustituirá y pide confirmación; el zip se borra del servidor después de la importación.",
        "La subida va en bloques de 8 megabytes, con barra, velocidad y tiempo restante; si la conexión se cae, se reanuda donde estaba.",
        "Después Forgia restaura el dump, copia los adjuntos, neutraliza la base de datos, actualiza los módulos e inicia el servicio; el log muestra cada paso.",
        "Cuando la build está en verde, abre la rama: la base de datos y los archivos de tu instancia de Odoo.sh están ahí, neutralizados, así que no sale ningún correo.",
        "Cuando los datos estén bien, importa el mismo zip en producción y apunta tu dominio a Forgia: el traslado está hecho.",
        "Código, base de datos y archivos: de Odoo.sh a Forgia, sin empezar de cero.",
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
    src = VIDEO_ROOT / "_work" / "ep17_base.srt"
    cues = parse_srt(src)
    assert len(cues) == 16, len(cues)
    SITE_VIDEO.mkdir(parents=True, exist_ok=True)
    for lang, texts in T.items():
        assert len(texts) == 16, (lang, len(texts))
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
