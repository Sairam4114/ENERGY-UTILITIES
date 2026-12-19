"""Password hashing (Argon2) and JWT token management (PyJWT)."""

from datetime import datetime, timedelta, timezone
from typing import Any, Dict

import jwt
from jwt import ExpiredSignatureError, InvalidTokenError
from pwdlib import PasswordHash

from backend.config import get_settings

settings = get_settings()

# Argon2id password hasher via pwdlib recommended configuration
_password_hasher = PasswordHash.recommended()


class TokenError(Exception):
    """Raised when JWT validation fails."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


def hash_password(plain_password: str) -> str:
    """Hash a plain-text password using Argon2."""
    return _password_hasher.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain-text password against an Argon2 hash."""
    return _password_hasher.verify(plain_password, hashed_password)


def create_access_token(user_id: int, extra_claims: Dict[str, Any] | None = None) -> str:
    """Generate a signed JWT access token with sub, iat, and exp claims."""
    now = datetime.now(timezone.utc)
    expire = now + timedelta(minutes=settings.jwt_access_token_expire_minutes)

    payload: Dict[str, Any] = {
        "sub": str(user_id),
        "iat": int(now.timestamp()),
        "exp": int(expire.timestamp()),
        "type": "access",
    }
    if extra_claims:
        payload.update(extra_claims)

    return jwt.encode(
        payload,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )


def decode_access_token(token: str) -> Dict[str, Any]:
    """Decode and validate a JWT access token."""
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
            options={"require": ["sub", "iat", "exp"]},
        )
        if payload.get("type") != "access":
            raise TokenError("Invalid token type.")
        return payload
    except ExpiredSignatureError as exc:
        raise TokenError("Authentication token has expired. Please sign in again.") from exc
    except InvalidTokenError as exc:
        raise TokenError("Invalid authentication token.") from exc
