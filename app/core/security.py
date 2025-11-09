from __future__ import annotations

import datetime as dt
from typing import Any, Dict, Optional

import jwt
from passlib.context import CryptContext

from app.core.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class TokenPair(Dict[str, str]):
    access_token: str
    refresh_token: str


def _now() -> dt.datetime:
    return dt.datetime.utcnow()


def create_access_token(subject: str, extra: Optional[Dict[str, Any]] = None) -> str:
    expires_delta = dt.timedelta(minutes=settings.access_token_ttl_minutes)
    return _encode_token(subject, expires_delta, extra, token_type="access")


def create_refresh_token(subject: str, extra: Optional[Dict[str, Any]] = None) -> str:
    expires_delta = dt.timedelta(days=settings.refresh_token_ttl_days)
    return _encode_token(subject, expires_delta, extra, token_type="refresh")


def _encode_token(
    subject: str, expires_delta: dt.timedelta, extra: Optional[Dict[str, Any]], token_type: str
) -> str:
    now = _now()
    payload: Dict[str, Any] = {
        "sub": subject,
        "iat": now,
        "exp": now + expires_delta,
        "type": token_type,
    }
    if extra:
        payload.update(extra)
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)
