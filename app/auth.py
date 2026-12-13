import secrets

from fastapi import Depends, HTTPException, WebSocket, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from .config import settings

_bearer = HTTPBearer(auto_error=False)


def _valid(token: str | None) -> bool:
    return bool(token) and secrets.compare_digest(token, settings.api_token)


def require_token(cred: HTTPAuthorizationCredentials | None = Depends(_bearer)) -> None:
    if not cred or not _valid(cred.credentials):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "token mancante o non valido",
                            headers={"WWW-Authenticate": "Bearer"})


async def ws_authorized(ws: WebSocket) -> bool:
    """Browsers cannot set headers on websockets: the token comes as ?token=..."""
    if _valid(ws.query_params.get("token")):
        return True
    await ws.close(code=4401)
    return False
