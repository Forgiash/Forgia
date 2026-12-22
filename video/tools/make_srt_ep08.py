#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Multilingual subtitles for Episode 8 (IT / EN / FR / ES): SRT (YouTube) + VTT (website)."""
from __future__ import annotations

import re
from pathlib import Path

VIDEO_ROOT = Path(__file__).resolve().parent.parent
EP = VIDEO_ROOT / "ep08-staging-branches-promotion"
SITE_VIDEO = Path(r"C:\Users\mauri\Documents\Progetto predefinito\forgia-site\assets\video")
BASE = "ep08-staging-branches-promotion"

T = {
    "en": [
        "In this episode: staging, development branches, and how to promote a change to production, on Forgia.",
        "We'll create a staging branch and a development branch, see how their databases differ, and deploy to production with one click.",
        "This is production, the main branch: it is updated by pushes, or with Deploy to production from another branch.",
        "Let's add a staging branch: click plus Branch under Staging, name it staging slash invoicing, and keep Staging as the type.",
        "On its first build, staging copies the production database and neutralizes it: no emails, scheduled actions or payments leave this copy.",
        "In the Branch tab you can have it copy production again at the next build, or let every push rebuild it automatically.",
        "A development branch works the same way: its database starts from demo data or from a neutralized copy of production, and can stay across builds.",
        "When the change is ready, open the branch and click Deploy to production: Forgia merges it into main on GitHub and deploys with an automatic backup first.",
        "If something goes wrong, production rolls back to that backup, and every pre-deploy copy stays in the Backup tab.",
        "In the next episode: the JupyterLab editor and the manual assistant.",
        "Forgia is open source and free: the code is on GitHub at Forgiash/Forgia, and the guide is at forgiash.com.",
    ],
    "it": [
        "In questo episodio: staging, branch di sviluppo e come promuovere una modifica in produzione, su Forgia.",
        "Creiamo un branch di staging e uno di sviluppo, vediamo come cambiano i loro database e distribuiamo in produzione con un clic.",
        "Questa è la produzione, il branch main: si aggiorna con i push, oppure con Deploy to production da un altro branch.",
        "Aggiungiamo un branch di staging: clicca + Branch sotto Staging, chiamalo staging/invoicing e lascia Staging come tipo.",
        "Alla prima build, lo staging copia il database di produzione e lo neutralizza: nessuna email, azione pianificata o pagamento esce da questa copia.",
        "Nella scheda Branch puoi fargli ricopiare la produzione alla build successiva, oppure lasciare che ogni push lo ricostruisca automaticamente.",
        "Un branch di sviluppo funziona allo stesso modo: il database parte da dati dimostrativi o da una copia neutralizzata della produzione, e può restare tra una build e l'altra.",
        "Quando la modifica è pronta, apri il branch e clicca Deploy to production: Forgia lo unisce a main su GitHub e distribuisce con un backup automatico.",
        "Se qualcosa va storto, la produzione torna a quel backup, e tutte le copie pre-deploy restano nella scheda Backup.",
        "Nel prossimo episodio: l'editor JupyterLab e l'assistente del manuale.",
        "Forgia è open source e gratuito: il codice è su GitHub, su Forgiash/Forgia, e la guida è su forgiash.com.",
    ],
    "fr": [
        "Dans cet épisode : le staging, les branches de développement et comment promouvoir une modification en production, sur Forgia.",
        "Nous créons une branche de staging et une branche de développement, voyons comment leurs bases de données diffèrent et déployons en production en un clic.",
        "Ceci est la production, la branche main : elle est mise à jour par les push, ou avec Mettre en production depuis une autre branche.",
        "Ajoutons une branche de staging : cliquez sur + Branch sous Staging, nommez-la staging/invoicing et gardez Staging comme type.",
        "Lors de sa première build, le staging copie la base de données de production et la neutralise : aucun e-mail, aucune action planifiée ni paiement ne sort de cette copie.",
        "Dans l'onglet Branch, vous pouvez lui demander de recopier la production à la build suivante, ou laisser chaque push la reconstruire automatiquement.",
        "Une branche de développement fonctionne de la même manière : sa base de données part de données de démonstration ou d'une copie neutralisée de la production, et peut être conservée d'une build à l'autre.",
        "Quand la modification est prête, ouvrez la branche et cliquez sur Mettre en production : Forgia la fusionne dans main sur GitHub et déploie avec une sauvegarde automatique.",
        "Si quelque chose se passe mal, la production revient à cette sauvegarde, et toutes les copies avant déploiement restent dans l'onglet Backup.",
        "Dans le prochain épisode : l'éditeur JupyterLab et l'assistant du manuel.",
        "Forgia est open source et gratuit : le code est sur GitHub, sur Forgiash/Forgia, et le guide est sur forgiash.com.",
    ],
    "es": [
        "En este episodio: staging, ramas de desarrollo y cómo promover un cambio a producción, en Forgia.",
        "Crearemos una rama de staging y una rama de desarrollo, veremos cómo cambian sus bases de datos y desplegaremos en producción con un clic.",
        "Esta es la producción, la rama main: se actualiza con los push, o con Pasar a producción desde otra rama.",
        "Añadamos una rama de staging: haz clic en + Branch en Staging, llámala staging/invoicing y deja Staging como tipo.",
        "En su primera build, staging copia la base de datos de producción y la neutraliza: no salen correos, acciones programadas ni pagos de esta copia.",
        "En la pestaña Branch puedes hacer que vuelva a copiar la producción en la próxima build, o dejar que cada push la reconstruya automáticamente.",
        "Una rama de desarrollo funciona igual: su base de datos parte de datos de demostración o de una copia neutralizada de la producción, y puede conservarse entre builds.",
        "Cuando el cambio está listo, abre la rama y haz clic en Pasar a producción: Forgia la fusiona en main en GitHub y despliega con una copia de seguridad automática.",
        "Si algo va mal, la producción vuelve a esa copia de seguridad, y todas las copias previas al despliegue quedan en la pestaña Backup.",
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
    src = VIDEO_ROOT / "_work" / "ep08_base.srt"
    cues = parse_srt(src)
    assert len(cues) == 11, len(cues)
    SITE_VIDEO.mkdir(parents=True, exist_ok=True)
    for lang, texts in T.items():
        assert len(texts) == 11, (lang, len(texts))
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
