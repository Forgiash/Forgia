#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Multilingual subtitles for Episode 19 (IT / EN / FR / ES): SRT (YouTube) + VTT (website)."""
from __future__ import annotations

import re
from pathlib import Path

VIDEO_ROOT = Path(__file__).resolve().parent.parent
EP = VIDEO_ROOT / "ep19-dev-builds"
SITE_VIDEO = Path(r"C:\Users\mauri\Documents\Progetto predefinito\forgia-site\assets\video")
BASE = "ep19-dev-builds"

T = {
    "en": [
        "In this episode: development builds made to measure: keep the data between builds, choose modules and tests, and run another Odoo version on one branch.",
        "Every development branch has its own options in the Branch tab, under Development builds.",
        "Let's start with keeping the data: on the development branch feature/invoicing, open the Branch tab.",
        "Under Database between builds, choose Keep the database and update the modules, then press Save.",
        "Press Rebuild: the database stays, the modules are updated, and the data you entered is still there at the next push.",
        "On feature/report, the same box decides what to install: set Modules to install to Only a list of modules.",
        "Type the technical names separated by commas: sale_management, acme_reports; Forgia installs them with their dependencies and leaves the other repository modules out.",
        "Under Tests choose Always, and in Test tags type /acme_reports, the same syntax as Odoo's --test-tags.",
        "Save and Rebuild: the log says which modules were chosen, and runs the tests on the new database.",
        "Now the Odoo version: in the same box, switch Version from As the project to 20.0.",
        "Forgia asks for confirmation: an Odoo database does not run on another version, so the branch database is deleted and recreated empty with the new version.",
        "The log says Odoo 20.0, and staging and production stay on 19.0; when the migration is ready, change the version in the project settings.",
        "Keep the data, pick the modules and the tests, try the next Odoo version on a branch: that's a development build made to measure.",
        "Forgia is open source and free: the code is on GitHub at Forgiash/Forgia, and the guide is at forgiash.com.",
    ],
    "it": [
        "In questo episodio: build di sviluppo su misura: mantenere i dati tra una build e l'altra, scegliere moduli e test e usare un'altra versione di Odoo su un branch.",
        "Ogni branch di sviluppo ha le sue opzioni nella scheda Branch, nel riquadro Build di sviluppo.",
        "Partiamo dal tenere i dati: sul branch di sviluppo feature/invoicing, apri la scheda Branch.",
        "In Database tra una build e l'altra scegli Mantieni il database e aggiorna i moduli, poi premi Salva.",
        "Premi Ricostruisci: il database resta, i moduli vengono aggiornati e i dati che hai inserito sono ancora lì al prossimo push.",
        "Su feature/report, lo stesso riquadro decide cosa installare: imposta Moduli da installare su Solo un elenco di moduli.",
        "Scrivi i nomi tecnici separati da virgole: sale_management, acme_reports; Forgia li installa con le loro dipendenze e lascia fuori gli altri moduli del repository.",
        "In Test scegli Sempre, e in Test tag scrivi /acme_reports, la stessa sintassi di --test-tags di Odoo.",
        "Salva e Ricostruisci: il log dice quali moduli sono stati scelti e esegue i test sul nuovo database.",
        "Ora la versione di Odoo: nello stesso riquadro, cambia Versione da Come il progetto a 20.0.",
        "Forgia chiede conferma: un database Odoo non gira su un'altra versione, quindi il database del branch viene cancellato e ricreato vuoto con la nuova versione.",
        "Il log dice Odoo 20.0, e staging e produzione restano sulla 19.0; quando la migrazione è pronta, cambi la versione nelle impostazioni del progetto.",
        "Mantieni i dati, scegli i moduli e i test, prova la prossima versione di Odoo su un branch: ecco una build di sviluppo su misura.",
        "Forgia è open source e gratuito: il codice è su GitHub, su Forgiash/Forgia, e la guida è su forgiash.com.",
    ],
    "fr": [
        "Dans cet épisode : des builds de développement sur mesure : garder les données d'un build à l'autre, choisir les modules et les tests, et utiliser une autre version d'Odoo sur une branche.",
        "Chaque branche de développement a ses propres options dans l'onglet Branch, dans le cadre Builds de développement.",
        "Commençons par garder les données : sur la branche de développement feature/invoicing, ouvrez l'onglet Branch.",
        "Dans Base de données entre les builds, choisissez Garder la base de données et mettre à jour les modules, puis cliquez sur Enregistrer.",
        "Cliquez sur Reconstruire : la base de données reste, les modules sont mis à jour et les données saisies sont toujours là au prochain push.",
        "Sur feature/report, le même cadre décide quoi installer : réglez Modules à installer sur Seulement une liste de modules.",
        "Tapez les noms techniques séparés par des virgules : sale_management, acme_reports ; Forgia les installe avec leurs dépendances et laisse les autres modules du dépôt de côté.",
        "Dans Tests choisissez Toujours, et dans Test tags tapez /acme_reports, la même syntaxe que --test-tags d'Odoo.",
        "Enregistrez et Reconstruisez : le journal dit quels modules ont été choisis et lance les tests sur la nouvelle base de données.",
        "Maintenant la version d'Odoo : dans le même cadre, passez Version de Comme le projet à 20.0.",
        "Forgia demande confirmation : une base de données Odoo ne tourne pas sur une autre version, donc la base de la branche est supprimée et recréée vide avec la nouvelle version.",
        "Le journal indique Odoo 20.0, et staging et production restent en 19.0 ; quand la migration est prête, changez la version dans les paramètres du projet.",
        "Gardez les données, choisissez les modules et les tests, essayez la prochaine version d'Odoo sur une branche : voilà un build de développement sur mesure.",
        "Forgia est open source et gratuit : le code est sur GitHub, sur Forgiash/Forgia, et le guide est sur forgiash.com.",
    ],
    "es": [
        "En este episodio: builds de desarrollo a medida: conservar los datos entre builds, elegir módulos y tests, y usar otra versión de Odoo en una rama.",
        "Cada rama de desarrollo tiene sus propias opciones en la pestaña Branch, en el cuadro Builds de desarrollo.",
        "Empecemos por conservar los datos: en la rama de desarrollo feature/invoicing, abre la pestaña Branch.",
        "En Base de datos entre builds elige Mantener la base de datos y actualizar los módulos, y luego pulsa Guardar.",
        "Pulsa Reconstruir: la base de datos se queda, los módulos se actualizan y los datos que introdujiste siguen ahí en el siguiente push.",
        "En feature/report, el mismo cuadro decide qué instalar: pon Módulos a instalar en Solo una lista de módulos.",
        "Escribe los nombres técnicos separados por comas: sale_management, acme_reports; Forgia los instala con sus dependencias y deja fuera los demás módulos del repositorio.",
        "En Tests elige Siempre, y en Test tags escribe /acme_reports, la misma sintaxis de --test-tags de Odoo.",
        "Guarda y Reconstruye: el log dice qué módulos se eligieron y ejecuta los tests en la nueva base de datos.",
        "Ahora la versión de Odoo: en el mismo cuadro, cambia Versión de Como el proyecto a 20.0.",
        "Forgia pide confirmación: una base de datos Odoo no funciona en otra versión, así que la base de la rama se borra y se crea de nuevo vacía con la nueva versión.",
        "El log dice Odoo 20.0, y staging y producción siguen en 19.0; cuando la migración esté lista, cambia la versión en los ajustes del proyecto.",
        "Conserva los datos, elige los módulos y los tests, prueba la próxima versión de Odoo en una rama: eso es un build de desarrollo a medida.",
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
    src = VIDEO_ROOT / "_work" / "ep19_base.srt"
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
