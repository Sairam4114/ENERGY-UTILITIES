"""Business logic for Utility Plans and User Plan Subscriptions."""

import calendar
import logging
from datetime import date
from typing import List, Optional

from fastapi import HTTPException, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from backend.models.plan import UserPlanSubscription, UtilityPlan
from backend.schemas.plan_schema import SubscribedPlanItem, UtilityTypeEnum

logger = logging.getLogger(__name__)


def _add_months(source_date: date, months: int) -> date:
    """Add calendar months to a date, clamping day to month end."""
    total_months = (source_date.month - 1) + months
    year = source_date.year + total_months // 12
    month = total_months % 12 + 1
    last_day = calendar.monthrange(year, month)[1]
    return date(year, month, min(source_date.day, last_day))


def _to_subscribed_item(sub: UserPlanSubscription, plan: UtilityPlan) -> SubscribedPlanItem:
    """Map ORM subscription + plan objects into response schema."""
    return SubscribedPlanItem(
        subscription_id=sub.id,
        plan_id=plan.id,
        plan_code=plan.plan_code,
        plan_name=plan.plan_name,
        utility_type=UtilityTypeEnum(plan.utility_type),
        description=plan.description,
        rate_amount=float(plan.rate_amount),
        rate_currency=plan.rate_currency,
        rate_unit=plan.rate_unit,
        contract_duration_months=plan.contract_duration_months,
        status=sub.status,
        start_date=sub.start_date,
        end_date=sub.end_date,
    )


def get_active_plans(
    db: Session, utility_type: Optional[UtilityTypeEnum] = None
) -> List[UtilityPlan]:
    """Retrieve all active utility plans, optionally filtered by utility_type."""
    query = db.query(UtilityPlan).filter(UtilityPlan.is_active.is_(True))
    if utility_type is not None:
        query = query.filter(UtilityPlan.utility_type == utility_type.value)
    return query.order_by(UtilityPlan.utility_type.asc(), UtilityPlan.id.asc()).all()


def get_plan_by_id(db: Session, plan_id: int) -> UtilityPlan:
    """Retrieve an active utility plan by ID and validate availability."""
    plan = db.query(UtilityPlan).filter(UtilityPlan.id == plan_id).first()
    if plan is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Utility plan with ID {plan_id} was not found.",
        )
    if not plan.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Selected utility plan is currently inactive and unavailable.",
        )
    return plan


def get_user_active_plans(db: Session, user_id: str) -> List[SubscribedPlanItem]:
    """Retrieve all ACTIVE utility plan subscriptions for the authenticated user."""
    rows = (
        db.query(UserPlanSubscription, UtilityPlan)
        .join(UtilityPlan, UserPlanSubscription.utility_plan_id == UtilityPlan.id)
        .filter(
            UserPlanSubscription.user_id == user_id,
            UserPlanSubscription.status == "ACTIVE",
        )
        .order_by(UtilityPlan.utility_type.asc(), UserPlanSubscription.id.asc())
        .all()
    )
    return [_to_subscribed_item(sub, plan) for sub, plan in rows]


def subscribe_user_to_plans(
    db: Session, user_id: str, plan_ids: List[int]
) -> List[SubscribedPlanItem]:
    """Subscribe an authenticated user to one or more utility plans atomically."""
    plans = db.query(UtilityPlan).filter(UtilityPlan.id.in_(plan_ids)).all()
    plans_by_id = {p.id: p for p in plans}

    missing_ids = [pid for pid in plan_ids if pid not in plans_by_id]
    if missing_ids:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Invalid utility plan ID(s): {missing_ids}.",
        )

    ordered_plans = [plans_by_id[pid] for pid in plan_ids]

    for plan in ordered_plans:
        if not plan.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Plan '{plan.plan_name}' is inactive and cannot be subscribed to.",
            )

    seen_categories: set[str] = set()
    for plan in ordered_plans:
        if plan.utility_type in seen_categories:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    f"You can select at most one {plan.utility_type.replace('_', ' ').title()} "
                    "plan at a time."
                ),
            )
        seen_categories.add(plan.utility_type)

    try:
        existing_query = (
            db.query(UserPlanSubscription, UtilityPlan)
            .join(UtilityPlan, UserPlanSubscription.utility_plan_id == UtilityPlan.id)
            .filter(
                UserPlanSubscription.user_id == user_id,
                UserPlanSubscription.status == "ACTIVE",
            )
        )
        if db.bind is not None and db.bind.dialect.name == "mysql":
            existing_query = existing_query.with_for_update()

        existing_active = existing_query.all()
        active_categories = {plan.utility_type for _, plan in existing_active}

        for plan in ordered_plans:
            if plan.utility_type in active_categories:
                label = plan.utility_type.replace("_", " ").title()
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"You already have an active {label} plan subscription.",
                )

        today = date.today()
        created_subs: List[tuple[UserPlanSubscription, UtilityPlan]] = []

        for plan in ordered_plans:
            end_dt = (
                _add_months(today, plan.contract_duration_months)
                if plan.contract_duration_months
                else None
            )
            sub = UserPlanSubscription(
                user_id=user_id,
                utility_plan_id=plan.id,
                status="ACTIVE",
                start_date=today,
                end_date=end_dt,
            )
            db.add(sub)
            created_subs.append((sub, plan))

        db.commit()
        for sub, _ in created_subs:
            db.refresh(sub)

        logger.info(
            "User %s subscribed to plan_ids=%s",
            user_id,
            [p.id for p in ordered_plans],
        )
        return [_to_subscribed_item(sub, plan) for sub, plan in created_subs]

    except HTTPException:
        db.rollback()
        raise
    except SQLAlchemyError as exc:
        db.rollback()
        logger.error(
            "Database error during plan subscription for user_id=%s: %s",
            user_id,
            type(exc).__name__,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to complete plan subscription. Please try again later.",
        ) from exc
