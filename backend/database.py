"""SQLAlchemy database engine and session management for MySQL."""

import logging
import re
from typing import Generator

from sqlalchemy import create_engine, text
from sqlalchemy.engine.url import make_url
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from backend.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

engine_kwargs = {
    "pool_pre_ping": True,
    "pool_recycle": 3600,
    "echo": False,
}

# Apply MySQL connection pooling parameters when using MySQL driver
if settings.database_url.startswith("mysql"):
    engine_kwargs.update({"pool_size": 10, "max_overflow": 20})

engine = create_engine(settings.database_url, **engine_kwargs)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    """Base declarative class for all SQLAlchemy ORM models."""


def get_db() -> Generator[Session, None, None]:
    """Yield a database session and ensure it is closed after the request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _ensure_mysql_database_exists() -> None:
    """Create the target MySQL database if it does not exist yet."""
    if not settings.database_url.startswith("mysql"):
        return

    import pymysql

    parsed_url = make_url(settings.database_url)
    db_name = parsed_url.database
    if not db_name or not re.match(r"^[A-Za-z0-9_]+$", db_name):
        return

    conn = pymysql.connect(
        host=parsed_url.host or "localhost",
        port=parsed_url.port or 3306,
        user=parsed_url.username or "root",
        password=parsed_url.password or "",
        autocommit=True,
    )
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{db_name}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
    finally:
        conn.close()


def init_db() -> None:
    """Create MySQL database (if missing) and database tables if they do not exist."""
    from backend.models import user  # noqa: F401 - register ORM models

    _ensure_mysql_database_exists()
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables verified/created successfully.")


def check_db_connection() -> bool:
    """Verify database connectivity without exposing credentials."""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception as exc:
        logger.error("Database connectivity check failed: %s", type(exc).__name__)
        return False
