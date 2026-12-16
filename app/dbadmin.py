"""Database browser (Adminer) behind Forgia's own login.

Adminer runs as its own container on the "forgia" network with no published port. Traefik routes
https://console.<domain>/db/ to it only after asking /api/dbadmin/check (forwardAuth): that check
wants the short-lived cookie the console sets with /api/dbadmin/session, which needs an Admin.
Postgres itself stays unreachable from outside."""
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
    """Sets the cookie that opens /db/ for a few hours, and says how to log into Adminer."""
    exp = int(time.time()) + TTL
    https = request.headers.get("x-forwarded-proto", request.url.scheme) == "https"
    response.set_cookie(COOKIE, f"{exp}.{_sign(exp)}", max_age=TTL, path=PATH, httponly=True,
                        secure=https, samesite="strict")
    audit(actor, "system.dbadmin", "Adminer")
    return {"url": f"{PATH}/?pgsql={settings.pg_container}&username={settings.pg_user}",
            "server": settings.pg_container, "user": settings.pg_user, "password": settings.pg_password,
            "expires_in": TTL}


@router.get("/check", include_in_schema=False)
def check(request: Request):
    """Called by Traefik before every request to /db/: the browser's cookies come along."""
    if _valid(request.cookies.get(COOKIE)):
        return PlainTextResponse("ok")
    return PlainTextResponse("Accesso negato: apri il database dalla console di Forgia (Sistema > Apri database).",
                             status_code=401)
