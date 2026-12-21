# SPDX-FileCopyrightText: 2026 Maurizio Girometti
# SPDX-License-Identifier: AGPL-3.0-only
"""Database tool (Adminer or pgAdmin, chosen at install time) behind Forgia's own login.

The tool runs as its own container on the "forgia" network with no published port. Traefik routes
https://console.<domain>/db/ to it only after asking /api/dbadmin/check (forwardAuth): that check
wants the short-lived cookie the console sets with /api/dbadmin/session, which needs an Admin.
Postgres itself stays unreachable from outside.

Both tools log in as settings.db_user, a Postgres role that install-vps.sh creates with the password
chosen at install time and that acts as the owner of Odoo's databases (ALTER ROLE ... SET role).
pgAdmin finds the server already configured and reads that password from a pgpass file, so it opens
without asking anything; Adminer shows its login with server and user filled in."""
import hashlib
import hmac
import time

from fastapi import APIRouter, Depends, Request, Response
from fastapi.responses import PlainTextResponse

from .auth import Actor, audit, require_admin
from .config import settings

router = APIRouter(prefix="/api/dbadmin")
COOKIE = "forgia_db"
PATH = "/db"
TTL = 8 * 3600
TOOLS = {"adminer": "Adminer", "pgadmin": "pgAdmin"}


def tool() -> str:
    return settings.db_tool if settings.db_tool in TOOLS else "adminer"


def credentials() -> tuple[str, str]:
    """The Postgres user and password of the database tool: the dedicated role when the installer set
    its password, otherwise Odoo's own user (installations made before the choice existed)."""
    if settings.db_password:
        return settings.db_user, settings.db_password
    return settings.pg_user, settings.pg_password


def _sign(exp: int) -> str:
    return hmac.new(settings.api_token.encode(), f"dbadmin:{exp}".encode(), hashlib.sha256).hexdigest()


def _valid(value: str | None) -> bool:
    try:
        exp, sig = (value or "").split(".", 1)
        return int(exp) > time.time() and hmac.compare_digest(sig, _sign(int(exp)))
    except ValueError:
        return False


@router.post("/session")
def open_session(request: Request, response: Response, actor: Actor = Depends(require_admin)):
    """Sets the cookie that opens /db/ for a few hours, and says how to log into the tool."""
    exp = int(time.time()) + TTL
    https = request.headers.get("x-forwarded-proto", request.url.scheme) == "https"
    response.set_cookie(COOKIE, f"{exp}.{_sign(exp)}", max_age=TTL, path=PATH, httponly=True,
                        secure=https, samesite="strict")
    name = tool()
    user, password = credentials()
    audit(actor, "system.dbadmin", TOOLS[name])
    # pgAdmin is already connected (pgpass file) only with the dedicated role written by the installer
    pgadmin = name == "pgadmin"
    url = f"{PATH}/" if pgadmin else f"{PATH}/?pgsql={settings.pg_container}&username={user}"
    return {"tool": name, "name": TOOLS[name], "url": url, "server": settings.pg_container, "user": user,
            "password": password, "ask_password": not (pgadmin and settings.db_password),
            "custom_password": bool(settings.db_password), "expires_in": TTL}


@router.get("/check", include_in_schema=False)
def check(request: Request):
    """Called by Traefik before every request to /db/: the browser's cookies come along."""
    if _valid(request.cookies.get(COOKIE)):
        return PlainTextResponse("ok")
    # plain page shown by the browser outside the console: all four languages
    return PlainTextResponse("Accesso negato: apri il database dalla console di Forgia (Sistema > Apri database).\n"
                             "Access denied: open the database from the Forgia console (System > Open database).\n"
                             "Acceso denegado: abre la base de datos desde la consola de Forgia (Sistema > Abrir base de datos).\n"
                             "Accès refusé : ouvrez la base de données depuis la console Forgia (Système > Ouvrir la base de données).",
                             status_code=401)
