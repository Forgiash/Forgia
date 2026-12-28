# SPDX-FileCopyrightText: 2026 Maurizio Girometti
# SPDX-License-Identifier: AGPL-3.0-only
"""Email alerts for whoever runs Forgia: failed builds, backups, off-site copies and Odoo updates,
sites that do not answer, a disk almost full, certificates about to expire (app/watch.py).

Odoo.sh tells project admins by email when something needs them; Forgia had nothing like it. Here a
Forgia Admin sets an SMTP server and the recipients in System > Notifications, chooses which events
send an email, and can send a test email. Messages are written in the language chosen there.

Sending never makes the operation fail: an alert that cannot leave is written in Forgia's log.
The same alert for the same branch is sent at most once every few hours (a scheduled backup that
keeps failing is retried every five minutes: one email is enough)."""
import asyncio
import logging
import re
import smtplib
import ssl
import time
from email.message import EmailMessage
from email.utils import formatdate, make_msgid

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, field_validator
from typing import Literal

from .auth import Actor, audit, require_admin
from .config import settings
from .db import SessionLocal
from .models import NotifySettings, utcnow

log = logging.getLogger("forgia")
router = APIRouter(prefix="/api/system/notify", dependencies=[Depends(require_admin)])

EMAIL_RE = re.compile(r"^[^@\s,;<>]+@[^@\s,;<>]+\.[^@\s,;<>]+$")
REPEAT_S = 6 * 3600          # same alert (event + target) at most once in this window; builds excepted
_last: dict[tuple, float] = {}
SENT: list[dict] = []        # fake runtime: what would have been sent (tests, demo)

STAGES = {"prod": ("produzione", "production", "producción", "production"),
          "staging": ("staging", "staging", "staging", "staging"),
          "dev": ("sviluppo", "development", "desarrollo", "développement")}
LANGS = ("it", "en", "es", "fr")

# subject, first line; {p} project, {b} branch, {s} stage, {k} backup kind, {v} Odoo version
TEXTS = {
    "build": (("[Forgia] Build fallita: {p} / {b} ({s})",
               "La build del branch {b} ({s}) del progetto {p} è fallita."),
              ("[Forgia] Build failed: {p} / {b} ({s})",
               "The build of branch {b} ({s}) in project {p} failed."),
              ("[Forgia] Build fallida: {p} / {b} ({s})",
               "La build del branch {b} ({s}) del proyecto {p} ha fallado."),
              ("[Forgia] Échec du build : {p} / {b} ({s})",
               "Le build de la branche {b} ({s}) du projet {p} a échoué.")),
    "backup": (("[Forgia] Backup non riuscito: {p} / {b}",
                "Il backup {k} del branch {b} del progetto {p} non è riuscito."),
               ("[Forgia] Backup failed: {p} / {b}",
                "The {k} backup of branch {b} in project {p} failed."),
               ("[Forgia] Copia de seguridad fallida: {p} / {b}",
                "La copia de seguridad {k} del branch {b} del proyecto {p} ha fallado."),
               ("[Forgia] Échec de la sauvegarde : {p} / {b}",
                "La sauvegarde {k} de la branche {b} du projet {p} a échoué.")),
    "offsite": (("[Forgia] Copia fuori sede non riuscita: {p} / {b}",
                 "Il backup del branch {b} del progetto {p} è stato fatto, ma la copia fuori sede non è riuscita."),
                ("[Forgia] Off-site copy failed: {p} / {b}",
                 "The backup of branch {b} in project {p} was made, but the off-site copy failed."),
                ("[Forgia] Copia externa fallida: {p} / {b}",
                 "La copia de seguridad del branch {b} del proyecto {p} se ha hecho, pero la copia externa ha fallado."),
                ("[Forgia] Échec de la copie externe : {p} / {b}",
                 "La sauvegarde de la branche {b} du projet {p} a été faite, mais la copie externe a échoué.")),
    "update": (("[Forgia] Aggiornamento di Odoo {v} non riuscito",
                "L'aggiornamento di Odoo {v} non è riuscito."),
               ("[Forgia] Odoo {v} update failed",
                "The Odoo {v} update failed."),
               ("[Forgia] Actualización de Odoo {v} fallida",
                "La actualización de Odoo {v} ha fallado."),
               ("[Forgia] Échec de la mise à jour d'Odoo {v}",
                "La mise à jour d'Odoo {v} a échoué.")),
    "test": (("[Forgia] Email di prova",
              "Questa è un'email di prova: le notifiche di Forgia arrivano a questo indirizzo."),
             ("[Forgia] Test email",
              "This is a test email: Forgia notifications reach this address."),
             ("[Forgia] Correo de prueba",
              "Este es un correo de prueba: las notificaciones de Forgia llegan a esta dirección."),
             ("[Forgia] E-mail de test",
              "Ceci est un e-mail de test : les notifications Forgia arrivent à cette adresse.")),
}
LABELS = {  # detail lines
    "reason": ("Motivo", "Reason", "Motivo", "Cause"),
    "commit": ("Commit", "Commit", "Commit", "Commit"),
    "open": ("Apri la console", "Open the console", "Abrir la consola", "Ouvrir la console"),
    "footer": ("Messaggio automatico di Forgia ({d}). Le notifiche si cambiano in Sistema › Notifiche.",
               "Automatic message from Forgia ({d}). Notifications are set in System › Notifications.",
               "Mensaje automático de Forgia ({d}). Las notificaciones se cambian en Sistema › Notificaciones.",
               "Message automatique de Forgia ({d}). Les notifications se règlent dans Système › Notifications."),
}
KINDS = {"manual": ("manuale", "manual", "manual", "manuelle"),
         "scheduled": ("pianificato", "scheduled", "programada", "planifiée"),
         "daily": ("giornaliero", "daily", "diaria", "quotidienne"),
         "pre-deploy": ("prima del deploy", "pre-deploy", "previa al despliegue", "avant déploiement"),
         "pre-rename": ("prima della rinomina", "pre-rename", "previa al cambio de nombre", "avant renommage")}


# sites, disk and certificates (app/watch.py). For each kind: subject for one, subject for {n}, first line;
# then the same when the problem is over
WATCH = {
    "site": ((("[Forgia] Sito non raggiungibile: {t}", "[Forgia] {n} siti non raggiungibili", "Non risponde:"),
              ("[Forgia] Site down: {t}", "[Forgia] {n} sites down", "Not answering:"),
              ("[Forgia] Sitio caído: {t}", "[Forgia] {n} sitios caídos", "No responde:"),
              ("[Forgia] Site injoignable : {t}", "[Forgia] {n} sites injoignables", "Ne répond pas :")),
             (("[Forgia] Sito di nuovo raggiungibile: {t}", "[Forgia] {n} siti di nuovo raggiungibili", "Risponde di nuovo:"),
              ("[Forgia] Site back up: {t}", "[Forgia] {n} sites back up", "Answering again:"),
              ("[Forgia] Sitio de nuevo accesible: {t}", "[Forgia] {n} sitios de nuevo accesibles", "Vuelve a responder:"),
              ("[Forgia] Site de nouveau joignable : {t}", "[Forgia] {n} sites de nouveau joignables", "Répond de nouveau :"))),
    "disk": ((("[Forgia] Disco quasi pieno: {pct}%", "[Forgia] Dischi quasi pieni", "Sul server sta finendo lo spazio:"),
              ("[Forgia] Disk almost full: {pct}%", "[Forgia] Disks almost full", "The server is running out of space:"),
              ("[Forgia] Disco casi lleno: {pct} %", "[Forgia] Discos casi llenos", "El servidor se está quedando sin espacio:"),
              ("[Forgia] Disque presque plein : {pct} %", "[Forgia] Disques presque pleins", "Le serveur manque d'espace :")),
             (("[Forgia] Spazio su disco di nuovo sufficiente", "[Forgia] Spazio su disco di nuovo sufficiente", "Il disco è tornato sotto la soglia."),
              ("[Forgia] Disk space back to normal", "[Forgia] Disk space back to normal", "The disk is below the threshold again."),
              ("[Forgia] Espacio en disco de nuevo suficiente", "[Forgia] Espacio en disco de nuevo suficiente", "El disco vuelve a estar por debajo del umbral."),
              ("[Forgia] Espace disque de nouveau suffisant", "[Forgia] Espace disque de nouveau suffisant", "Le disque est repassé sous le seuil."))),
    "cert": ((("[Forgia] Certificato in scadenza: {t}", "[Forgia] {n} certificati in scadenza", "Il rinnovo automatico del certificato HTTPS non sta funzionando:"),
              ("[Forgia] Certificate expiring: {t}", "[Forgia] {n} certificates expiring", "Automatic renewal of the HTTPS certificate is not working:"),
              ("[Forgia] Certificado a punto de caducar: {t}", "[Forgia] {n} certificados a punto de caducar", "La renovación automática del certificado HTTPS no está funcionando:"),
              ("[Forgia] Certificat bientôt expiré : {t}", "[Forgia] {n} certificats bientôt expirés", "Le renouvellement automatique du certificat HTTPS ne fonctionne pas :")),
             (("[Forgia] Certificato rinnovato: {t}", "[Forgia] {n} certificati rinnovati", "Certificato HTTPS rinnovato:"),
              ("[Forgia] Certificate renewed: {t}", "[Forgia] {n} certificates renewed", "HTTPS certificate renewed:"),
              ("[Forgia] Certificado renovado: {t}", "[Forgia] {n} certificados renovados", "Certificado HTTPS renovado:"),
              ("[Forgia] Certificat renouvelé : {t}", "[Forgia] {n} certificats renouvelés", "Certificat HTTPS renouvelé :"))),
    "nocert": ((("[Forgia] Certificato mancante: {t}", "[Forgia] {n} certificati mancanti", "Let's Encrypt non ha ancora rilasciato il certificato HTTPS, quindi il browser mostra un avviso di sicurezza. Controlla che il DNS punti a questo server e che la porta 80 sia aperta:"),
                ("[Forgia] Certificate missing: {t}", "[Forgia] {n} certificates missing", "Let's Encrypt has not issued the HTTPS certificate yet, so browsers show a security warning. Check that the DNS points to this server and that port 80 is open:"),
                ("[Forgia] Falta el certificado: {t}", "[Forgia] Faltan {n} certificados", "Let's Encrypt todavía no ha emitido el certificado HTTPS, así que el navegador muestra un aviso de seguridad. Comprueba que el DNS apunte a este servidor y que el puerto 80 esté abierto:"),
                ("[Forgia] Certificat manquant : {t}", "[Forgia] {n} certificats manquants", "Let's Encrypt n'a pas encore émis le certificat HTTPS, le navigateur affiche donc un avertissement de sécurité. Vérifiez que le DNS pointe vers ce serveur et que le port 80 est ouvert :")),
               (("[Forgia] Certificato rilasciato: {t}", "[Forgia] {n} certificati rilasciati", "Certificato HTTPS rilasciato:"),
                ("[Forgia] Certificate issued: {t}", "[Forgia] {n} certificates issued", "HTTPS certificate issued:"),
                ("[Forgia] Certificado emitido: {t}", "[Forgia] {n} certificados emitidos", "Certificado HTTPS emitido:"),
                ("[Forgia] Certificat émis : {t}", "[Forgia] {n} certificats émis", "Certificat HTTPS émis :"))),
}
WHY = {  # why a site is down; {d} detail
    "timeout": ("nessuna risposta entro {d} secondi", "no answer within {d} seconds", "sin respuesta en {d} segundos", "aucune réponse en {d} secondes"),
    "proxy": ("Traefik non risponde: controlla il suo container", "Traefik is not answering: check its container",
              "Traefik no responde: comprueba su contenedor", "Traefik ne répond pas : vérifiez son conteneur"),
    "stopped": ("il container di Odoo è fermo", "the Odoo container is stopped", "el contenedor de Odoo está parado", "le conteneur Odoo est arrêté"),
    "database": ("Odoo non trova il suo database: controlla PostgreSQL", "Odoo cannot find its database: check PostgreSQL",
                 "Odoo no encuentra su base de datos: comprueba PostgreSQL", "Odoo ne trouve pas sa base de données : vérifiez PostgreSQL"),
    "http": ("errore HTTP {d}", "HTTP error {d}", "error HTTP {d}", "erreur HTTP {d}"),
}
DETAIL = {
    "down": ("da {dur}", "for {dur}", "desde hace {dur}", "depuis {dur}"),
    "was": ("problema durato {dur}", "the problem lasted {dur}", "el problema duró {dur}", "le problème a duré {dur}"),
    "disk": ("{name}: pieno al {pct}%, restano {free} GB su {total}", "{name}: {pct}% full, {free} GB left of {total}",
             "{name}: lleno al {pct} %, quedan {free} GB de {total}", "{name} : plein à {pct} %, il reste {free} Go sur {total}"),
    "data": ("Disco dei dati di Forgia", "Forgia data disk", "Disco de datos de Forgia", "Disque des données de Forgia"),
    "docker": ("Disco di Docker", "Docker disk", "Disco de Docker", "Disque de Docker"),
    "clean": ("Per liberare spazio: Sistema › Pulizia.", "To free up space: System › Cleanup.",
              "Para liberar espacio: Sistema › Limpieza.", "Pour libérer de l'espace : Système › Nettoyage."),
    "until": ("scade il {until}", "expires on {until}", "caduca el {until}", "expire le {until}"),
    "expired": ("scaduto il {until}", "expired on {until}", "caducó el {until}", "expiré le {until}"),
}


def _duration(minutes: int, li: int) -> str:
    if minutes < 120:
        return f"{minutes} " + (("minuto", "minute", "minuto", "minute") if minutes == 1 else
                                ("minuti", "minutes", "minutos", "minutes"))[li]
    if minutes < 2880:
        return f"{minutes // 60} " + ("ore", "hours", "horas", "heures")[li]
    return f"{minutes // 1440} " + ("giorni", "days", "días", "jours")[li]


def console_url() -> str:
    scheme = "https" if settings.cert_resolver else "http"
    port = f":{settings.public_port}" if settings.public_port else ""
    return f"{scheme}://console.{settings.base_domain}{port}"


def _get(s) -> NotifySettings:
    row = s.get(NotifySettings, 1)
    if row is None:
        row = NotifySettings(id=1)
        s.add(row)
        s.flush()
    return row


def snapshot() -> dict | None:
    with SessionLocal() as s:
        row = s.get(NotifySettings, 1)
        if row is None:
            return None
        return {c.name: getattr(row, c.name) for c in row.__table__.columns}


def recipients(raw: str) -> list[str]:
    return [x.strip() for x in re.split(r"[,;\s]+", raw or "") if x.strip()]


def wanted(cfg: dict | None, event: str, stage: str = "") -> bool:
    if not cfg or not cfg.get("enabled") or not cfg.get("host") or not recipients(cfg.get("recipients", "")):
        return False
    if event == "build":
        scope = cfg.get("on_build") or "off"
        return {"prod": stage == "prod", "prod_staging": stage in ("prod", "staging"), "all": True}.get(scope, False)
    if event == "site":
        return stage in {"prod": ("prod",), "prod_staging": ("prod", "staging")}.get(cfg.get("on_site") or "off", ())
    return bool(cfg.get({"disk": "on_disk", "cert": "on_cert", "backup": "on_backup", "offsite": "on_offsite", "update": "on_update"}.get(event, ""), False))


def compose(cfg: dict, event: str, project: str = "", branch: str = "", stage: str = "", kind: str = "",
            version: str = "", reason: str = "", commit: str = "", link: str = "") -> tuple[str, str]:
    li = LANGS.index(cfg.get("lang") if cfg.get("lang") in LANGS else "it")
    subject, first = TEXTS[event][li]
    vals = {"p": project, "b": branch, "s": STAGES.get(stage, (stage,) * 4)[li],
            "k": KINDS.get(kind, (kind,) * 4)[li], "v": version}
    lines = [first.format(**vals), ""]
    if commit:
        lines.append(f"{LABELS['commit'][li]}: {commit}")
    if reason:
        lines.append(f"{LABELS['reason'][li]}: {reason}")
    lines += ["", f"{LABELS['open'][li]}: {link or console_url()}", "", "-- ",
              LABELS["footer"][li].format(d=settings.base_domain)]
    return subject.format(**vals), "\n".join(lines)


def compose_watch(cfg: dict, kind: str, rows: list[dict], over: bool = False) -> tuple[str, str]:
    """One email for every problem of the same kind (app/watch.py)."""
    li = LANGS.index(cfg.get("lang") if cfg.get("lang") in LANGS else "it")
    one, many, first = WATCH[kind][1 if over else 0][li]
    subject = (one if len(rows) == 1 else many).format(t=rows[0]["target"], n=len(rows), pct=rows[0].get("pct", ""))

    def say(key: str, **v) -> str:
        return DETAIL[key][li].format(**v)

    lines = [first, ""]
    for r in rows:
        dur = _duration(r["minutes"], li)
        if kind == "disk":
            gb = [f"{r[k] / 2**30:.1f}" for k in ("free", "total")]
            gb = [x if li == 1 else x.replace(".", ",") for x in gb]
            text = say(r["name"]) if over else say("disk", name=say(r["name"]), pct=r["pct"], free=gb[0], total=gb[1])
        elif kind == "site":
            text = f"{r['url']} ({r['project']} / {r['branch']}, {STAGES[r['stage']][li]})"
            if not over:
                text += ": " + WHY[r["why"]][li].format(d=r["detail"])
        else:
            text = f"https://{r['target']}"
            if kind == "cert" and not over:
                text += ": " + say("expired" if r["days"] < 0 else "until", until=r["until"])
        if over:
            text += ", " + say("was", dur=dur)
        elif kind != "cert":
            text += ", " + say("down", dur=dur)
        lines.append("- " + text)
    if kind == "disk" and not over:
        lines += ["", say("clean")]
    lines += ["", f"{LABELS['open'][li]}: {console_url()}/#/sys", "", "-- ", LABELS["footer"][li].format(d=settings.base_domain)]
    return subject, "\n".join(lines)


async def send_watch(cfg: dict, kind: str, rows: list[dict], over: bool = False) -> bool:
    """Never raises. Returns whether the email left."""
    try:
        subject, body = compose_watch(cfg, kind, rows, over)
        await asyncio.to_thread(_smtp_send, cfg, recipients(cfg["recipients"]), subject, body)
        return True
    except Exception as e:  # noqa: BLE001
        log.warning("notifica %s non inviata: %s", kind, e)
        return False


def _smtp_send(cfg: dict, to: list[str], subject: str, body: str) -> None:
    msg = EmailMessage()
    sender = cfg.get("sender") or cfg.get("username") or f"forgia@{settings.base_domain}"
    msg["From"], msg["To"], msg["Subject"] = sender, ", ".join(to), subject
    msg["Date"], msg["Message-ID"] = formatdate(localtime=True), make_msgid(domain=settings.base_domain)
    msg.set_content(body)
    if settings.runtime == "fake":
        SENT.append({"to": to, "subject": subject, "body": body})
        return
    host, port, sec = cfg["host"], int(cfg.get("port") or 587), cfg.get("security") or "starttls"
    ctx = ssl.create_default_context()
    if sec == "ssl":
        smtp = smtplib.SMTP_SSL(host, port, timeout=30, context=ctx)
    else:
        smtp = smtplib.SMTP(host, port, timeout=30)
    with smtp:
        smtp.ehlo()
        if sec == "starttls":
            smtp.starttls(context=ctx)
            smtp.ehlo()
        if cfg.get("username"):
            smtp.login(cfg["username"], cfg.get("password") or "")
        smtp.send_message(msg)


async def send(event: str, key: str = "", **ctx) -> bool:
    """Send one alert if it is enabled. Never raises. Returns whether an email left."""
    try:
        cfg = await asyncio.to_thread(snapshot)
        if not wanted(cfg, event, ctx.get("stage", "")):
            return False
        if event != "build":
            k = (event, key)
            if time.monotonic() - _last.get(k, -REPEAT_S) < REPEAT_S:
                return False
            _last[k] = time.monotonic()
        subject, body = compose(cfg, event, **ctx)
        await asyncio.to_thread(_smtp_send, cfg, recipients(cfg["recipients"]), subject, body)
        return True
    except Exception as e:  # noqa: BLE001 - an alert must never break what it reports on
        log.warning("notifica %s non inviata: %s", event, e)
        return False


def last_error(lines: list[str]) -> str:
    """The most telling line of a failed build or update, for the email."""
    for rx in (r"ERRORE: (.+)", r" (?:ERROR|CRITICAL) .*?: (.+)", r"(\w*(?:Error|Exception)\b:.+)"):
        for line in reversed(lines):
            m = re.search(rx, line)
            if m:
                return m.group(1).strip()[:300]
    return ""


# ---------- settings (System > Notifications, Forgia Admins) ----------
class NotifyIn(BaseModel):
    enabled: bool = False
    host: str = Field("", max_length=200)
    port: int = Field(587, ge=1, le=65535)
    security: Literal["starttls", "ssl", "none"] = "starttls"
    username: str = Field("", max_length=200)
    password: str | None = Field(None, max_length=300)   # None or empty: keep the stored one
    clear_password: bool = False
    sender: str = Field("", max_length=200)
    recipients: str = Field("", max_length=1000)
    lang: Literal["it", "en", "es", "fr"] = "it"
    on_build: Literal["off", "prod", "prod_staging", "all"] = "prod"
    on_backup: bool = True
    on_offsite: bool = True
    on_update: bool = True
    on_site: Literal["off", "prod", "prod_staging"] = "prod"
    on_disk: bool = True
    disk_pct: int = Field(90, ge=50, le=99)
    on_cert: bool = True

    @field_validator("host", "username", "sender")
    @classmethod
    def _strip(cls, v: str) -> str:
        return v.strip()

    @field_validator("recipients")
    @classmethod
    def _recipients(cls, v: str) -> str:
        found = recipients(v)
        bad = [x for x in found if not EMAIL_RE.match(x)]
        if bad:
            raise ValueError("indirizzo email non valido: " + bad[0][:80])
        return ", ".join(found)

    @field_validator("sender")
    @classmethod
    def _sender(cls, v: str) -> str:
        addr = re.search(r"<([^>]+)>", v).group(1) if "<" in v and ">" in v else v
        if v and not EMAIL_RE.match(addr.strip()):
            raise ValueError("indirizzo del mittente non valido")
        return v


def _out(row: NotifySettings | None) -> dict:
    d = {c.name: getattr(row, c.name) for c in NotifySettings.__table__.columns} if row else \
        {c.name: c.default.arg if c.default is not None and not callable(c.default.arg) else None
         for c in NotifySettings.__table__.columns}
    d["has_password"] = bool(d.pop("password", ""))
    d.pop("id", None)
    d["updated_at"] = d["updated_at"].isoformat() + "Z" if d.get("updated_at") else None
    d["console_url"] = console_url()
    from . import watch
    d["problems"] = watch.problems() if d["enabled"] else []
    return d


@router.get("")
def get_settings():
    with SessionLocal() as s:
        return _out(s.get(NotifySettings, 1))


@router.put("")
def put_settings(data: NotifyIn, actor: Actor = Depends(require_admin)):
    if data.enabled and not data.host:
        raise HTTPException(400, "serve il server SMTP")
    if data.enabled and not recipients(data.recipients):
        raise HTTPException(400, "serve almeno un destinatario")
    with SessionLocal() as s:
        row = _get(s)
        for k, v in data.model_dump(exclude={"password", "clear_password"}).items():
            setattr(row, k, v)
        if data.clear_password:
            row.password = ""
        elif data.password:
            row.password = data.password
        row.updated_at = utcnow()
        s.commit()
        out = _out(row)
    audit(actor, "notify.update", "", f"enabled={data.enabled}, host={data.host}, to={data.recipients}"[:500])
    return out


@router.post("/test")
async def test_email(actor: Actor = Depends(require_admin)):
    cfg = await asyncio.to_thread(snapshot)
    if not cfg or not cfg.get("host"):
        raise HTTPException(400, "serve il server SMTP")
    to = recipients(cfg.get("recipients", ""))
    if not to:
        raise HTTPException(400, "serve almeno un destinatario")
    subject, body = compose(cfg, "test")
    try:
        await asyncio.to_thread(_smtp_send, cfg, to, subject, body)
    except Exception as e:  # noqa: BLE001 - shown to the Admin as it is
        audit(actor, "notify.test", "", f"non riuscita: {e}"[:500])
        return {"ok": False, "message": f"invio non riuscito: {str(e)[:300]}"}
    audit(actor, "notify.test", "", ", ".join(to)[:500])
    return {"ok": True, "message": "email di prova inviata"}
