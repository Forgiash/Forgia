#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Multilingual subtitles for Episode 20 (IT / EN / FR / ES): SRT (YouTube) + VTT (website)."""
from __future__ import annotations

import re
from pathlib import Path

VIDEO_ROOT = Path(__file__).resolve().parent.parent
EP = VIDEO_ROOT / "ep20-team"
SITE_VIDEO = Path(r"C:\Users\mauri\Documents\Progetto predefinito\forgia-site\assets\video")
BASE = "ep20-team"

T = {
    "en": [
        "In this episode: working as a team. SSH keys for every collaborator, roles per person, and email alerts when a build or a backup fails.",
        "Everyone signs in with their own account, and sees only what their role allows.",
        "On demo's account, open Your account from your name at the top, and find SSH keys.",
        "Import from GitHub takes your GitHub keys, or paste a public key, give it a name and press Add key.",
        "The console shows the fingerprint, when it was added and when it was last used; Remove disables it at once.",
        "In the branch's Shell tab, SSH access gives you the command to copy: a real shell in the container, from your PC, with odoo-shell, psql and the Odoo commands ready.",
        "In the Collaborators tab you choose a person, choose the role, and add them to the project.",
        "Admin does everything: settings, backups, collaborators and deploy to production.",
        "Tester works on development and staging, Developer only on development; production is off limits for both.",
        "Sign in as marco, a Developer: on a development branch he can rebuild, open the shell and read the logs, but Backup, Project and Collaborators are gone.",
        "On staging and production he only sees Build and Build log: forbidden buttons are hidden, and the API refuses them anyway.",
        "When something fails and nobody is watching the console? In System, Notifications, Forgia emails you for failed builds, backups, off-site copies and Odoo updates.",
        "Tick Send email notifications, type the recipients, choose the language and when to write: production only, production and staging, or every branch.",
        "Then the SMTP server and the sender: press Save and send a test email.",
        "The same alert for the same branch arrives at most once every six hours; failed builds always arrive.",
        "SSH keys, roles and email alerts: now the whole team can work on Forgia, and you know when something breaks.",
        "Keys, roles and alerts: the whole team works together, safely.",
        "Forgia is open source and free: the code is on GitHub at Forgiash/Forgia, and the guide is at forgiash.com."
    ],
    "it": [
        "In questo episodio: lavorare in squadra. Chiavi SSH per ogni collaboratore, un ruolo per persona e avvisi via email quando una build o un backup fallisce.",
        "Ognuno entra con il proprio account e vede solo quello che il suo ruolo permette.",
        "Sull'account demo, apri Il tuo account dal tuo nome in alto e trova Chiavi SSH.",
        "Importa da GitHub prende le chiavi del tuo profilo GitHub, oppure incolla una chiave pubblica, dalle un nome e premi Aggiungi chiave.",
        "La console mostra l'impronta, quando è stata aggiunta e quando è stata usata l'ultima volta; Togli la disattiva subito.",
        "Nella scheda Shell del branch, Accesso SSH dà il comando da copiare: una shell vera nel container, dal tuo PC, con odoo-shell, psql e i comandi Odoo pronti.",
        "Nella scheda Collaboratori scegli una persona, scegli il ruolo e la aggiungi al progetto.",
        "Admin fa tutto: impostazioni, backup, collaboratori e Porta in produzione.",
        "Tester lavora su sviluppo e staging, Developer solo su sviluppo; la produzione è off limits per entrambi.",
        "Entra come marco, uno Developer: su un branch di sviluppo può ricostruire, aprire la shell e leggere i log, ma Backup, Progetto e Collaboratori non ci sono.",
        "Su staging e produzione vede solo Build e Log build: i pulsanti non permessi sono nascosti, e l'API li rifiuta comunque.",
        "Quando qualcosa fallisce e nessuno guarda la console? In Sistema, Notifiche, Forgia ti scrive per build fallite, backup, copie fuori sede e aggiornamenti di Odoo non riusciti.",
        "Spunta Invia le notifiche email, scrivi i destinatari, scegli la lingua e quando scrivere: solo produzione, produzione e staging, o tutti i branch.",
        "Poi il server SMTP e il mittente: premi Salva e manda un'email di prova.",
        "Lo stesso avviso per lo stesso branch arriva al massimo una volta ogni sei ore; le build fallite arrivano sempre.",
        "Chiavi SSH, ruoli e avvisi email: ora tutta la squadra può lavorare su Forgia, e sai quando qualcosa si rompe.",
        "Chiavi, ruoli e avvisi: tutta la squadra lavora insieme, in sicurezza.",
        "Forgia è open source e gratuito: il codice è su GitHub, su Forgiash/Forgia, e la guida è su forgiash.com."
    ],
    "fr": [
        "Dans cet épisode : travailler en équipe. Des clés SSH pour chaque collaborateur, un rôle par personne et des alertes e-mail quand un build ou une sauvegarde échoue.",
        "Chacun se connecte avec son propre compte et ne voit que ce que son rôle autorise.",
        "Sur le compte demo, ouvrez Votre compte depuis votre nom en haut, puis trouvez Clés SSH.",
        "Importer depuis GitHub prend les clés de votre profil GitHub, ou collez une clé publique, donnez-lui un nom et cliquez sur Ajouter la clé.",
        "La console montre l'empreinte, la date d'ajout et la dernière utilisation ; Retirer la désactive aussitôt.",
        "Dans l'onglet Shell de la branche, Accès SSH donne la commande à copier : un vrai shell dans le conteneur, depuis votre PC, avec odoo-shell, psql et les commandes Odoo prêtes.",
        "Dans l'onglet Collaborateurs, choisissez une personne, choisissez le rôle et ajoutez-la au projet.",
        "Admin fait tout : paramètres, sauvegardes, collaborateurs et Mettre en production.",
        "Tester travaille sur développement et staging, Developer seulement sur développement ; la production est interdite aux deux.",
        "Connectez-vous comme marco, un Developer : sur une branche de développement il peut reconstruire, ouvrir le shell et lire les journaux, mais Backup, Projet et Collaborateurs ont disparu.",
        "Sur staging et production il ne voit que Build et Log du build : les boutons interdits sont cachés, et l'API les refuse de toute façon.",
        "Quand quelque chose échoue et que personne ne regarde la console ? Dans Système, Notifications, Forgia vous écrit pour les builds échoués, les sauvegardes, les copies externes et les mises à jour d'Odoo.",
        "Cochez Envoyer les notifications par e-mail, saisissez les destinataires, choisissez la langue et quand écrire : production seulement, production et staging, ou toutes les branches.",
        "Puis le serveur SMTP et l'expéditeur : Enregistrer et envoyer un e-mail de test.",
        "La même alerte pour la même branche arrive au plus une fois toutes les six heures ; les builds échoués arrivent toujours.",
        "Clés SSH, rôles et alertes e-mail : toute l'équipe peut maintenant travailler sur Forgia, et vous savez quand quelque chose casse.",
        "Clés, rôles et alertes : toute l'équipe travaille ensemble, en sécurité.",
        "Forgia est open source et gratuit : le code est sur GitHub, sur Forgiash/Forgia, et le guide est sur forgiash.com."
    ],
    "es": [
        "En este episodio: trabajar en equipo. Claves SSH para cada colaborador, un rol por persona y avisos por correo cuando una build o una copia de seguridad falla.",
        "Cada uno entra con su propia cuenta y ve solo lo que su rol permite.",
        "En la cuenta demo, abre Tu cuenta desde tu nombre arriba y encuentra Claves SSH.",
        "Importar de GitHub toma las claves de tu perfil de GitHub, o pega una clave pública, dale un nombre y pulsa Añadir clave.",
        "La consola muestra la huella, cuándo se añadió y cuándo se usó por última vez; Quitar la desactiva al instante.",
        "En la pestaña Shell de la rama, Acceso SSH da el comando para copiar: una shell real en el contenedor, desde tu PC, con odoo-shell, psql y los comandos de Odoo listos.",
        "En la pestaña Colaboradores eliges una persona, eliges el rol y la añades al proyecto.",
        "Admin lo hace todo: ajustes, copias de seguridad, colaboradores y Pasar a producción.",
        "Tester trabaja en desarrollo y staging, Developer solo en desarrollo; producción está vetada para ambos.",
        "Entra como marco, un Developer: en una rama de desarrollo puede reconstruir, abrir la shell y leer los logs, pero Backup, Proyecto y Colaboradores ya no están.",
        "En staging y producción solo ve Build y Log de la build: los botones no permitidos se ocultan, y la API los rechaza igualmente.",
        "¿Cuando algo falla y nadie mira la consola? En Sistema, Notificaciones, Forgia te escribe por builds fallidas, copias de seguridad, copias externas y actualizaciones de Odoo fallidas.",
        "Marca Enviar las notificaciones por correo, escribe los destinatarios, elige el idioma y cuándo escribir: solo producción, producción y staging, o todas las ramas.",
        "Luego el servidor SMTP y el remitente: pulsa Guardar y enviar un correo de prueba.",
        "El mismo aviso para la misma rama llega como máximo una vez cada seis horas; las builds fallidas llegan siempre.",
        "Claves SSH, roles y avisos por correo: ahora todo el equipo puede trabajar en Forgia, y sabes cuándo algo se rompe.",
        "Claves, roles y avisos: todo el equipo trabaja junto, con seguridad.",
        "Forgia es open source y gratuito: el código está en GitHub, en Forgiash/Forgia, y la guía en forgiash.com."
    ]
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
    src = VIDEO_ROOT / "_work" / "ep20_base.srt"
    cues = parse_srt(src)
    assert len(cues) == 18, len(cues)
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
        (SITE_VIDEO / f"{BASE}.{lang}.vtt").write_text("\n".join(vtt_lines) + "\n", encoding="utf-8", newline="\n")
        print("written", lang, "srt + vtt")


if __name__ == "__main__":
    main()
