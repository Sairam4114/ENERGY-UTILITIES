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


def seed_default_plans() -> None:
    """Insert default electricity and natural gas plans if utility_plans is empty."""
    from decimal import Decimal
    from backend.models.plan import UtilityPlan

    db = SessionLocal()
    try:
        if db.query(UtilityPlan).count() > 0:
            return
        default_plans = [
            UtilityPlan(
                plan_code="ELEC-STD-12",
                plan_name="Standard Electricity Plan",
                utility_type="ELECTRICITY",
                description="Reliable fixed-rate residential and small-business grid power with 24/7 smart meter telemetry.",
                rate_amount=Decimal("0.1020"),
                rate_currency="USD",
                rate_unit="kWh",
                contract_duration_months=12,
                is_active=True,
            ),
            UtilityPlan(
                plan_code="ELEC-GREEN-24",
                plan_name="Clean Grid Solar & Wind 24",
                utility_type="ELECTRICITY",
                description="100% renewable-backed electricity supply with locked-in 24-month rate protection.",
                rate_amount=Decimal("0.1180"),
                rate_currency="USD",
                rate_unit="kWh",
                contract_duration_months=24,
                is_active=True,
            ),
            UtilityPlan(
                plan_code="ELEC-FLEX-00",
                plan_name="Flex Saver Electricity",
                utility_type="ELECTRICITY",
                description="Month-to-month flexible electricity plan with zero early-termination fees.",
                rate_amount=Decimal("0.1290"),
                rate_currency="USD",
                rate_unit="kWh",
                contract_duration_months=None,
                is_active=True,
            ),
            UtilityPlan(
                plan_code="GAS-STD-12",
                plan_name="Standard Natural Gas Plan",
                utility_type="NATURAL_GAS",
                description="Steady fixed-rate piped natural gas supply with automated pressure & safety monitoring.",
                rate_amount=Decimal("0.1020"),
                rate_currency="USD",
                rate_unit="CCF",
                contract_duration_months=12,
                is_active=True,
            ),
            UtilityPlan(
                plan_code="GAS-HOME-24",
                plan_name="Home Comfort Gas 24",
                utility_type="NATURAL_GAS",
                description="Two-year price-locked natural gas plan ideal for year-round heating and cooking.",
                rate_amount=Decimal("0.0950"),
                rate_currency="USD",
                rate_unit="CCF",
                contract_duration_months=24,
                is_active=True,
            ),
            UtilityPlan(
                plan_code="GAS-FLEX-00",
                plan_name="Flex Natural Gas Plan",
                utility_type="NATURAL_GAS",
                description="No-commitment monthly natural gas service with transparent per-CCF billing.",
                rate_amount=Decimal("0.1140"),
                rate_currency="USD",
                rate_unit="CCF",
                contract_duration_months=None,
                is_active=True,
            ),
        ]
        db.add_all(default_plans)
        db.commit()
        logger.info("Default utility plans seeded successfully.")
    finally:
        db.close()


def init_db() -> None:
    """Create MySQL database (if missing) and database tables if they do not exist."""
    from backend.models import plan, user  # noqa: F401 - register ORM models

    _ensure_mysql_database_exists()
    Base.metadata.create_all(bind=engine)
    seed_default_plans()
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
