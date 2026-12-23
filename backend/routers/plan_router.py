"""FastAPI routes for Utility Plans and User Subscriptions."""

from typing import Annotated, Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from backend.core.dependencies import get_current_user
from backend.database import get_db
from backend.models.user import User
from backend.schemas.plan_schema import (
    MyPlansResponse,
    PlanDetailResponse,
    PlanListResponse,
    SubscribePlansRequest,
    SubscribePlansResponse,
    UtilityPlanData,
    UtilityTypeEnum,
)
from backend.services.plan_service import (
    get_active_plans,
    get_plan_by_id,
    get_user_active_plans,
    subscribe_user_to_plans,
)

router = APIRouter(prefix="/api", tags=["Utility Plans"])


@router.get(
    "/plans",
    response_model=PlanListResponse,
    status_code=status.HTTP_200_OK,
    summary="Retrieve available active utility plans",
)
def list_plans(
    db: Annotated[Session, Depends(get_db)],
    utility_type: Optional[UtilityTypeEnum] = Query(
        default=None,
        description="Optional filter: ELECTRICITY or NATURAL_GAS",
    ),
) -> PlanListResponse:
    """Return all active utility plans, optionally filtered by utility_type."""
    plans = get_active_plans(db=db, utility_type=utility_type)
    return PlanListResponse(
        success=True,
        plans=[UtilityPlanData.model_validate(p) for p in plans],
    )


@router.get(
    "/plans/{plan_id}",
    response_model=PlanDetailResponse,
    status_code=status.HTTP_200_OK,
    summary="Retrieve individual utility plan details",
)
def retrieve_plan(
    plan_id: int,
    db: Annotated[Session, Depends(get_db)],
) -> PlanDetailResponse:
    """Retrieve a single active utility plan by ID."""
    plan = get_plan_by_id(db=db, plan_id=plan_id)
    return PlanDetailResponse(
        success=True,
        plan=UtilityPlanData.model_validate(plan),
    )


@router.get(
    "/my-plans",
    response_model=MyPlansResponse,
    status_code=status.HTTP_200_OK,
    summary="Retrieve logged-in user's active utility plans",
)
def list_my_plans(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> MyPlansResponse:
    """Return all ACTIVE subscriptions for the authenticated user."""
    plans = get_user_active_plans(db=db, user_id=current_user.user_id)
    return MyPlansResponse(
        success=True,
        has_plans=len(plans) > 0,
        plans=plans,
    )


@router.post(
    "/my-plans",
    response_model=SubscribePlansResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Subscribe authenticated user to selected utility plans",
)
def subscribe_my_plans(
    payload: SubscribePlansRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> SubscribePlansResponse:
    """Create ACTIVE plan subscriptions for the authenticated user in a transaction."""
    subscribed = subscribe_user_to_plans(
        db=db,
        user_id=current_user.user_id,
        plan_ids=payload.plan_ids,
    )
    return SubscribePlansResponse(
        success=True,
        message="Successfully subscribed to selected utility plan(s).",
        plans=subscribed,
    )
