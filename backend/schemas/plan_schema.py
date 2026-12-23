"""Pydantic schemas for Utility Plans and User Subscriptions."""

from datetime import date
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator


class UtilityTypeEnum(str, Enum):
    """Supported utility plan categories."""

    ELECTRICITY = "ELECTRICITY"
    NATURAL_GAS = "NATURAL_GAS"


class UtilityPlanData(BaseModel):
    """Public utility plan representation."""

    id: int
    plan_code: str
    plan_name: str
    utility_type: UtilityTypeEnum
    description: Optional[str] = None
    rate_amount: float
    rate_currency: str
    rate_unit: str
    contract_duration_months: Optional[int] = None
    is_active: bool

    model_config = {"from_attributes": True}


class PlanListResponse(BaseModel):
    """Response for GET /api/plans."""

    success: bool = True
    plans: List[UtilityPlanData]


class PlanDetailResponse(BaseModel):
    """Response for GET /api/plans/{plan_id}."""

    success: bool = True
    plan: UtilityPlanData


class SubscribePlansRequest(BaseModel):
    """Request body for POST /api/my-plans."""

    plan_ids: List[int] = Field(..., min_length=1, examples=[[1, 4]])

    @field_validator("plan_ids")
    @classmethod
    def validate_plan_ids(cls, value: List[int]) -> List[int]:
        if not value:
            raise ValueError("Please select at least one utility plan.")
        if any(pid <= 0 for pid in value):
            raise ValueError("All plan IDs must be positive integers.")
        if len(set(value)) != len(value):
            raise ValueError("Duplicate plan IDs are not allowed in a single request.")
        return value


class SubscribedPlanItem(BaseModel):
    """Active user subscription joined with utility plan details."""

    subscription_id: int
    plan_id: int
    plan_code: str
    plan_name: str
    utility_type: UtilityTypeEnum
    description: Optional[str] = None
    rate_amount: float
    rate_currency: str
    rate_unit: str
    contract_duration_months: Optional[int] = None
    status: str
    start_date: date
    end_date: Optional[date] = None


class MyPlansResponse(BaseModel):
    """Response for GET /api/my-plans."""

    success: bool = True
    has_plans: bool
    plans: List[SubscribedPlanItem]


class SubscribePlansResponse(BaseModel):
    """Response for POST /api/my-plans."""

    success: bool = True
    message: str
    plans: List[SubscribedPlanItem]
