#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Multilingual subtitles for Episode 7 (IT / EN / FR / ES): SRT (YouTube) + VTT (website)."""
from __future__ import annotations

import re
from pathlib import Path

VIDEO_ROOT = Path(__file__).resolve().parent.parent
EP = VIDEO_ROOT / "ep07-themes-roles-audit-log"
SITE_VIDEO = Path(r"C:\Users\mauri\Documents\Progetto predefinito\forgia-site\assets\video")
BASE = "ep07-themes-roles-audit-log"

T = {
    "en": [
        "In this episode: themes, roles and the audit log, on Forgia.",
        "We'll change the console theme, turn on two-step verification, assign project roles, use Open as, and check the activity log.",
        "Forgia has five console themes: automatic, light, dark, midnight blue and sky blue. Pick one from the top bar: it is saved in this browser.",
        "To secure your account, click your name and turn on two-step verification: scan the QR code with an authenticator app, then enter the six-digit code it shows.",
        "In the Collaborators tab you decide who works on the project and with which role: Admin, Tester or Developer. Each role only reaches the branches it is allowed to.",
        "Open as lets you enter Odoo as any user of the database, to see menus and access rights exactly as that user sees them.",
        "Finally, System and the Activity tab: every sign-in, role change, two-step verification and access to Odoo is recorded in the audit log, with the user, the action and the time.",
        "In the next episode: the JupyterLab editor and the manual assistant.",
        "Forgia is open source and free: the code is on GitHub at Forgiash/Forgia, and the guide is at forgiash.com.",
    ],
    "it": [
        "In questo episodio: temi, ruoli e registro delle attività, su Forgia.",
        "Cambiamo il tema della console, attiviamo la verifica in due passaggi, assegniamo i ruoli di progetto, usiamo Apri come e controlliamo il registro delle attività.",
        "Forgia ha cinque temi per la console: automatico, chiaro, scuro, blu notte e azzurro. Scegline uno dalla barra in alto: viene salvato in questo browser.",
        "Per proteggere il tuo account, clicca il tuo nome e attiva la verifica in due passaggi: inquadra il codice QR con un'app di autenticazione, poi inserisci il codice di sei cifre che mostra.",
        "Nella scheda Collaboratori decidi chi lavora sul progetto e con quale ruolo: Admin, Tester o Developer. Ogni ruolo raggiunge solo i branch che gli sono consentiti.",
        "Apri come ti permette di entrare in Odoo come qualsiasi utente del database, per vedere menu e permessi esattamente come li vede quell'utente.",
        "Infine, Sistema e la scheda Attività: ogni accesso, cambio di ruolo, verifica in due passaggi e ingresso in Odoo viene registrato nel registro delle attività, con utente, azione e ora.",
        "Nel prossimo episodio: l'editor JupyterLab e l'assistente del manuale.",
        "Forgia è open source e gratuito: il codice è su GitHub, su Forgiash/Forgia, e la guida è su forgiash.com.",
    ],
    "fr": [
        "Dans cet épisode : thèmes, rôles et journal des activités, sur Forgia.",
        "Nous changeons le thème de la console, activons la vérification en deux étapes, attribuons les rôles du projet, utilisons Ouvrir en tant que et consultons le journal des activités.",
        "Forgia propose cinq thèmes pour la console : automatique, clair, sombre, bleu nuit et bleu ciel. Choisissez-en un dans la barre du haut : il est enregistré dans ce navigateur.",
        "Pour protéger votre compte, cliquez sur votre nom et activez la vérification en deux étapes : scannez le code QR avec une application d'authentification, puis saisissez le code à six chiffres qu'elle affiche.",
        "Dans l'onglet Collaborateurs, vous décidez qui travaille sur le projet et avec quel rôle : Admin, Tester ou Developer. Chaque rôle n'atteint que les branches qui lui sont autorisées.",
        "Ouvrir en tant que permet d'entrer dans Odoo en tant que n'importe quel utilisateur de la base, pour voir les menus et les droits exactement comme cet utilisateur les voit.",
        "Enfin, Système et l'onglet Activité : chaque connexion, changement de rôle, vérification en deux étapes et accès à Odoo est enregistré dans le journal des activités, avec l'utilisateur, l'action et l'heure.",
        "Dans le prochain épisode : l'éditeur JupyterLab et l'assistant du manuel.",
        "Forgia est open source et gratuit : le code est sur GitHub, sur Forgiash/Forgia, et le guide est sur forgiash.com.",
    ],
    "es": [
        "En este episodio: temas, roles y registro de actividad, en Forgia.",
        "Cambiamos el tema de la consola, activamos la verificación en dos pasos, asignamos los roles del proyecto, usamos Abrir como y consultamos el registro de actividad.",
        "Forgia tiene cinco temas para la consola: automático, claro, oscuro, azul noche y celeste. Elige uno en la barra superior: se guarda en este navegador.",
        "Para proteger tu cuenta, haz clic en tu nombre y activa la verificación en dos pasos: escanea el código QR con una app de autenticación y luego escribe el código de seis cifras que muestra.",
        "En la pestaña Colaboradores decides quién trabaja en el proyecto y con qué rol: Admin, Tester o Developer. Cada rol solo accede a las ramas que le corresponden.",
        "Abrir como te permite entrar en Odoo como cualquier usuario de la base de datos, para ver los menús y permisos exactamente como los ve ese usuario.",
        "Por último, Sistema y la pestaña Actividad: cada inicio de sesión, cambio de rol, verificación en dos pasos y acceso a Odoo queda registrado en el registro de actividad, con el usuario, la acción y la hora.",
        "En el próximo episodio: el editor JupyterLab y el asistente del manual.",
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
    src = VIDEO_ROOT / "_work" / "ep07_base.srt"
    cues = parse_srt(src)
    assert len(cues) == 9, len(cues)
    SITE_VIDEO.mkdir(parents=True, exist_ok=True)
    for lang, texts in T.items():
        assert len(texts) == 9, (lang, len(texts))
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
