#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Multilingual subtitles for Episode 16 (IT / EN / FR / ES): SRT (YouTube) + VTT (website)."""
from __future__ import annotations

import re
from pathlib import Path

VIDEO_ROOT = Path(__file__).resolve().parent.parent
EP = VIDEO_ROOT / "ep16-turn-on-the-ai-assistant"
SITE_VIDEO = Path(r"C:\Users\mauri\Documents\Progetto predefinito\forgia-site\assets\video")
BASE = "ep16-turn-on-the-ai-assistant"

T = {
    "en": [
        "In this episode: how to turn on the AI assistant in Forgia, with the provider and the key you choose.",
        "We'll create an API key, save it in System, Assistant, test it, ask a question from the console, and switch it off.",
        "The assistant is off until a Forgia Admin enables it: in the top bar open System, then choose the Assistant tab.",
        "Pick the provider: OpenRouter, with one key for hundreds of models, Anthropic, OpenAI, Google Gemini, DeepSeek, OpenCode, or any OpenAI-compatible service.",
        "Press Create the key to open the provider's website and create yours, then paste it into the Key field.",
        "Choose the model from the catalogue: type free to see the free ones, or keep the default, Claude Sonnet latest on OpenRouter.",
        "Press Save and test: Forgia sends a one-word request and tells you if the key, the address and the model work; the status turns On and the assistant button appears.",
        "Now the speech bubble next to the question mark is there for every user: click it and ask a question in plain language.",
        "The assistant searches the manual, sends the model only the closest sections, and answers in the console's language with a citation after each sentence.",
        "Click a citation to open the PDF at the right page: it answers only from the manual, and never sees projects, logs or databases.",
        "To switch it off, tick Remove this provider's saved key and save: the assistant turns off and the bubble disappears.",
        "Each provider keeps its own key and model, so you can try another one and come back without typing the key again.",
        "One key, the manual at hand, and answers you can check: that's the AI assistant in Forgia.",
        "Forgia is open source and free: the code is on GitHub at Forgiash/Forgia, and the guide is at forgiash.com.",
    ],
    "it": [
        "In questo episodio: come attivare l'assistente AI di Forgia, con il fornitore e la chiave che scegli.",
        "Creiamo una chiave API, la salviamo in Sistema → Assistente, la proviamo, facciamo una domanda dalla console e poi lo spegniamo.",
        "L'assistente resta spento finché un Admin di Forgia non lo attiva: nella barra in alto apri Sistema, poi scegli la scheda Assistente.",
        "Scegli il fornitore: OpenRouter, con una chiave per centinaia di modelli, Anthropic, OpenAI, Google Gemini, DeepSeek, OpenCode o qualsiasi servizio compatibile OpenAI.",
        "Premi Crea la chiave per aprire il sito del fornitore e creare la tua, poi incollala nel campo Chiave.",
        "Scegli il modello dal catalogo: scrivi free per vedere quelli gratuiti, oppure tieni il predefinito, Claude Sonnet latest su OpenRouter.",
        "Premi Salva e prova: Forgia invia una richiesta di una parola e ti dice se chiave, indirizzo e modello funzionano; lo stato diventa Attivo e compare il pulsante dell'assistente.",
        "Ora il fumetto accanto al punto di domanda c'è per tutti gli utenti: cliccalo e fai una domanda in linguaggio naturale.",
        "L'assistente cerca nel manuale, invia al modello solo le sezioni più vicine e risponde nella lingua della console con una citazione dopo ogni frase.",
        "Clicca una citazione per aprire il PDF alla pagina giusta: risponde solo dal manuale e non vede mai progetti, log o database.",
        "Per spegnerlo, spunta Rimuovi la chiave salvata di questo fornitore e salva: l'assistente si spegne e il fumetto scompare.",
        "Ogni fornitore tiene la sua chiave e il suo modello: puoi provarne un altro e tornare senza riscrivere la chiave.",
        "Una chiave, il manuale a portata di mano e risposte che puoi verificare: ecco l'assistente AI di Forgia.",
        "Forgia è open source e gratuito: il codice è su GitHub, su Forgiash/Forgia, e la guida è su forgiash.com.",
    ],
    "fr": [
        "Dans cet épisode : comment activer l'assistant IA de Forgia, avec le fournisseur et la clé que vous choisissez.",
        "Nous créons une clé API, l'enregistrons dans Système → Assistant, la testons, posons une question depuis la console, puis le désactivons.",
        "L'assistant reste désactivé tant qu'un Admin de Forgia ne l'active pas : dans la barre du haut, ouvrez Système, puis choisissez l'onglet Assistant.",
        "Choisissez le fournisseur : OpenRouter, avec une clé pour des centaines de modèles, Anthropic, OpenAI, Google Gemini, DeepSeek, OpenCode ou tout service compatible OpenAI.",
        "Cliquez sur Créer la clé pour ouvrir le site du fournisseur et créer la vôtre, puis collez-la dans le champ Clé.",
        "Choisissez le modèle dans le catalogue : tapez free pour voir les gratuits, ou gardez celui par défaut, Claude Sonnet latest sur OpenRouter.",
        "Appuyez sur Enregistrer et tester : Forgia envoie une requête d'un mot et vous dit si la clé, l'adresse et le modèle fonctionnent ; l'état passe à Activé et le bouton de l'assistant apparaît.",
        "Désormais la bulle à côté du point d'interrogation est là pour tous les utilisateurs : cliquez dessus et posez une question en langage naturel.",
        "L'assistant cherche dans le manuel, n'envoie au modèle que les sections les plus proches et répond dans la langue de la console avec une citation après chaque phrase.",
        "Cliquez sur une citation pour ouvrir le PDF à la bonne page : il répond uniquement à partir du manuel et ne voit jamais les projets, les journaux ni les bases de données.",
        "Pour l'éteindre, cochez Retirer la clé enregistrée de ce fournisseur et enregistrez : l'assistant s'éteint et la bulle disparaît.",
        "Chaque fournisseur garde sa propre clé et son modèle : vous pouvez en essayer un autre et revenir sans retaper la clé.",
        "Une clé, le manuel sous la main et des réponses que vous pouvez vérifier : voilà l'assistant IA de Forgia.",
        "Forgia est open source et gratuit : le code est sur GitHub, sur Forgiash/Forgia, et le guide est sur forgiash.com.",
    ],
    "es": [
        "En este episodio: cómo activar el asistente de IA de Forgia, con el proveedor y la clave que elijas.",
        "Creamos una clave API, la guardamos en Sistema → Asistente, la probamos, hacemos una pregunta desde la consola y lo apagamos.",
        "El asistente está apagado hasta que un Admin de Forgia lo activa: en la barra superior abre Sistema y elige la pestaña Asistente.",
        "Elige el proveedor: OpenRouter, con una clave para cientos de modelos, Anthropic, OpenAI, Google Gemini, DeepSeek, OpenCode o cualquier servicio compatible con OpenAI.",
        "Pulsa Crear la clave para abrir la web del proveedor y crear la tuya, y luego pégala en el campo Clave.",
        "Elige el modelo del catálogo: escribe free para ver los gratuitos, o deja el predeterminado, Claude Sonnet latest en OpenRouter.",
        "Pulsa Guardar y probar: Forgia envía una petición de una palabra y te dice si la clave, la dirección y el modelo funcionan; el estado pasa a Activo y aparece el botón del asistente.",
        "Ahora la burbuja junto al signo de interrogación está ahí para todos los usuarios: púlsala y haz una pregunta en lenguaje natural.",
        "El asistente busca en el manual, envía al modelo solo las secciones más cercanas y responde en el idioma de la consola con una cita después de cada frase.",
        "Pulsa una cita para abrir el PDF en la página correcta: responde solo desde el manual y nunca ve proyectos, logs ni bases de datos.",
        "Para apagarlo, marca Quitar la clave guardada de este proveedor y guarda: el asistente se apaga y la burbuja desaparece.",
        "Cada proveedor guarda su propia clave y su modelo: puedes probar otro y volver sin escribir la clave otra vez.",
        "Una clave, el manual a mano y respuestas que puedes comprobar: ese es el asistente de IA de Forgia.",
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
    src = VIDEO_ROOT / "_work" / "ep16_base.srt"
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
