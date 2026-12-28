#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Multilingual subtitles for Episode 22 (IT / EN / FR / ES): SRT (YouTube) + VTT (website)."""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

VIDEO_ROOT = Path(__file__).resolve().parent.parent
EP = VIDEO_ROOT / "ep22-find-slow-code"
SITE_VIDEO = Path(r"C:\Users\mauri\Documents\Progetto predefinito\forgia-site\assets\video")
BASE = "ep22-find-slow-code"
TO_SITE = "--no-site" not in sys.argv[1:]  # --no-site: only this episode's folder

from make_vo_ep22 import SCENES  # noqa: E402  (the English text is the voice's)

T = {
    "en": [s for scene in SCENES.values() for s in scene],
    "it": [
        "In questo episodio: Odoo è diventato lento. Scopriamo quando è successo e quale riga di codice ne è la causa.",
        "Forgia 1.3 porta due strumenti nuovi per farlo: i grafici delle richieste nel Monitoraggio e un profiler del codice.",
        "Gli utenti dicono che convalidare una consegna richiede un'eternità. Apri il branch di produzione e la scheda Monitoraggio.",
        "Sotto CPU e memoria ci sono tre grafici nuovi: richieste, errori e tempo di risposta.",
        "Le richieste sono quelle di una normale giornata di lavoro e gli errori sono pochi: quindi non è il traffico.",
        "Ma guarda il tempo di risposta: alle dieci e mezza salta da circa duecento millisecondi a più di seicento, e resta lì.",
        "Che cosa è cambiato a quell'ora? La risposta è nella scheda Build: un deploy, con le nuove tariffe di consegna.",
        "Ora sappiamo quando. Per capire perché, apri la nuova scheda Profiler: registra che cosa fa Odoo, senza riavviarlo.",
        "Premi Avvia la registrazione, vai in Odoo e ripeti l'operazione lenta, poi premi Ferma e mostra.",
        "La registrazione rallenta un po' Odoo, quindi in produzione tienila breve.",
        "Ecco dove è andato il tempo: quasi tre quarti del lavoro sono attesa del database, e la maggior parte passa dai nostri moduli.",
        "Nel grafico, più un riquadro è largo, più tempo ha preso, e l'arancione è il tuo codice. Clicca il riquadro arancione più largo in basso.",
        "È la funzione delle tariffe di consegna, e Forgia mostra il file e la riga: stock picking, riga 61.",
        "Alla riga 61 c'è una ricerca dentro un ciclo: una query per ogni prodotto della consegna.",
        "La correzione è cercare una volta sola, prima del ciclo. Fai il push, provala in staging, poi portala in produzione.",
        "Il giorno dopo, lo stesso grafico ti dice se ha funzionato: dopo il deploy, il tempo di risposta è tornato com'era.",
        "Da \"Odoo è lento\" alla riga da correggere, senza tirare a indovinare.",
        "Forgia è open source e gratuito: il codice è su GitHub, su Forgiash/Forgia, e la guida è su forgiash.com.",
    ],
    "fr": [
        "Dans cet épisode : Odoo est devenu lent. Voyons quand c'est arrivé, et quelle ligne de code est en cause.",
        "Forgia 1.3 apporte deux nouveaux outils pour cela : les graphiques des requêtes dans Supervision et un profiler de code.",
        "Les utilisateurs disent que valider une livraison prend une éternité. Ouvrez la branche de production et l'onglet Supervision.",
        "Sous le CPU et la mémoire se trouvent trois nouveaux graphiques : requêtes, erreurs et temps de réponse.",
        "Les requêtes sont celles d'une journée de travail normale et les erreurs sont rares : ce n'est donc pas le trafic.",
        "Mais regardez le temps de réponse : à dix heures et demie, il passe d'environ deux cents millisecondes à plus de six cents, et il y reste.",
        "Qu'est-ce qui a changé à ce moment-là ? L'onglet Build a la réponse : un déploiement, avec les nouveaux tarifs de livraison.",
        "Nous savons maintenant quand. Pour comprendre pourquoi, ouvrez le nouvel onglet Profiler : il enregistre ce que fait Odoo, sans le redémarrer.",
        "Cliquez sur Lancer l'enregistrement, allez dans Odoo et refaites l'opération lente, puis cliquez sur Arrêter et afficher.",
        "L'enregistrement ralentit un peu Odoo : en production, gardez-le court.",
        "Voici où est passé le temps : près des trois quarts du travail sont de l'attente de la base, et l'essentiel passe par nos propres modules.",
        "Dans le graphique, plus un bloc est large, plus il a pris de temps, et l'orange est votre code. Cliquez sur le bloc orange le plus large en bas.",
        "C'est la fonction des tarifs de livraison, et Forgia affiche le fichier et la ligne : stock picking, ligne 61.",
        "À la ligne 61, il y a une recherche dans une boucle : une requête pour chaque produit de la livraison.",
        "La correction : chercher une seule fois, avant la boucle. Faites le push, essayez en staging, puis mettez en production.",
        "Le lendemain, le même graphique vous dit si cela a marché : après le déploiement, le temps de réponse est revenu à son niveau d'avant.",
        "De « Odoo est lent » à la ligne à corriger, sans deviner.",
        "Forgia est open source et gratuit : le code est sur GitHub, sur Forgiash/Forgia, et le guide est sur forgiash.com.",
    ],
    "es": [
        "En este episodio: Odoo se ha vuelto lento. Veamos cuándo ocurrió y qué línea de código tiene la culpa.",
        "Forgia 1.3 trae dos herramientas nuevas para esto: los gráficos de peticiones en Monitorización y un profiler de código.",
        "Los usuarios dicen que validar una entrega tarda una eternidad. Abre la rama de producción y la pestaña Monitorización.",
        "Debajo de CPU y memoria hay tres gráficos nuevos: peticiones, errores y tiempo de respuesta.",
        "Las peticiones son las de un día de trabajo normal y los errores son pocos: así que no es el tráfico.",
        "Pero mira el tiempo de respuesta: a las diez y media salta de unos doscientos milisegundos a más de seiscientos, y ahí se queda.",
        "¿Qué cambió a esa hora? La pestaña Build tiene la respuesta: un despliegue, con las nuevas tarifas de entrega.",
        "Ya sabemos cuándo. Para saber por qué, abre la nueva pestaña Profiler: graba lo que hace Odoo, sin reiniciarlo.",
        "Pulsa Iniciar la grabación, ve a Odoo y repite la operación lenta, y luego pulsa Detener y mostrar.",
        "La grabación ralentiza un poco Odoo, así que en producción hazla breve.",
        "Aquí se ve en qué se fue el tiempo: casi tres cuartas partes del trabajo son espera de la base de datos, y la mayor parte pasa por nuestros módulos.",
        "En el gráfico, cuanto más ancho es un recuadro, más tiempo ha llevado, y el naranja es tu código. Pulsa el recuadro naranja más ancho de abajo.",
        "Es la función de las tarifas de entrega, y Forgia muestra el archivo y la línea: stock picking, línea 61.",
        "En la línea 61 hay una búsqueda dentro de un bucle: una consulta por cada producto de la entrega.",
        "La solución es buscar una sola vez, antes del bucle. Haz push, pruébalo en staging y luego pásalo a producción.",
        "Al día siguiente, el mismo gráfico te dice si ha funcionado: después del despliegue, el tiempo de respuesta ha vuelto a ser el de antes.",
        "De \"Odoo va lento\" a la línea que hay que corregir, sin adivinar.",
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
    src = VIDEO_ROOT / "_work" / "ep22_base.srt"
    cues = parse_srt(src)
    assert len(cues) == 18, len(cues)
    if TO_SITE:
        SITE_VIDEO.mkdir(parents=True, exist_ok=True)
    for lang, texts in T.items():
        assert len(texts) == 18, (lang, len(texts))
        srt_lines, vtt_lines = [], ["WEBVTT", ""]
        for (n, t0, t1), txt in zip(cues, texts):
            body = split_lines(txt)
            srt_lines += [str(n), f"{t0} --> {t1}", body, ""]
            vtt_lines += [f"{n}", f"{t0.replace(',', '.')} --> {t1.replace(',', '.')}", body, ""]
        (EP / f"{BASE}.{lang}.srt").write_text("\n".join(srt_lines) + "\n", encoding="utf-8", newline="\n")
        (EP / f"{BASE}.{lang}.vtt").write_text("\n".join(vtt_lines) + "\n", encoding="utf-8", newline="\n")
        if lang == "en":
            (EP / f"{BASE}.srt").write_text("\n".join(srt_lines) + "\n", encoding="utf-8", newline="\n")
        if TO_SITE:
            (SITE_VIDEO / f"{BASE}.{lang}.vtt").write_text("\n".join(vtt_lines) + "\n", encoding="utf-8", newline="\n")
        print("written", lang, "srt + vtt")


if __name__ == "__main__":
    main()
