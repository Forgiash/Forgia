"""Open a branch's Odoo already signed in as its administrator, like "Connect" on Odoo.sh.

A collaborator has a Forgia account but usually no Odoo account in the client's database. The Open
button therefore does not just link to the Odoo login page:

1. the console asks POST /api/branches/{id}/connect. Forgia checks the caller's role with the same
   rules as rebuild, logs and shell (Admin everything, Tester development + staging, Developer
   development only), then runs `odoo shell` inside the branch container: it writes a new Odoo web
   session for the database's administrator (base.user_admin, or the first active Settings user
   when that one is archived) into Odoo's own session store and prints its id;
2. Forgia keeps that id behind a random one-time ticket valid for one minute, writes the action in
   the activity log and answers with https://<instance>/__forgia/connect?t=<ticket>;
3. Traefik sends /__forgia/connect on every instance host to forgia-api (router forgia-connect in the
   compose files). The ticket is spent, the host must be the branch's own, and Forgia answers with
   the session_id cookie for that host and a redirect to /web: the browser is in Odoo as admin.

"Open as" (Connect as on Odoo.sh): GET /api/branches/{id}/odoo-users lists the active users of the
database (internal first, then portal), and POST .../connect with {"login": ...} writes the session for
that user instead of the administrator. The login reaches `odoo shell` as an environment variable.

Public demo link (development and staging only): a project Admin turns it on in the branch tab
(GET/PUT /api/branches/{id}/public) and chooses the Odoo user visitors become and an expiry. The link
https://<instance>/__forgia/connect/demo/<token> needs no Forgia account: every visit writes a new Odoo
session for that user, like Open, and goes to /web. It stops working when it expires, when it is turned
off or renewed ("New link"), and on production branches. Each opening is in the activity log.

Nothing is installed in Odoo and no password is read or changed: the session is the same kind Odoo
writes after a normal login, and it ends with Odoo's own logout."""
import asyncio
import html
import secrets
from datetime import timedelta
import shlex
import time
from urllib.parse import urlsplit

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, PlainTextResponse, RedirectResponse
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import names, odoo
from .auth import Actor, audit, current_actor, need
from .config import settings
from .db import get_session
from .models import Branch, utcnow
from .runtime import get_runtime

router = APIRouter(prefix="/api")
public = APIRouter()

PATH = "/__forgia/connect"
TICKET_TTL = 60                  # seconds between the click and the browser reaching the instance
COOKIE_MAX_AGE = 7 * 24 * 3600   # Odoo's own session lifetime
_tickets: dict[str, tuple[str, str, float]] = {}   # ticket -> (Odoo session id, host, expiry)

# Runs in `odoo shell` (stdin): `env` is a superuser environment on the branch database.
# FORGIA_AS (environment, never pasted into the script) asks for one user by login, like
# "Connect as" on Odoo.sh; empty means the administrator.
SESSION_SCRIPT = r'''
import os
from odoo import http
U = env['res.users'].sudo()
wanted = os.environ.get('FORGIA_AS', '')
if wanted:
    user = U.search([('login', '=', wanted), ('active', '=', True)], limit=1)
else:
    user = env.ref('base.user_admin', raise_if_not_found=False)
    if not user or not user.active:
        user = next((u for u in U.search([('share', '=', False)], order='id', limit=200) if u._is_system()), None)
if not user:
    print('FORGIA_ERROR=' + ('nouser' if wanted else 'noadmin'))
else:
    store = http.root.session_store
    sess = store.new()
    sess.update(http.get_default_session())
    sess.update({'db': env.cr.dbname, 'login': user.login, 'uid': user.id,
                 'context': dict(env['res.users'].with_user(user).context_get()),
                 'session_token': user.with_user(user)._compute_session_token(sess.sid)})
    store.save(sess)
    print('FORGIA_SID=' + sess.sid)
    print('FORGIA_LOGIN=' + user.login)
'''


# Active users of the database for the "Open as" list: internal users first, then portal ones.
USERS_SCRIPT = r'''
import json
U = env['res.users'].sudo().with_context(active_test=True)
for u in U.search([], order='share, name', limit=LIMIT):
    print('FORGIA_USER=' + json.dumps({'login': u.login, 'name': u.name or u.login, 'portal': bool(u.share),
                                        'admin': bool(not u.share and u._is_system())}))
'''
USERS_LIMIT = 300


def shell_cmd(p, b, script: str = SESSION_SCRIPT) -> str:
    args = ["odoo", "shell", *odoo.base_args(p, b), "--no-http", "--log-level=error"]
    return " ".join(shlex.quote(a) for a in args) + " <<'FORGIA_EOF'\n" + script + "\nFORGIA_EOF\n"


def parse_users(out: str) -> list[dict]:
    import json
    users = []
    for line in out.splitlines():
        key, sep, val = line.strip().partition("=")
        if sep and key == "FORGIA_USER":
            try:
                u = json.loads(val)
            except ValueError:
                continue
            if isinstance(u, dict) and isinstance(u.get("login"), str):
                users.append({"login": u["login"][:200], "name": str(u.get("name") or u["login"])[:200],
                              "portal": bool(u.get("portal")), "admin": bool(u.get("admin"))})
    return users


def parse(out: str) -> dict[str, str]:
    found = {}
    for line in out.splitlines():
        key, sep, val = line.strip().partition("=")
        if sep and key in ("FORGIA_SID", "FORGIA_LOGIN", "FORGIA_ERROR"):
            found[key] = val.strip()
    return found


def _sweep(now: float) -> None:
    for t in [t for t, (_, _, exp) in _tickets.items() if exp < now]:
        _tickets.pop(t, None)


def issue_ticket(sid: str, host: str) -> str:
    now = time.time()
    _sweep(now)
    t = secrets.token_urlsafe(32)
    _tickets[t] = (sid, host.lower(), now + TICKET_TTL)
    return t


def spend_ticket(t: str, host: str) -> str | None:
    """The Odoo session id behind a ticket, once only, and only on the host it was made for."""
    entry = _tickets.pop(t or "", None)
    if entry is None:
        return None
    sid, want, exp = entry
    if exp < time.time() or host.lower() != want:
        return None
    return sid


class ConnectIn(BaseModel):
    login: str = Field("", max_length=200)   # empty: the database administrator


def _branch(s: Session, bid: int, actor: Actor) -> Branch:
    b = s.get(Branch, bid)
    if b is None:
        raise HTTPException(404, "branch non trovato")
    need(actor, b.project, b.stage)
    if get_runtime().status(names.container(b.project.name, b.name)) != "running":
        raise HTTPException(409, "l'istanza Odoo non è in esecuzione")
    return b


@router.get("/branches/{bid}/odoo-users")
async def odoo_users(bid: int, actor: Actor = Depends(current_actor), s: Session = Depends(get_session)):
    """Active users of the branch's database, to open Odoo as one of them (Connect as on Odoo.sh)."""
    b = _branch(s, bid, actor)
    p = b.project
    env = {"PGHOST": settings.pg_container, "PGUSER": settings.pg_user, "PGPASSWORD": settings.pg_password}
    script = USERS_SCRIPT.replace("LIMIT", str(USERS_LIMIT))
    code, out = await asyncio.to_thread(get_runtime().exec, names.container(p.name, b.name), shell_cmd(p, b, script), env)
    users = parse_users(out)
    if code != 0 and not users:
        raise HTTPException(502, "elenco degli utenti di Odoo non disponibile: " + (out.strip().splitlines() or ["?"])[-1][:200])
    return {"users": users, "truncated": len(users) >= USERS_LIMIT}


@router.post("/branches/{bid}/connect")
async def connect(bid: int, data: ConnectIn | None = None, actor: Actor = Depends(current_actor),
                  s: Session = Depends(get_session)):
    want = (data.login if data else "").strip()
    b = s.get(Branch, bid)
    if b is None:
        raise HTTPException(404, "branch non trovato")
    p = b.project
    need(actor, p, b.stage)
    rt = get_runtime()
    cname = names.container(p.name, b.name)
    if rt.status(cname) != "running":
        raise HTTPException(409, "l'istanza Odoo non è in esecuzione")
    env = {"PGHOST": settings.pg_container, "PGUSER": settings.pg_user, "PGPASSWORD": settings.pg_password}
    if want:
        env["FORGIA_AS"] = want
    code, out = await asyncio.to_thread(rt.exec, cname, shell_cmd(p, b), env)
    got = parse(out)
    if got.get("FORGIA_ERROR") == "noadmin":
        raise HTTPException(409, "nel database non c'è un utente amministratore attivo")
    if got.get("FORGIA_ERROR") == "nouser":
        raise HTTPException(404, "nel database non c'è un utente attivo con questo login")
    if not got.get("FORGIA_SID"):
        raise HTTPException(502, ("accesso come utente non riuscito: " if want else "accesso come amministratore non riuscito: ") + (out.strip().splitlines() or ["?"])[-1][:200])
    base = names.url(p.name, b.name, b.stage)
    host = urlsplit(base).hostname or ""
    ticket = issue_ticket(got["FORGIA_SID"], host)
    audit(actor, "branch.connect", f"{p.name}/{b.name}", f"Odoo: {got.get('FORGIA_LOGIN', '')}")
    return {"url": f"{base}{PATH}?t={ticket}", "login": got.get("FORGIA_LOGIN", ""), "expires_in": TICKET_TTL}


DENIED = ("Link scaduto o già usato: premi di nuovo Apri nella console di Forgia.\n"
          "Link expired or already used: press Open again in the Forgia console.\n"
          "Enlace caducado o ya usado: pulsa de nuevo Abrir en la consola de Forgia.\n"
          "Lien expiré ou déjà utilisé : cliquez à nouveau sur Ouvrir dans la console Forgia.")


@public.get(PATH, include_in_schema=False)
def land(request: Request, t: str = ""):
    """Reached on the instance's own host (Traefik router forgia-connect): sets Odoo's cookie there."""
    host = (request.headers.get("x-forwarded-host") or request.headers.get("host") or "").split(",")[0].strip()
    host = host.rsplit(":", 1)[0] if host.count(":") == 1 else host
    sid = spend_ticket(t, host)
    nocache = {"Cache-Control": "no-store", "Referrer-Policy": "no-referrer"}
    if sid is None:
        return PlainTextResponse(DENIED, status_code=403, headers=nocache)
    https = request.headers.get("x-forwarded-proto", request.url.scheme) == "https"
    resp = RedirectResponse("/web", status_code=303, headers=nocache)
    resp.set_cookie("session_id", sid, max_age=COOKIE_MAX_AGE, path="/", httponly=True, secure=https, samesite="lax")
    return resp


# ---------- public demo link for clients ----------
DEMO = PATH + "/demo"
DEMO_RATE = (20, 600)                  # at most 20 openings in 10 minutes for each branch
DEMO_COOKIE = 24 * 3600
_opens: dict[int, list[float]] = {}


class PublicIn(BaseModel):
    enabled: bool
    login: str = Field("", max_length=200)      # Odoo user visitors become ("" = the administrator)
    days: int = Field(30, ge=0, le=365)         # 0 = no expiry
    new_link: bool = False                      # a new token: the old link stops working


def _public_out(b: Branch) -> dict:
    on = bool(b.public_token) and b.stage != "prod"
    until = b.public_until
    expired = bool(on and until and until < utcnow())
    url = f"{names.url(b.project.name, b.name, b.stage)}{DEMO}/{b.public_token}" if on else ""
    return {"enabled": on, "url": url, "login": b.public_login or "",
            "until": until.isoformat() + "Z" if until else None, "expired": expired, "stage": b.stage}


def _admin_branch(s: Session, bid: int, actor: Actor) -> Branch:
    b = s.get(Branch, bid)
    if b is None:
        raise HTTPException(404, "branch non trovato")
    need(actor, b.project, admin=True)
    return b


@router.get("/branches/{bid}/public")
def public_get(bid: int, actor: Actor = Depends(current_actor), s: Session = Depends(get_session)):
    return _public_out(_admin_branch(s, bid, actor))


@router.put("/branches/{bid}/public")
def public_set(bid: int, data: PublicIn, actor: Actor = Depends(current_actor), s: Session = Depends(get_session)):
    """Turn the branch's public link on or off (project Admins). Production is never public."""
    b = _admin_branch(s, bid, actor)
    if data.enabled and b.stage == "prod":
        raise HTTPException(409, "il link pubblico non è disponibile per la produzione: usa un branch di staging o di sviluppo")
    if data.enabled:
        if data.new_link or not b.public_token:
            b.public_token = secrets.token_urlsafe(24)
        b.public_login = data.login.strip()
        b.public_until = utcnow() + timedelta(days=data.days) if data.days else None
        detail = (f"attivo, Odoo: {b.public_login or 'admin'}, " +
                  (f"fino al {b.public_until:%Y-%m-%d}" if b.public_until else "senza scadenza") +
                  (", nuovo link" if data.new_link else ""))
    else:
        b.public_token, b.public_login, b.public_until = "", "", None
        detail = "disattivato"
    s.commit()
    _opens.pop(b.id, None)
    audit(actor, "branch.public", f"{b.project.name}/{b.name}", detail)
    return _public_out(b)


PUBLIC_MSG = {
    "denied": ("Link non valido o scaduto: chiedi un nuovo link a chi te l'ha mandato.",
               "This link is not valid or has expired: ask whoever sent it for a new one.",
               "Enlace no válido o caducado: pide uno nuevo a quien te lo envió.",
               "Lien non valide ou expiré : demandez-en un nouveau à la personne qui vous l'a envoyé."),
    "stopped": ("La demo è ferma in questo momento: riprova tra qualche minuto.",
                "The demo is not running right now: try again in a few minutes.",
                "La demo está detenida en este momento: inténtalo de nuevo en unos minutos.",
                "La démo est arrêtée pour le moment : réessayez dans quelques minutes."),
    "busy": ("Troppe aperture in poco tempo: riprova tra qualche minuto.",
             "Too many openings in a short time: try again in a few minutes.",
             "Demasiadas aperturas en poco tiempo: inténtalo de nuevo en unos minutos.",
             "Trop d'ouvertures en peu de temps : réessayez dans quelques minutes."),
    "failed": ("Non è stato possibile aprire la demo: riprova tra qualche minuto.",
               "The demo could not be opened: try again in a few minutes.",
               "No se ha podido abrir la demo: inténtalo de nuevo en unos minutos.",
               "Impossible d'ouvrir la démo : réessayez dans quelques minutes."),
}
_LANGS = ("it", "en", "es", "fr")


def _page(kind: str, status: int, accept_lang: str = "") -> HTMLResponse:
    """A small page for visitors in the browser's language first, then the other three."""
    first = next((i for i, l in enumerate(_LANGS) if accept_lang.lower().strip().startswith(l)), 1)
    order = [first] + [i for i in range(4) if i != first]
    lines = "".join(f'<p lang="{_LANGS[i]}"{"" if i == first else " class=o"}>{html.escape(PUBLIC_MSG[kind][i])}</p>'
                    for i in order)
    body = ('<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
            '<meta name="robots" content="noindex"><title>Odoo</title><style>body{font-family:system-ui,sans-serif;'
            'max-width:34rem;margin:15vh auto;padding:0 1.2rem;color:#222}p{font-size:1.05rem;line-height:1.5}'
            '.o{color:#777;font-size:.9rem}</style></head><body>' + lines + '</body></html>')
    return HTMLResponse(body, status_code=status, headers={"Cache-Control": "no-store", "Referrer-Policy": "no-referrer",
                                                           "X-Robots-Tag": "noindex"})


def _host_of(request: Request) -> str:
    host = (request.headers.get("x-forwarded-host") or request.headers.get("host") or "").split(",")[0].strip()
    return host.rsplit(":", 1)[0] if host.count(":") == 1 else host


def _rate_ok(bid: int, now: float) -> bool:
    n, window = DEMO_RATE
    seen = [t for t in _opens.get(bid, []) if t > now - window]
    if len(seen) >= n:
        _opens[bid] = seen
        return False
    seen.append(now)
    _opens[bid] = seen
    return True


@public.get(DEMO + "/{token}", include_in_schema=False)
async def demo(token: str, request: Request, s: Session = Depends(get_session)):
    """The client's link: no Forgia account, Odoo opens signed in as the chosen user."""
    lang = request.headers.get("accept-language", "")
    b = s.scalar(select(Branch).where(Branch.public_token == token)) if len(token) >= 20 else None
    if b is None or b.stage == "prod" or (b.public_until and b.public_until < utcnow()):
        return _page("denied", 403, lang)
    p = b.project
    base = names.url(p.name, b.name, b.stage)
    if _host_of(request).lower() != (urlsplit(base).hostname or "").lower():
        return _page("denied", 403, lang)
    rt = get_runtime()
    cname = names.container(p.name, b.name)
    if rt.status(cname) != "running":
        return _page("stopped", 503, lang)
    if not _rate_ok(b.id, time.time()):
        return _page("busy", 429, lang)
    env = {"PGHOST": settings.pg_container, "PGUSER": settings.pg_user, "PGPASSWORD": settings.pg_password}
    if b.public_login:
        env["FORGIA_AS"] = b.public_login
    code, out = await asyncio.to_thread(rt.exec, cname, shell_cmd(p, b), env)
    got = parse(out)
    ip = (request.headers.get("x-forwarded-for", "").split(",")[0].strip()
          or (request.client.host if request.client else ""))
    if not got.get("FORGIA_SID"):
        audit(None, "branch.public_open", f"{p.name}/{b.name}", "non riuscito: " + (got.get("FORGIA_ERROR") or "errore"), ip)
        return _page("failed", 502, lang)
    audit(None, "branch.public_open", f"{p.name}/{b.name}", f"Odoo: {got.get('FORGIA_LOGIN', '')}", ip)
    https = request.headers.get("x-forwarded-proto", request.url.scheme) == "https"
    resp = RedirectResponse("/web", status_code=303, headers={"Cache-Control": "no-store", "Referrer-Policy": "no-referrer"})
    # the visitor's browser keeps the session one day at most, and never past the link's expiry
    left = int((b.public_until - utcnow()).total_seconds()) if b.public_until else DEMO_COOKIE
    resp.set_cookie("session_id", got["FORGIA_SID"], max_age=max(60, min(DEMO_COOKIE, left)), path="/", httponly=True,
                    secure=https, samesite="lax")
    return resp
