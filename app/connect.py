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

Nothing is installed in Odoo and no password is read or changed: the session is the same kind Odoo
writes after a normal login, and it ends with Odoo's own logout."""
import asyncio
import secrets
import shlex
import time
from urllib.parse import urlsplit

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import PlainTextResponse, RedirectResponse
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from . import names, odoo
from .auth import Actor, audit, current_actor, need
from .config import settings
from .db import get_session
from .models import Branch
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
