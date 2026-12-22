#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Multilingual subtitles for Episode 15 (IT / EN / FR / ES): SRT (YouTube) + VTT (website)."""
from __future__ import annotations

import re
from pathlib import Path

VIDEO_ROOT = Path(__file__).resolve().parent.parent
EP = VIDEO_ROOT / "ep15-advanced-backups"
SITE_VIDEO = Path(r"C:\Users\mauri\Documents\Progetto predefinito\forgia-site\assets\video")
BASE = "ep15-advanced-backups"

T = {
    "en": [
        "In this episode: advanced backups, off-site copies, retention and a restore test, on Forgia.",
        "We'll configure automatic backups, add an SFTP NAS and an S3 bucket, run a backup and restore it into staging.",
        "In the Project tab, Automatic backups sets the frequency: every 6 or 12 hours, every day, or every Sunday, with the time and how many days to keep automatic backups.",
        "Manual backups are never deleted, and every production deploy always takes a backup first.",
        "Under Copies off the VPS, add destinations: a NAS over SFTP with address, user and password, or S3 storage with endpoint, bucket and keys.",
        "Test each destination before saving; every backup goes to all active destinations, and if one does not answer the others still get the copy.",
        "Now Back up production now: the bar shows the database, the attachments, then the copy off the VPS, destination by destination.",
        "The new manual backup appears in the list, copied off the VPS to both destinations; an older one shows when only some destinations received it.",
        "Retention deletes automatic backups older than the configured days, on the external destinations too; manual backups stay.",
        "To test a restore without touching production, select another branch, like staging, and open its Backup tab.",
        "Next to a backup, press Restore here and confirm: Forgia replaces database and files of staging, then updates the modules and restarts it.",
        "Outside production the restored database is neutralized: no emails, scheduled actions or payments; the build log shows the result.",
        "A backup you never restored is only a hypothesis: schedule it, copy it off-site, and try a restore now and then.",
        "Forgia is open source and free: the code is on GitHub at Forgiash/Forgia, and the guide is at forgiash.com.",
    ],
    "it": [
        "In questo episodio: backup avanzati, copie fuori sede, retention e una prova di ripristino, su Forgia.",
        "Configuriamo i backup automatici, aggiungiamo un NAS via SFTP e un bucket S3, eseguiamo un backup e lo ripristiniamo su staging.",
        "Nella scheda Project, Backup automatici imposta la frequenza: ogni 6 o 12 ore, ogni giorno o ogni domenica, con l'orario e per quanti giorni conservare i backup automatici.",
        "I backup manuali non vengono mai cancellati, e ogni deploy in produzione fa sempre prima un backup.",
        "In Copie fuori dalla VPS aggiungi destinazioni: un NAS via SFTP con indirizzo, utente e password, oppure uno storage S3 con endpoint, bucket e chiavi.",
        "Prova ogni destinazione prima di salvare; ogni backup va a tutte le destinazioni attive, e se una non risponde le altre ricevono comunque la copia.",
        "Premi Backup della produzione ora: la barra mostra il database, gli allegati, poi la copia fuori dalla VPS, destinazione per destinazione.",
        "Il nuovo backup manuale compare nell'elenco, copiato fuori dalla VPS su entrambe le destinazioni; uno più vecchio mostra quando solo alcune destinazioni l'hanno ricevuto.",
        "La retention elimina i backup automatici più vecchi dei giorni configurati, anche sulle destinazioni esterne; i manuali restano.",
        "Per provare un ripristino senza toccare la produzione, seleziona un altro branch, come staging, e apri la sua scheda Backup.",
        "Accanto a un backup, premi Ripristina qui e conferma: Forgia sostituisce database e file di staging, poi aggiorna i moduli e lo riavvia.",
        "Fuori dalla produzione il database ripristinato viene neutralizzato: niente email, azioni pianificate o pagamenti; il log della build mostra il risultato.",
        "Un backup che non hai mai ripristinato è solo un'ipotesi: pianificalo, copialo fuori sede e prova ogni tanto un ripristino.",
        "Forgia è open source e gratuito: il codice è su GitHub, su Forgiash/Forgia, e la guida è su forgiash.com.",
    ],
    "fr": [
        "Dans cet épisode : sauvegardes avancées, copies hors site, rétention et un test de restauration, sur Forgia.",
        "Nous configurons les sauvegardes automatiques, ajoutons un NAS via SFTP et un bucket S3, lançons une sauvegarde et la restaurons dans staging.",
        "Dans l'onglet Project, Sauvegardes automatiques règle la fréquence : toutes les 6 ou 12 heures, tous les jours ou tous les dimanches, avec l'heure et le nombre de jours de conservation.",
        "Les sauvegardes manuelles ne sont jamais supprimées, et chaque déploiement en production fait toujours une sauvegarde d'abord.",
        "Dans Copies hors du VPS, ajoutez des destinations : un NAS via SFTP avec adresse, utilisateur et mot de passe, ou un stockage S3 avec endpoint, bucket et clés.",
        "Testez chaque destination avant d'enregistrer ; chaque sauvegarde va vers toutes les destinations actives, et si l'une ne répond pas, les autres reçoivent quand même la copie.",
        "Appuyez sur Sauvegarder la production maintenant : la barre montre la base de données, les pièces jointes, puis la copie hors du VPS, destination par destination.",
        "La nouvelle sauvegarde manuelle apparaît dans la liste, copiée hors du VPS vers les deux destinations ; une plus ancienne indique quand seules certaines destinations l'ont reçue.",
        "La rétention supprime les sauvegardes automatiques plus anciennes que les jours configurés, aussi sur les destinations externes ; les manuelles restent.",
        "Pour tester une restauration sans toucher la production, sélectionnez une autre branche, comme staging, et ouvrez son onglet Backup.",
        "À côté d'une sauvegarde, cliquez sur Restaurer ici et confirmez : Forgia remplace la base de données et les fichiers de staging, puis met à jour les modules et le redémarre.",
        "Hors production, la base restaurée est neutralisée : pas d'e-mails, d'actions planifiées ni de paiements ; le journal du build montre le résultat.",
        "Une sauvegarde que vous n'avez jamais restaurée n'est qu'une hypothèse : planifiez-la, copiez-la hors site et testez une restauration de temps en temps.",
        "Forgia est open source et gratuit : le code est sur GitHub, sur Forgiash/Forgia, et le guide est sur forgiash.com.",
    ],
    "es": [
        "En este episodio: copias de seguridad avanzadas, copias fuera de la VPS, retención y una prueba de restauración, en Forgia.",
        "Configuramos las copias automáticas, añadimos un NAS por SFTP y un bucket S3, hacemos una copia y la restauramos en staging.",
        "En la pestaña Project, Copias de seguridad automáticas fija la frecuencia: cada 6 o 12 horas, cada día o cada domingo, con la hora y cuántos días conservar las copias automáticas.",
        "Las copias manuales nunca se borran, y cada despliegue en producción hace siempre una copia antes.",
        "En Copias fuera de la VPS añade destinos: un NAS por SFTP con dirección, usuario y contraseña, o un almacenamiento S3 con endpoint, bucket y claves.",
        "Prueba cada destino antes de guardar; cada copia va a todos los destinos activos, y si uno no responde los demás reciben igualmente la copia.",
        "Pulsa Hacer copia de producción ahora: la barra muestra la base de datos, los adjuntos y después la copia fuera de la VPS, destino por destino.",
        "La nueva copia manual aparece en la lista, copiada fuera de la VPS a los dos destinos; una más antigua muestra cuándo solo algunos destinos la recibieron.",
        "La retención elimina las copias automáticas más antiguas que los días configurados, también en los destinos externos; las manuales se quedan.",
        "Para probar una restauración sin tocar la producción, selecciona otra rama, como staging, y abre su pestaña Backup.",
        "Junto a una copia, pulsa Restaurar aquí y confirma: Forgia sustituye la base de datos y los archivos de staging, actualiza los módulos y lo reinicia.",
        "Fuera de producción la base restaurada se neutraliza: sin correos, acciones programadas ni pagos; el log de la build muestra el resultado.",
        "Una copia que nunca has restaurado es solo una hipótesis: planifícala, cópiala fuera de la VPS y prueba una restauración de vez en cuando.",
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
    src = VIDEO_ROOT / "_work" / "ep15_base.srt"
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
