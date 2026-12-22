#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Multilingual subtitles for Episode 9 (IT / EN / FR / ES): SRT (YouTube) + VTT (website)."""
from __future__ import annotations

import re
from pathlib import Path

VIDEO_ROOT = Path(__file__).resolve().parent.parent
EP = VIDEO_ROOT / "ep09-jupyterlab-manual-assistant"
SITE_VIDEO = Path(r"C:\Users\mauri\Documents\Progetto predefinito\forgia-site\assets\video")
BASE = "ep09-jupyterlab-manual-assistant"

T = {
    "en": [
        "In this episode: the online editor, and the manual assistant, on Forgia.",
        "We'll open JupyterLab on a development branch, run a notebook on the Odoo shell, change the code, restart Odoo, and ask the assistant.",
        "This is a development branch: next to Open, Forgia adds Editor and Restart Odoo.",
        "Click Editor: the first time Forgia builds the editor image from the branch's own Odoo image, then JupyterLab opens in a new tab.",
        "Here is the branch's code, the checkout of the last build, with a terminal and notebooks connected to its database.",
        "The Odoo shell kernel gives each notebook a superuser environment on the branch database, exactly like odoo shell.",
        "We run a query on partners, and the result appears right below the cell: changes are kept only after env.cr.commit().",
        "In the terminal, odoo-update with a module name applies changed views and fields to the database.",
        "Back in the console, press Restart Odoo: Odoo reads the Python code again, as it is now.",
        "Remember that a Rebuild or a push puts back the repository's files, so commit and push your changes.",
        "Every user also has a manual assistant, next to the question mark: let's ask how to restart Odoo after editing the code.",
        "It answers only from the manual, in the console's language, and cites the sections: a click opens the PDF at the right page.",
        "Forgia Admins choose the provider, the key and the model in System, Assistant, and the model never sees projects, logs or databases.",
        "In the next episode: the standby server and how to promote it.",
        "Forgia is open source and free: the code is on GitHub at Forgiash/Forgia, and the guide is at forgiash.com.",
    ],
    "it": [
        "In questo episodio: l'editor online e l'assistente del manuale, su Forgia.",
        "Apriamo JupyterLab su un branch di sviluppo, eseguiamo un notebook sulla shell di Odoo, modifichiamo il codice, riavviamo Odoo e chiediamo all'assistente.",
        "Questo è un branch di sviluppo: accanto a Open, Forgia aggiunge Editor e Restart Odoo.",
        "Clicca Editor: la prima volta Forgia costruisce l'immagine dell'editor da quella Odoo del branch, poi JupyterLab si apre in una nuova scheda.",
        "Ecco il codice del branch, il checkout dell'ultima build, con un terminale e notebook collegati al suo database.",
        "Il kernel Odoo shell dà a ogni notebook un ambiente superuser sul database del branch, esattamente come odoo shell.",
        "Eseguiamo una query sui partner e il risultato compare sotto la cella: le modifiche restano solo dopo env.cr.commit().",
        "Nel terminale, odoo-update con il nome di un modulo applica al database viste e campi modificati.",
        "Tornati nella console, premi Restart Odoo: Odoo rilegge il codice Python, così com'è ora.",
        "Ricorda che Rebuild o un push rimettono i file del repository, quindi fai commit e push delle modifiche.",
        "Ogni utente ha anche un assistente del manuale, accanto al punto interrogativo: chiediamogli come riavviare Odoo dopo aver modificato il codice.",
        "Risponde solo usando il manuale, nella lingua della console, e cita le sezioni: un clic apre il PDF alla pagina giusta.",
        "Gli Admin di Forgia scelgono fornitore, chiave e modello in System, Assistant, e il modello non vede mai progetti, log o database.",
        "Nel prossimo episodio: il server di riserva e come promuoverlo.",
        "Forgia è open source e gratuito: il codice è su GitHub, su Forgiash/Forgia, e la guida è su forgiash.com.",
    ],
    "fr": [
        "Dans cet épisode : l'éditeur en ligne et l'assistant du manuel, sur Forgia.",
        "Nous ouvrons JupyterLab sur une branche de développement, exécutons un notebook sur le shell Odoo, modifions le code, redémarrons Odoo et interrogeons l'assistant.",
        "Ceci est une branche de développement : à côté de Open, Forgia ajoute Editor et Restart Odoo.",
        "Cliquez sur Editor : la première fois, Forgia construit l'image de l'éditeur à partir de celle d'Odoo de la branche, puis JupyterLab s'ouvre dans un nouvel onglet.",
        "Voici le code de la branche, le checkout de la dernière build, avec un terminal et des notebooks connectés à sa base de données.",
        "Le noyau Odoo shell donne à chaque notebook un environnement superuser sur la base de données de la branche, exactement comme odoo shell.",
        "Nous exécutons une requête sur les partenaires et le résultat apparaît sous la cellule : les modifications sont conservées seulement après env.cr.commit().",
        "Dans le terminal, odoo-update avec le nom d'un module applique à la base les vues et champs modifiés.",
        "De retour dans la console, cliquez sur Restart Odoo : Odoo relit le code Python, tel qu'il est maintenant.",
        "N'oubliez pas qu'un Rebuild ou un push remet les fichiers du dépôt : faites un commit et un push de vos modifications.",
        "Chaque utilisateur a aussi un assistant du manuel, à côté du point d'interrogation : demandons-lui comment redémarrer Odoo après avoir modifié le code.",
        "Il répond uniquement à partir du manuel, dans la langue de la console, et cite les sections : un clic ouvre le PDF à la bonne page.",
        "Les Admins Forgia choisissent le fournisseur, la clé et le modèle dans System, Assistant, et le modèle ne voit jamais projets, logs ou bases de données.",
        "Dans le prochain épisode : le serveur de secours et comment le promouvoir.",
        "Forgia est open source et gratuit : le code est sur GitHub, sur Forgiash/Forgia, et le guide est sur forgiash.com.",
    ],
    "es": [
        "En este episodio: el editor en línea y el asistente del manual, en Forgia.",
        "Abrimos JupyterLab en una rama de desarrollo, ejecutamos un notebook sobre la shell de Odoo, cambiamos el código, reiniciamos Odoo y preguntamos al asistente.",
        "Esta es una rama de desarrollo: junto a Open, Forgia añade Editor y Restart Odoo.",
        "Haz clic en Editor: la primera vez Forgia construye la imagen del editor a partir de la de Odoo de la rama; después JupyterLab se abre en una pestaña nueva.",
        "Aquí está el código de la rama, el checkout de la última build, con un terminal y notebooks conectados a su base de datos.",
        "El kernel Odoo shell da a cada notebook un entorno superuser sobre la base de datos de la rama, exactamente como odoo shell.",
        "Ejecutamos una consulta sobre los contactos y el resultado aparece bajo la celda: los cambios se guardan solo después de env.cr.commit().",
        "En el terminal, odoo-update con el nombre de un módulo aplica a la base las vistas y los campos modificados.",
        "De vuelta en la consola, pulsa Restart Odoo: Odoo vuelve a leer el código Python, tal como está ahora.",
        "Recuerda que Rebuild o un push devuelven los archivos del repositorio, así que haz commit y push de tus cambios.",
        "Todos los usuarios tienen también un asistente del manual, junto al signo de interrogación: preguntémosle cómo reiniciar Odoo tras editar el código.",
        "Responde solo con el manual, en el idioma de la consola, y cita las secciones: un clic abre el PDF en la página correcta.",
        "Los Admins de Forgia eligen proveedor, clave y modelo en System, Assistant, y el modelo nunca ve proyectos, logs ni bases de datos.",
        "En el próximo episodio: el servidor de reserva y cómo promoverlo.",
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
    src = VIDEO_ROOT / "_work" / "ep09_base.srt"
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
