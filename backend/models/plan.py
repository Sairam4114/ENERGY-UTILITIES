"""Utility Plans and User Plan Subscriptions SQLAlchemy ORM models."""

from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy import (
    BigInteger,
    Boolean,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database import Base

PKBigInt = BigInteger().with_variant(Integer, "sqlite")


class UtilityPlan(Base):
    """Represents an Electricity or Natural Gas utility plan offered by OG UTILITIES."""

    __tablename__ = "utility_plans"

    id: Mapped[int] = mapped_column(PKBigInt, primary_key=True, autoincrement=True)
    plan_code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    plan_name: Mapped[str] = mapped_column(String(150), nullable=False)
    utility_type: Mapped[str] = mapped_column(
        Enum("ELECTRICITY", "NATURAL_GAS", name="utility_type_enum"),
        nullable=False,
        index=True,
    )
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    rate_amount: Mapped[Decimal] = mapped_column(Numeric(12, 4), nullable=False)
    rate_currency: Mapped[str] = mapped_column(String(3), nullable=False, default="USD")
    rate_unit: Mapped[str] = mapped_column(String(20), nullable=False)
    contract_duration_months: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True
    )
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    def __repr__(self) -> str:
        return f"<UtilityPlan id={self.id} code={self.plan_code!r} type={self.utility_type!r}>"


class UserPlanSubscription(Base):
    """Represents a user's subscription to a specific utility plan."""

    __tablename__ = "user_plan_subscriptions"
    __table_args__ = (Index("idx_user_status", "user_id", "status"),)

    id: Mapped[int] = mapped_column(PKBigInt, primary_key=True, autoincrement=True)
    user_id: Mapped[str] = mapped_column(
        String(20), ForeignKey("users.user_id"), nullable=False, index=True
    )
    utility_plan_id: Mapped[int] = mapped_column(
        PKBigInt, ForeignKey("utility_plans.id"), nullable=False, index=True
    )
    status: Mapped[str] = mapped_column(
        Enum("ACTIVE", "CANCELLED", "EXPIRED", name="subscription_status_enum"),
        nullable=False,
        default="ACTIVE",
    )
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    opted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    cancelled_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    plan: Mapped["UtilityPlan"] = relationship("UtilityPlan", lazy="joined")

    def __repr__(self) -> str:
        return (
            f"<UserPlanSubscription id={self.id} user_id={self.user_id!r} "
            f"plan_id={self.utility_plan_id} status={self.status!r}>"
        )
