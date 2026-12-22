#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Multilingual subtitles for Episode 13 (IT / EN / FR / ES): SRT (YouTube) + VTT (website)."""
from __future__ import annotations

import re
from pathlib import Path

VIDEO_ROOT = Path(__file__).resolve().parent.parent
EP = VIDEO_ROOT / "ep13-custom-domains-https"
SITE_VIDEO = Path(r"C:\Users\mauri\Documents\Progetto predefinito\forgia-site\assets\video")
BASE = "ep13-custom-domains-https"

T = {
    "en": [
        "In this episode: custom domains and HTTPS, on Forgia.",
        "We'll add a domain to a branch, configure its DNS records, get a Let's Encrypt certificate and check the HTTPS redirect and the most common problems.",
        "In the Branch tab of production, the Custom domains box makes the instance answer on your own addresses: one per line, without https or a path.",
        "In your DNS provider create a CNAME record to the branch address, or an A record to the server's IP; the bare domain usually needs the A record.",
        "Press Save domains, then Check DNS: here www points here, shop points to another server, and erp is not in the DNS yet.",
        "Fix the records at your DNS provider: a domain pointing to another server has the wrong A or CNAME record; one not in the DNS yet needs time, from a few minutes to a few hours.",
        "Leave only the domain that points here, save again and check: now it is green, and the HTTPS certificate comes from Let's Encrypt by itself a few minutes later.",
        "Remember that Let's Encrypt always calls port 80: if another program uses it, forward public port 80 to Forgia, or no certificate can be issued.",
        "With Let's Encrypt there is nothing to install on your computers: certificates are issued and renewed automatically; the Certificate tab only matters with the private authority.",
        "To verify HTTPS and the redirect, use curl: a request on HTTP answers 301 Moved Permanently to the HTTPS address.",
        "On HTTPS the page answers 200 OK, and the certificate is issued by Let's Encrypt for this domain.",
        "Traefik renews it before it expires; if the browser still shows a warning, check DNS and port 80 first.",
        "In the next episode: Forgia on a NAS or with Docker Compose.",
        "Forgia is open source and free: the code is on GitHub at Forgiash/Forgia, and the guide is at forgiash.com.",
    ],
    "it": [
        "In questo episodio: domini personalizzati e HTTPS, su Forgia.",
        "Aggiungiamo un dominio a un branch, configuriamo i suoi record DNS, otteniamo un certificato Let's Encrypt e controlliamo il redirect HTTPS e i problemi più comuni.",
        "Nella scheda Branch della produzione, il riquadro Domini personalizzati fa rispondere l'istanza anche sui tuoi indirizzi: uno per riga, senza https e senza percorso.",
        "Nel provider DNS crea un record CNAME verso l'indirizzo del branch, oppure un record A verso l'IP del server; il dominio nudo di solito richiede il record A.",
        "Premi Salva domini, poi Verifica DNS: qui www punta qui, shop punta a un altro server ed erp non è ancora nel DNS.",
        "Correggi i record nel provider DNS: un dominio che punta a un altro server ha il record A o CNAME sbagliato; uno non ancora nel DNS ha bisogno di tempo, da qualche minuto a qualche ora.",
        "Lascia solo il dominio che punta qui, salva e verifica di nuovo: ora è verde, e il certificato HTTPS arriva da Let's Encrypt da solo qualche minuto dopo.",
        "Ricorda che Let's Encrypt chiama sempre la porta 80: se un altro programma la usa, inoltra la porta 80 pubblica verso Forgia, altrimenti nessun certificato può essere emesso.",
        "Con Let's Encrypt non c'è niente da installare sui tuoi computer: i certificati vengono emessi e rinnovati automaticamente; la scheda Certificato conta solo con l'autorità privata.",
        "Per verificare HTTPS e il redirect usa curl: una richiesta su HTTP risponde 301 Moved Permanently verso l'indirizzo HTTPS.",
        "Su HTTPS la pagina risponde 200 OK e il certificato è emesso da Let's Encrypt per questo dominio.",
        "Traefik lo rinnova prima della scadenza; se il browser mostra ancora un avviso, controlla prima DNS e porta 80.",
        "Nel prossimo episodio: Forgia su un NAS o con Docker Compose.",
        "Forgia è open source e gratuito: il codice è su GitHub, su Forgiash/Forgia, e la guida è su forgiash.com.",
    ],
    "fr": [
        "Dans cet épisode : domaines personnalisés et HTTPS, sur Forgia.",
        "Nous ajoutons un domaine à une branche, configurons ses enregistrements DNS, obtenons un certificat Let's Encrypt et vérifions la redirection HTTPS et les problèmes les plus courants.",
        "Dans l'onglet Branch de la production, le champ Domaines personnalisés fait répondre l'instance aussi sur vos propres adresses : une par ligne, sans https ni chemin.",
        "Chez votre fournisseur DNS, créez un enregistrement CNAME vers l'adresse de la branche, ou un enregistrement A vers l'IP du serveur ; le domaine nu demande en général l'enregistrement A.",
        "Cliquez sur Enregistrer les domaines, puis Vérifier le DNS : ici www pointe ici, shop pointe vers un autre serveur et erp n'est pas encore dans le DNS.",
        "Corrigez les enregistrements chez votre fournisseur DNS : un domaine qui pointe vers un autre serveur a un mauvais enregistrement A ou CNAME ; un domaine absent du DNS a besoin de temps, de quelques minutes à quelques heures.",
        "Ne gardez que le domaine qui pointe ici, enregistrez et vérifiez à nouveau : il est vert, et le certificat HTTPS arrive tout seul de Let's Encrypt quelques minutes plus tard.",
        "Rappelez-vous que Let's Encrypt appelle toujours le port 80 : si un autre programme l'utilise, redirigez le port 80 public vers Forgia, sinon aucun certificat ne peut être émis.",
        "Avec Let's Encrypt, rien à installer sur vos ordinateurs : les certificats sont émis et renouvelés automatiquement ; l'onglet Certificat ne compte qu'avec l'autorité privée.",
        "Pour vérifier HTTPS et la redirection, utilisez curl : une requête en HTTP répond 301 Moved Permanently vers l'adresse HTTPS.",
        "En HTTPS, la page répond 200 OK et le certificat est émis par Let's Encrypt pour ce domaine.",
        "Traefik le renouvelle avant l'expiration ; si le navigateur affiche encore un avertissement, vérifiez d'abord le DNS et le port 80.",
        "Dans le prochain épisode : Forgia sur un NAS ou avec Docker Compose.",
        "Forgia est open source et gratuit : le code est sur GitHub, sur Forgiash/Forgia, et le guide est sur forgiash.com.",
    ],
    "es": [
        "En este episodio: dominios personalizados y HTTPS, en Forgia.",
        "Añadimos un dominio a una rama, configuramos sus registros DNS, obtenemos un certificado Let's Encrypt y comprobamos la redirección HTTPS y los problemas más comunes.",
        "En la pestaña Branch de la producción, el cuadro Dominios personalizados hace que la instancia responda también en tus direcciones: una por línea, sin https ni ruta.",
        "En tu proveedor DNS crea un registro CNAME hacia la dirección de la rama, o un registro A hacia la IP del servidor; el dominio desnudo suele necesitar el registro A.",
        "Pulsa Guardar dominios y después Comprobar DNS: aquí www apunta aquí, shop apunta a otro servidor y erp aún no está en el DNS.",
        "Corrige los registros en tu proveedor DNS: un dominio que apunta a otro servidor tiene el registro A o CNAME incorrecto; uno que aún no está en el DNS necesita tiempo, de unos minutos a unas horas.",
        "Deja solo el dominio que apunta aquí, guarda y comprueba de nuevo: ahora está en verde, y el certificado HTTPS llega solo de Let's Encrypt unos minutos después.",
        "Recuerda que Let's Encrypt siempre llama al puerto 80: si otro programa lo usa, reenvía el puerto 80 público a Forgia, o no se podrá emitir ningún certificado.",
        "Con Let's Encrypt no hay nada que instalar en tus equipos: los certificados se emiten y renuevan automáticamente; la pestaña Certificado solo importa con la autoridad privada.",
        "Para verificar HTTPS y la redirección usa curl: una petición por HTTP responde 301 Moved Permanently hacia la dirección HTTPS.",
        "En HTTPS la página responde 200 OK y el certificado está emitido por Let's Encrypt para este dominio.",
        "Traefik lo renueva antes de que caduque; si el navegador sigue mostrando un aviso, comprueba primero el DNS y el puerto 80.",
        "En el próximo episodio: Forgia en un NAS o con Docker Compose.",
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
    src = VIDEO_ROOT / "_work" / "ep13_base.srt"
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
