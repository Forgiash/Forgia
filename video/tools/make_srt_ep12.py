#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Multilingual subtitles for Episode 12 (IT / EN / FR / ES): SRT (YouTube) + VTT (website)."""
from __future__ import annotations

import re
from pathlib import Path

VIDEO_ROOT = Path(__file__).resolve().parent.parent
EP = VIDEO_ROOT / "ep12-forgia-vs-odoosh"
SITE_VIDEO = Path(r"C:\Users\mauri\Documents\Progetto predefinito\forgia-site\assets\video")
BASE = "ep12-forgia-vs-odoosh"

T = {
    "en": [
        "In this final episode: Forgia compared with Odoo.sh, honestly.",
        "Same workflow, different ownership: let's see where Forgia wins, where Odoo.sh wins, and what depends on you.",
        "Odoo.sh is the official managed platform: zero infrastructure and many built-in developer tools, on Odoo's cloud.",
        "Forgia reproduces its branch-and-build model on a server you control; here is the feature-by-feature comparison.",
        "Where Forgia wins: predictable cost, no hosting fee per worker or staging, and backups with your own frequency: manual backups never expire, and every deploy takes a pre-deploy backup.",
        "Staging is free and unlimited, databases persist, local users get two-step verification without GitHub, and there is a full REST and WebSocket API with one year of audit log.",
        "And the console speaks four languages, with contextual PDF help and an optional manual assistant.",
        "Where Odoo.sh wins: zero infrastructure to maintain, the online editor on production too, a profiler, deeper monitoring with HTTP and email metrics, and managed high availability.",
        "It depends on your needs: data sovereignty, update scheduling, public demo links and the version life cycle; GitHub integration and migrations are on par.",
        "And Forgia is honest about its limits: it is not a managed service, it does not include Enterprise sources, and high availability needs a second VPS you promote yourself.",
        "Choose Odoo.sh for zero infrastructure and managed monitoring; choose Forgia for your data, your server and predictable costs, if you are comfortable running Docker.",
        "The full comparison is on forgiash.com, in four languages.",
        "That's all for the Forgia video series: Forgia is open source and free, the code is on GitHub at Forgiash/Forgia, and the guide is at forgiash.com.",
        "Install it on your server, and tell us what you build.",
    ],
    "it": [
        "In quest'ultimo episodio: Forgia confrontata con Odoo.sh, onestamente.",
        "Stesso flusso di lavoro, diversa proprietà: vediamo dove vince Forgia, dove vince Odoo.sh e cosa dipende da te.",
        "Odoo.sh è la piattaforma gestita ufficiale: zero infrastruttura e molti strumenti di sviluppo integrati, sul cloud di Odoo.",
        "Forgia riproduce il suo modello a branch e build su un server che controlli tu; ecco il confronto funzione per funzione.",
        "Dove vince Forgia: costo prevedibile, nessun canone per worker o staging, e backup con la frequenza che scegli: i manuali non scadono mai e ogni deploy fa un backup pre-deploy.",
        "Lo staging è gratuito e illimitato, i database restano, gli utenti locali hanno la verifica in due passaggi senza GitHub, e c'è un'API REST e WebSocket completa con un anno di registro attività.",
        "E la console parla quattro lingue, con help contestuale in PDF e assistente del manuale facoltativo.",
        "Dove vince Odoo.sh: zero infrastruttura da mantenere, l'editor online anche in produzione, un profiler, monitoraggio più profondo con metriche HTTP ed email e alta affidabilità gestita.",
        "Dipende dalle tue esigenze: sovranità dei dati, pianificazione degli aggiornamenti, link pubblici per le demo e ciclo di vita delle versioni; integrazione GitHub e migrazioni sono alla pari.",
        "E Forgia è onesta sui suoi limiti: non è un servizio gestito, non include i sorgenti Enterprise, e l'alta affidabilità richiede una seconda VPS che promuovi tu.",
        "Scegli Odoo.sh per zero infrastruttura e monitoraggio gestito; scegli Forgia per i tuoi dati, il tuo server e costi prevedibili, se ti trovi bene con Docker.",
        "Il confronto completo è su forgiash.com, in quattro lingue.",
        "È tutto per la serie video di Forgia: Forgia è open source e gratuito, il codice è su GitHub su Forgiash/Forgia e la guida è su forgiash.com.",
        "Installala sul tuo server e raccontaci cosa costruisci.",
    ],
    "fr": [
        "Dans cet épisode final : Forgia comparée à Odoo.sh, honnêtement.",
        "Même flux de travail, autre propriété : voyons où Forgia gagne, où Odoo.sh gagne et ce qui dépend de vous.",
        "Odoo.sh est la plateforme gérée officielle : zéro infrastructure et de nombreux outils de développement intégrés, sur le cloud d'Odoo.",
        "Forgia reproduit son modèle de branches et de builds sur un serveur que vous contrôlez ; voici la comparaison fonction par fonction.",
        "Où Forgia gagne : un coût prévisible, aucun frais par worker ou staging, et des sauvegardes à la fréquence de votre choix : les manuelles n'expirent jamais et chaque déploiement fait une sauvegarde pré-déploiement.",
        "Le staging est gratuit et illimité, les bases persistent, les utilisateurs locaux ont la vérification en deux étapes sans GitHub, et il y a une API REST et WebSocket complète avec un an de journal d'activité.",
        "Et la console parle quatre langues, avec une aide contextuelle en PDF et un assistant du manuel en option.",
        "Où Odoo.sh gagne : zéro infrastructure à maintenir, l'éditeur en ligne aussi en production, un profiler, une supervision plus poussée avec des métriques HTTP et e-mail, et une haute disponibilité gérée.",
        "Cela dépend de vos besoins : souveraineté des données, planification des mises à jour, liens de démo publics et cycle de vie des versions ; l'intégration GitHub et les migrations sont à égalité.",
        "Et Forgia est honnête sur ses limites : ce n'est pas un service géré, elle n'inclut pas les sources Enterprise, et la haute disponibilité demande un second VPS que vous promouvez vous-même.",
        "Choisissez Odoo.sh pour zéro infrastructure et une supervision gérée ; choisissez Forgia pour vos données, votre serveur et des coûts prévisibles, si vous êtes à l'aise avec Docker.",
        "La comparaison complète est sur forgiash.com, en quatre langues.",
        "C'est tout pour la série vidéo Forgia : Forgia est open source et gratuit, le code est sur GitHub sur Forgiash/Forgia et le guide est sur forgiash.com.",
        "Installez-la sur votre serveur et racontez-nous ce que vous construisez.",
    ],
    "es": [
        "En este episodio final: Forgia comparada con Odoo.sh, con honestidad.",
        "Mismo flujo de trabajo, otra propiedad: veamos dónde gana Forgia, dónde gana Odoo.sh y qué depende de ti.",
        "Odoo.sh es la plataforma gestionada oficial: cero infraestructura y muchas herramientas de desarrollo integradas, en la nube de Odoo.",
        "Forgia reproduce su modelo de ramas y builds en un servidor que controlas tú; esta es la comparación función por función.",
        "Donde gana Forgia: coste previsible, sin cuota por worker ni staging, y copias de seguridad con la frecuencia que elijas: las manuales nunca caducan y cada despliegue hace una copia previa.",
        "El staging es gratuito e ilimitado, las bases de datos persisten, los usuarios locales tienen verificación en dos pasos sin GitHub, y hay una API REST y WebSocket completa con un año de registro de actividad.",
        "Y la consola habla cuatro idiomas, con ayuda contextual en PDF y asistente del manual opcional.",
        "Donde gana Odoo.sh: cero infraestructura que mantener, el editor en línea también en producción, un profiler, monitorización más profunda con métricas HTTP y de correo, y alta disponibilidad gestionada.",
        "Depende de tus necesidades: soberanía de los datos, planificación de actualizaciones, enlaces públicos de demo y ciclo de vida de las versiones; la integración con GitHub y las migraciones están a la par.",
        "Y Forgia es honesta con sus límites: no es un servicio gestionado, no incluye las fuentes Enterprise, y la alta disponibilidad necesita una segunda VPS que promueves tú.",
        "Elige Odoo.sh para cero infraestructura y monitorización gestionada; elige Forgia para tus datos, tu servidor y costes previsibles, si te sientes cómodo con Docker.",
        "La comparación completa está en forgiash.com, en cuatro idiomas.",
        "Eso es todo para la serie de vídeos de Forgia: Forgia es open source y gratuito, el código está en GitHub en Forgiash/Forgia y la guía en forgiash.com.",
        "Instálala en tu servidor y cuéntanos qué construyes.",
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
    src = VIDEO_ROOT / "_work" / "ep12_base.srt"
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
