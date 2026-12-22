#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Multilingual subtitles for Episode 18 (IT / EN / FR / ES): SRT (YouTube) + VTT (website)."""
from __future__ import annotations

import re
from pathlib import Path

VIDEO_ROOT = Path(__file__).resolve().parent.parent
EP = VIDEO_ROOT / "ep18-build-failed"
SITE_VIDEO = Path(r"C:\Users\mauri\Documents\Progetto predefinito\forgia-site\assets\video")
BASE = "ep18-build-failed"

T = {
    "en": [
        "The build failed. Now what? Read the log, copy it, fix the code, and rebuild.",
        "Three classic errors on a development branch: a missing Python library, a wrong field in a view, a missing Odoo dependency.",
        "Open the failed build's log: errors are red, warnings yellow, commands light blue.",
        "Read from the bottom: ModuleNotFoundError, no module named stdnum: a Python library is missing.",
        "Press Copy the whole log: it all goes to the clipboard, ready for a ticket or an email.",
        "Add it to requirements.txt, at the repository root: python-stdnum. Forgia installs it once and reuses it.",
        "Commit, push, rebuild: on GitHub a push builds by itself, or press Rebuild here.",
        "This time the library is there and Odoo goes further: a ParseError near line 12.",
        "The field acme_prioriti does not exist in the model: the view has one letter too many.",
        "The field in the model is acme_priority: correct the view, commit and push.",
        "Press Rebuild: Forgia tries the module again on a new database.",
        "Module not installable, skipped: missing dependency acme_core.",
        "The manifest depends on acme_core, which is not in the repository or in Odoo Community.",
        "Remove acme_core from depends in the manifest, commit, push, and rebuild.",
        "This time: Modules loaded, Service started, Build finished: success.",
        "The Build tab keeps the three failed attempts, each with its Copy log button.",
        "Production is not touched, and on a development branch no email leaves.",
        "Read the last lines, copy the log, fix the cause, rebuild.",
        "Forgia is open source and free: the code is on GitHub at Forgiash/Forgia, and the guide is at forgiash.com.",
    ],
    "it": [
        "La build è fallita. E adesso? Leggi il log, copialo, correggi il codice e ricostruisci.",
        "Tre errori tipici su un branch di sviluppo: una libreria Python mancante, un campo sbagliato in una vista, una dipendenza Odoo mancante.",
        "Apri il log della build fallita: gli errori sono rossi, i warning gialli, i comandi azzurri.",
        "Leggi dal fondo: ModuleNotFoundError, no module named stdnum: manca una libreria Python.",
        "Premi Copia tutto il log: finisce tutto negli appunti, pronto per un ticket o un'email.",
        "Aggiungila a requirements.txt, nella radice del repository: python-stdnum. Forgia la installa una volta e la riusa.",
        "Commit, push, ricostruisci: su GitHub un push fa partire la build da solo, oppure premi Ricostruisci qui.",
        "Stavolta la libreria c'è e Odoo va avanti: un ParseError vicino alla riga 12.",
        "Il campo acme_prioriti non esiste nel modello: la vista ha una lettera di troppo.",
        "Il campo nel modello è acme_priority: correggi la vista, commit e push.",
        "Premi Ricostruisci: Forgia riprova il modulo su un database nuovo.",
        "Modulo non installabile, saltato: manca la dipendenza acme_core.",
        "Il manifest dipende da acme_core, che non c'è nel repository né in Odoo Community.",
        "Togli acme_core da depends nel manifest, commit, push e ricostruisci.",
        "Stavolta: moduli caricati, servizio avviato, build terminata: successo.",
        "La scheda Build conserva i tre tentativi falliti, ognuno con il suo pulsante Copia log.",
        "La produzione non viene toccata, e su un branch di sviluppo non esce nessuna email.",
        "Leggi le ultime righe, copia il log, correggi la causa, ricostruisci.",
        "Forgia è open source e gratuito: il codice è su GitHub, su Forgiash/Forgia, e la guida è su forgiash.com.",
    ],
    "fr": [
        "La build a échoué. Et maintenant ? Lisez le journal, copiez-le, corrigez le code et relancez la build.",
        "Trois erreurs classiques sur une branche de développement : une bibliothèque Python manquante, un champ erroné dans une vue, une dépendance Odoo manquante.",
        "Ouvrez le journal de la build échouée : les erreurs sont rouges, les avertissements jaunes, les commandes bleu clair.",
        "Lisez par le bas : ModuleNotFoundError, no module named stdnum : une bibliothèque Python manque.",
        "Cliquez sur Copier tout le log : tout arrive dans le presse-papiers, prêt pour un ticket ou un e-mail.",
        "Ajoutez-la à requirements.txt, à la racine du dépôt : python-stdnum. Forgia l'installe une fois et la réutilise.",
        "Commit, push, relancez : sur GitHub un push lance la build tout seul, ou cliquez sur Reconstruire ici.",
        "Cette fois la bibliothèque est là et Odoo va plus loin : une ParseError vers la ligne 12.",
        "Le champ acme_prioriti n'existe pas dans le modèle : la vue a une lettre de trop.",
        "Le champ du modèle est acme_priority : corrigez la vue, commit et push.",
        "Cliquez sur Reconstruire : Forgia réessaie le module sur une nouvelle base de données.",
        "Module non installable, ignoré : dépendance acme_core manquante.",
        "Le manifeste dépend d'acme_core, absent du dépôt comme d'Odoo Community.",
        "Retirez acme_core de depends dans le manifeste, commit, push, et relancez la build.",
        "Cette fois : Modules loaded, Service started, Build finished: success.",
        "L'onglet Build garde les trois tentatives échouées, chacune avec son bouton Copier le log.",
        "La production n'est pas touchée, et sur une branche de développement aucun e-mail ne part.",
        "Lisez les dernières lignes, copiez le journal, corrigez la cause, relancez.",
        "Forgia est open source et gratuit : le code est sur GitHub, sur Forgiash/Forgia, et le guide est sur forgiash.com.",
    ],
    "es": [
        "La build ha fallado. ¿Y ahora? Lee el log, cópialo, corrige el código y vuelve a construir.",
        "Tres errores típicos en una rama de desarrollo: una librería Python que falta, un campo equivocado en una vista, una dependencia de Odoo que falta.",
        "Abre el log de la build fallida: los errores son rojos, los avisos amarillos, los comandos azul claro.",
        "Lee desde abajo: ModuleNotFoundError, no module named stdnum: falta una librería Python.",
        "Pulsa Copiar todo el log: todo va al portapapeles, listo para un ticket o un correo.",
        "Añádela a requirements.txt, en la raíz del repositorio: python-stdnum. Forgia la instala una vez y la reutiliza.",
        "Commit, push, reconstruye: en GitHub un push lanza la build solo, o pulsa Reconstruir aquí.",
        "Esta vez la librería está y Odoo sigue adelante: un ParseError cerca de la línea 12.",
        "El campo acme_prioriti no existe en el modelo: la vista tiene una letra de más.",
        "El campo del modelo es acme_priority: corrige la vista, commit y push.",
        "Pulsa Reconstruir: Forgia vuelve a probar el módulo en una base de datos nueva.",
        "Módulo no instalable, omitido: falta la dependencia acme_core.",
        "El manifest depende de acme_core, que no está en el repositorio ni en Odoo Community.",
        "Quita acme_core de depends en el manifest, commit, push y reconstruye.",
        "Esta vez: Modules loaded, Service started, Build finished: success.",
        "La pestaña Build conserva los tres intentos fallidos, cada uno con su botón Copiar log.",
        "Producción no se toca, y en una rama de desarrollo no sale ningún correo.",
        "Lee las últimas líneas, copia el log, corrige la causa, reconstruye.",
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
    src = VIDEO_ROOT / "_work" / "ep18_base.srt"
    cues = parse_srt(src)
    assert len(cues) == 19, len(cues)
    SITE_VIDEO.mkdir(parents=True, exist_ok=True)
    for lang, texts in T.items():
        assert len(texts) == 19, (lang, len(texts))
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
