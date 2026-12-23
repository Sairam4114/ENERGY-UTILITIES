"""Authentication and user registration business logic."""

import logging
import re
import secrets

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from backend.core.security import create_access_token, hash_password, verify_password
from backend.models.user import User
from backend.schemas.auth_schema import LoginRequest, RegisterRequest

logger = logging.getLogger(__name__)

MOBILE_PATTERN = re.compile(r"^[6-9]\d{9}$")


def generate_unique_user_id(db: Session) -> str:
    """Generate a unique user_id in the format OG-XXXXXX (6-digit random number)."""
    for _ in range(20):
        candidate = f"OG-{secrets.randbelow(900000) + 100000}"
        exists = db.query(User.user_id).filter(User.user_id == candidate).first()
        if exists is None:
            return candidate
    raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="Unable to allocate a unique user ID. Please try again.",
    )


def register_user(db: Session, payload: RegisterRequest) -> User:
    """Register a new OG UTILITIES user after checking uniqueness constraints."""
    existing_email = db.query(User).filter(User.email == payload.email).first()
    if existing_email is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email address is already registered.",
        )

    existing_mobile = (
        db.query(User).filter(User.mobile_number == payload.mobile_number).first()
    )
    if existing_mobile is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Mobile number is already registered.",
        )

    new_user = User(
        user_id=generate_unique_user_id(db),
        full_name=payload.full_name,
        email=payload.email,
        mobile_number=payload.mobile_number,
        password_hash=hash_password(payload.password),
        is_active=True,
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        logger.info("New user registered successfully: user_id=%s", new_user.user_id)
        return new_user
    except IntegrityError as exc:
        db.rollback()
        logger.warning("Duplicate registration constraint triggered: %s", type(exc).__name__)
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email address or mobile number is already registered.",
        ) from exc
    except SQLAlchemyError as exc:
        db.rollback()
        logger.error("Database error during registration: %s", type(exc).__name__)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to complete registration right now. Please try again later.",
        ) from exc


def authenticate_user(db: Session, payload: LoginRequest) -> tuple[str, User]:
    """Authenticate a user by email or mobile number and return (jwt_token, user)."""
    identifier = payload.username.strip()

    try:
        if MOBILE_PATTERN.match(identifier):
            user = db.query(User).filter(User.mobile_number == identifier).first()
        else:
            user = db.query(User).filter(User.email == identifier.lower()).first()
    except SQLAlchemyError as exc:
        logger.error("Database error during login lookup: %s", type(exc).__name__)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Authentication service is temporarily unavailable.",
        ) from exc

    if user is None or not verify_password(payload.password, user.password_hash):
        logger.warning("Failed login attempt for identifier.")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email/mobile number or password.",
        )

    if not user.is_active:
        logger.warning("Inactive account login attempt: user_id=%s", user.user_id)
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your account is inactive. Please contact OG UTILITIES support.",
        )

    access_token = create_access_token(user_id=user.user_id)
    token_preview = (
        f"{access_token[:12]}...{access_token[-8:]}"
        if len(access_token) > 20
        else "***"
    )
    logger.info(
        "User authenticated successfully: user_id=%s | jwt=%s",
        user.user_id,
        token_preview,
    )
    return access_token, user
