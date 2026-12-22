#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Multilingual subtitles for Episode 11 (IT / EN / FR / ES): SRT (YouTube) + VTT (website)."""
from __future__ import annotations

import re
from pathlib import Path

VIDEO_ROOT = Path(__file__).resolve().parent.parent
EP = VIDEO_ROOT / "ep11-api-automation"
SITE_VIDEO = Path(r"C:\Users\mauri\Documents\Progetto predefinito\forgia-site\assets\video")
BASE = "ep11-api-automation"

T = {
    "en": [
        "In this episode: the Forgia API, and how to automate it.",
        "We'll list projects, create a branch, start a build, follow its log over a WebSocket and run a command in the branch shell.",
        "Everything the console does goes through a REST API; each request carries an Authorization header with the emergency token, or with a session token from the login endpoint.",
        "Here we list the projects: one GET call returns acme-erp and its branches.",
        "Now we create a development branch with a POST request: Forgia queues its build and answers at once with the new branch.",
        "The same endpoints can rebuild a branch, take a backup, restore it or promote to production.",
        "And every endpoint is documented at docs of your installation, where you can try it out.",
        "To rebuild a branch, POST to its builds endpoint: the answer is a queued build, and the work goes on in the background.",
        "Opening the WebSocket of the build, with the token in the query string, sends the log produced so far, then every new line live, until the build ends.",
        "No polling needed: it is the same stream the console shows.",
        "The API also has a WebSocket for the branch shell: send one command per message and read the exit code and the output.",
        "Here the Odoo version and a psql query run inside the branch container.",
        "Back in the console, the new branch and its build are here, with the same log lines.",
        "The token's actions are in the activity log, like every other change.",
        "In the next episode: Forgia compared with Odoo.sh.",
        "Forgia is open source and free: the code is on GitHub at Forgiash/Forgia, and the guide is at forgiash.com.",
    ],
    "it": [
        "In questo episodio: l'API di Forgia e come automatizzarla.",
        "Elenchiamo i progetti, creiamo un branch, avviamo una build, ne seguiamo il log via WebSocket ed eseguiamo un comando nella shell del branch.",
        "Tutto quello che fa la console passa da un'API REST; ogni richiesta porta un header Authorization con il token di emergenza, oppure con un token di sessione dell'endpoint di login.",
        "Qui elenchiamo i progetti: una chiamata GET restituisce acme-erp e i suoi branch.",
        "Ora creiamo un branch di sviluppo con una richiesta POST: Forgia mette in coda la sua build e risponde subito con il nuovo branch.",
        "Gli stessi endpoint possono ricostruire un branch, fare un backup, ripristinarlo o promuovere in produzione.",
        "E ogni endpoint è documentato su docs della tua installazione, dove puoi provarlo.",
        "Per ricostruire un branch, fai una POST al suo endpoint builds: la risposta è una build in coda, e il lavoro prosegue in background.",
        "Aprire il WebSocket della build, con il token nella query string, invia il log prodotto finora e poi ogni nuova riga in diretta, fino alla fine della build.",
        "Nessun polling: è lo stesso flusso che mostra la console.",
        "L'API ha anche un WebSocket per la shell del branch: invia un comando per messaggio e leggi il codice di uscita e l'output.",
        "Qui girano nella shell del branch la versione di Odoo e una query psql.",
        "Tornati nella console, il nuovo branch e la sua build sono qui, con le stesse righe di log.",
        "Le azioni del token sono nel registro attività, come ogni altra modifica.",
        "Nel prossimo episodio: Forgia confrontata con Odoo.sh.",
        "Forgia è open source e gratuito: il codice è su GitHub, su Forgiash/Forgia, e la guida è su forgiash.com.",
    ],
    "fr": [
        "Dans cet épisode : l'API de Forgia et comment l'automatiser.",
        "Nous listons les projets, créons une branche, lançons une build, suivons son journal par WebSocket et exécutons une commande dans le shell de la branche.",
        "Tout ce que fait la console passe par une API REST ; chaque requête porte un en-tête Authorization avec le jeton d'urgence, ou avec un jeton de session de l'endpoint de connexion.",
        "Ici nous listons les projets : un appel GET renvoie acme-erp et ses branches.",
        "Maintenant nous créons une branche de développement avec une requête POST : Forgia met sa build en file et répond tout de suite avec la nouvelle branche.",
        "Les mêmes endpoints peuvent reconstruire une branche, faire une sauvegarde, la restaurer ou mettre en production.",
        "Et chaque endpoint est documenté sur docs de votre installation, où vous pouvez l'essayer.",
        "Pour reconstruire une branche, faites un POST sur son endpoint builds : la réponse est une build en file, et le travail continue en arrière-plan.",
        "Ouvrir le WebSocket de la build, avec le jeton dans la query string, envoie le journal produit jusqu'ici, puis chaque nouvelle ligne en direct, jusqu'à la fin de la build.",
        "Aucun polling : c'est le même flux que celui affiché par la console.",
        "L'API a aussi un WebSocket pour le shell de la branche : envoyez une commande par message et lisez le code de sortie et la sortie.",
        "Ici la version d'Odoo et une requête psql s'exécutent dans le conteneur de la branche.",
        "De retour dans la console, la nouvelle branche et sa build sont ici, avec les mêmes lignes de journal.",
        "Les actions du jeton sont dans le journal d'activité, comme tout autre changement.",
        "Dans le prochain épisode : Forgia comparée à Odoo.sh.",
        "Forgia est open source et gratuit : le code est sur GitHub, sur Forgiash/Forgia, et le guide est sur forgiash.com.",
    ],
    "es": [
        "En este episodio: la API de Forgia y cómo automatizarla.",
        "Listamos los proyectos, creamos una rama, lanzamos una build, seguimos su log por WebSocket y ejecutamos un comando en la shell de la rama.",
        "Todo lo que hace la consola pasa por una API REST; cada solicitud lleva una cabecera Authorization con el token de emergencia, o con un token de sesión del endpoint de inicio de sesión.",
        "Aquí listamos los proyectos: una llamada GET devuelve acme-erp y sus ramas.",
        "Ahora creamos una rama de desarrollo con una solicitud POST: Forgia pone su build en cola y responde enseguida con la nueva rama.",
        "Los mismos endpoints pueden reconstruir una rama, hacer una copia de seguridad, restaurarla o pasar a producción.",
        "Y cada endpoint está documentado en docs de tu instalación, donde puedes probarlo.",
        "Para reconstruir una rama, haz un POST a su endpoint builds: la respuesta es una build en cola, y el trabajo sigue en segundo plano.",
        "Abrir el WebSocket de la build, con el token en la query string, envía el log producido hasta ahora y después cada nueva línea en directo, hasta que termina la build.",
        "Sin polling: es el mismo flujo que muestra la consola.",
        "La API también tiene un WebSocket para la shell de la rama: envía un comando por mensaje y lee el código de salida y la salida.",
        "Aquí la versión de Odoo y una consulta psql se ejecutan dentro del contenedor de la rama.",
        "De vuelta en la consola, la nueva rama y su build están aquí, con las mismas líneas de log.",
        "Las acciones del token están en el registro de actividad, como cualquier otro cambio.",
        "En el próximo episodio: Forgia comparada con Odoo.sh.",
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
    src = VIDEO_ROOT / "_work" / "ep11_base.srt"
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
