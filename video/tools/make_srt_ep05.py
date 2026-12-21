#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Multilingual subtitles for Episode 5 (IT / EN / FR / ES): SRT (YouTube) + VTT (website)."""
from __future__ import annotations

import re
from pathlib import Path

VIDEO_ROOT = Path(__file__).resolve().parent.parent
EP = VIDEO_ROOT / "ep05-public-demo-link"
SITE_VIDEO = Path(r"C:\Users\mauri\Documents\Progetto predefinito\forgia-site\assets\video")
BASE = "ep05-public-demo-link"

T = {
    "en": [
        "In this episode: public demo links for your customers, on Forgia.",
        "We'll turn on a link to a development branch, choose the Odoo user and the expiry, generate a new link, and check the activity log.",
        "Open the development branch feature report, go to the Branch tab, and scroll down to Public link for clients.",
        "Turn on Public link. It works on staging and development branches, never on production.",
        "Type the Odoo user the visitor becomes: marc.demo has few permissions. Choose an expiry, thirty days here, and press Save.",
        "Forgia creates the link and shows it with a Copy button: send this address to your client. Every opening enters Odoo as marc.demo, without a Forgia account.",
        "If the link leaks or the demo is over, press New link: the old address stops working immediately, and a new one is generated.",
        "Finally, open System and the Activity tab: every public link created and every visitor opening is recorded in the audit log, with the user and the time.",
        "In the next episode: monitoring and diagnostics.",
        "Forgia is open source and free: the code is on GitHub at Forgiash/Forgia, and the guide is at forgiash.com.",
    ],
    "it": [
        "In questo episodio: link pubblici di prova per i tuoi clienti, su Forgia.",
        "Attiviamo un link verso un branch di sviluppo, scegliamo l'utente Odoo e la scadenza, generiamo un nuovo link e controlliamo il registro delle attività.",
        "Apri il branch di sviluppo feature report, vai nella scheda Branch e scorri fino a Link pubblico per i clienti.",
        "Attiva Link pubblico. Funziona sui branch di staging e di sviluppo, mai sulla produzione.",
        "Scrivi l'utente Odoo in cui entra il visitatore: marc.demo ha pochi permessi. Scegli una scadenza, trenta giorni qui, e premi Salva.",
        "Forgia crea il link e lo mostra con un pulsante Copia: manda questo indirizzo al tuo cliente. Ogni apertura entra in Odoo come marc.demo, senza un account Forgia.",
        "Se il link sfugge o la prova è finita, premi Nuovo link: il vecchio indirizzo smette subito di funzionare e ne viene generato uno nuovo.",
        "Infine, apri Sistema e la scheda Attività: ogni link pubblico creato e ogni apertura di un visitatore finiscono nel registro delle attività, con l'utente e l'ora.",
        "Nel prossimo episodio: monitoraggio e diagnostica.",
        "Forgia è open source e gratuito: il codice è su GitHub, su Forgiash/Forgia, e la guida è su forgiash.com.",
    ],
    "fr": [
        "Dans cet épisode : liens de démonstration publics pour vos clients, sur Forgia.",
        "Nous activons un lien vers une branche de développement, choisissons l'utilisateur Odoo et l'expiration, générons un nouveau lien et consultons le journal des activités.",
        "Ouvrez la branche de développement feature report, allez dans l'onglet Branche et descendez jusqu'à Lien public pour les clients.",
        "Activez Lien public. Il fonctionne sur les branches de staging et de développement, jamais en production.",
        "Saisissez l'utilisateur Odoo dans lequel entre le visiteur : marc.demo a peu de permissions. Choisissez une expiration, trente jours ici, et cliquez sur Enregistrer.",
        "Forgia crée le lien et l'affiche avec un bouton Copier : envoyez cette adresse à votre client. Chaque ouverture entre dans Odoo en tant que marc.demo, sans compte Forgia.",
        "Si le lien fuite ou si la démo est terminée, cliquez sur Nouveau lien : l'ancienne adresse cesse immédiatement de fonctionner et une nouvelle est générée.",
        "Enfin, ouvrez Système et l'onglet Activité : chaque lien public créé et chaque ouverture par un visiteur sont enregistrés dans le journal des activités, avec l'utilisateur et l'heure.",
        "Dans le prochain épisode : supervision et diagnostic.",
        "Forgia est open source et gratuit : le code est sur GitHub, sur Forgiash/Forgia, et le guide est sur forgiash.com.",
    ],
    "es": [
        "En este episodio: enlaces públicos de demostración para tus clientes, en Forgia.",
        "Activamos un enlace a una rama de desarrollo, elegimos el usuario de Odoo y la caducidad, generamos un enlace nuevo y consultamos el registro de actividad.",
        "Abre la rama de desarrollo feature report, ve a la pestaña Rama y baja hasta Enlace público para los clientes.",
        "Activa Enlace público. Funciona en ramas de staging y de desarrollo, nunca en producción.",
        "Escribe el usuario de Odoo en el que entra el visitante: marc.demo tiene pocos permisos. Elige una caducidad, treinta días aquí, y pulsa Guardar.",
        "Forgia crea el enlace y lo muestra con un botón Copiar: envía esta dirección a tu cliente. Cada apertura entra en Odoo como marc.demo, sin una cuenta de Forgia.",
        "Si el enlace se filtra o la demo ha terminado, pulsa Nuevo enlace: la dirección antigua deja de funcionar de inmediato y se genera una nueva.",
        "Por último, abre Sistema y la pestaña Actividad: cada enlace público creado y cada apertura de un visitante quedan en el registro de actividad, con el usuario y la hora.",
        "En el próximo episodio: monitorización y diagnóstico.",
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
    src = VIDEO_ROOT / "_work" / "ep05_base.srt"
    cues = parse_srt(src)
    assert len(cues) == 10, len(cues)
    SITE_VIDEO.mkdir(parents=True, exist_ok=True)
    for lang, texts in T.items():
        assert len(texts) == 10, (lang, len(texts))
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
