from datetime import UTC, datetime, timedelta
from uuid import uuid4

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
from fastapi import HTTPException

from app.core.config import settings

hasher = PasswordHasher()


def verify(encoded: str, password: str) -> bool:
    try:
        return hasher.verify(encoded, password)
    except VerificationError:
        return False


def token(uid: int, kind: str) -> str:
    now = datetime.now(UTC)
    lifetime = (
        timedelta(minutes=settings.access_token_expire_minutes)
        if kind == "access"
        else timedelta(days=7)
    )
    return jwt.encode(
        {
            "sub": str(uid),
            "type": kind,
            "iat": now,
            "exp": now + lifetime,
            "jti": uuid4().hex,
        },
        settings.app_secret_key,
        algorithm="HS256",
    )


def decode(value: str, kind: str) -> int:
    try:
        data = jwt.decode(
            value,
            settings.app_secret_key,
            algorithms=["HS256"],
            options={"require": ["exp", "sub", "type"]},
        )
        if data["type"] == kind:
            return int(data["sub"])
    except (jwt.InvalidTokenError, ValueError):
        pass
    raise HTTPException(
        401, "Invalid or expired token", headers={"WWW-Authenticate": "Bearer"}
    )
