# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# Simple password-based authentication for the admin UI.
# A single ADMIN_PASSWORD env var is the only credential.
# On success, a signed session cookie is issued using itsdangerous.
# All protected routes call require_auth() to verify the cookie.

import hashlib
import hmac
import logging
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Cookie, Depends, HTTPException, Response
from itsdangerous import BadSignature, SignatureExpired, TimestampSigner
from pydantic import BaseModel

from backend.app.config import settings

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/auth", tags=["auth"])

_signer = TimestampSigner(settings.secret_key)
SESSION_COOKIE = "prm_session"


class LoginRequest(BaseModel):
    password: str


class LoginResponse(BaseModel):
    ok: bool


def _make_token() -> str:
    return _signer.sign("authenticated").decode()


def _verify_token(token: str) -> bool:
    try:
        _signer.unsign(token, max_age=settings.session_ttl_seconds)
        return True
    except (BadSignature, SignatureExpired):
        return False


async def require_auth(
    prm_session: str | None = Cookie(default=None),
) -> None:
    """FastAPI dependency: raises 401 if the session cookie is missing or invalid."""
    if prm_session is None or not _verify_token(prm_session):
        raise HTTPException(status_code=401, detail="Not authenticated")


@router.post("/login", response_model=LoginResponse)
async def login(body: LoginRequest, response: Response) -> LoginResponse:
    # Constant-time comparison to prevent timing attacks
    expected = settings.admin_password.encode()
    provided = body.password.encode()
    if not hmac.compare_digest(expected, provided):
        raise HTTPException(status_code=401, detail="Invalid password")

    token = _make_token()
    response.set_cookie(
        key=SESSION_COOKIE,
        value=token,
        httponly=True,
        samesite="lax",
        max_age=settings.session_ttl_seconds,
        # Secure should be True in production behind HTTPS; relax for local HTTP
        secure=not settings.is_development,
    )
    return LoginResponse(ok=True)


@router.post("/logout")
async def logout(response: Response) -> dict:
    response.delete_cookie(SESSION_COOKIE)
    return {"ok": True}


@router.get("/me")
async def me(_: None = Depends(require_auth)) -> dict:
    return {"authenticated": True}
