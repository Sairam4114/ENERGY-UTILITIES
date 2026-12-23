"""HTTP client service for OG UTILITIES Plans & Subscriptions APIs."""

from typing import List, Optional

import requests

from config import BACKEND_API_URL, REQUEST_TIMEOUT_SECONDS
from services.auth_service import ApiResult, _extract_error_message


def get_available_plans(utility_type: Optional[str] = None) -> ApiResult:
    """Fetch active utility plans from GET /api/plans."""
    url = f"{BACKEND_API_URL}/api/plans"
    params = {"utility_type": utility_type} if utility_type else None
    try:
        response = requests.get(url, params=params, timeout=REQUEST_TIMEOUT_SECONDS)
        if response.status_code == 200:
            body = response.json()
            return ApiResult(
                success=True,
                status_code=200,
                message="Plans retrieved successfully",
                data=body,
            )
        return ApiResult(
            success=False,
            status_code=response.status_code,
            message=_extract_error_message(response, "Unable to load utility plans."),
        )
    except requests.ConnectionError:
        return ApiResult(
            success=False,
            status_code=503,
            message="Cannot connect to the OG UTILITIES server. Please ensure the backend service is running.",
        )
    except requests.Timeout:
        return ApiResult(
            success=False,
            status_code=504,
            message="Request timed out while loading utility plans.",
        )
    except requests.RequestException:
        return ApiResult(
            success=False,
            status_code=500,
            message="A network error occurred while loading utility plans.",
        )


def get_my_plans(access_token: str) -> ApiResult:
    """Fetch logged-in user's active plan subscriptions from GET /api/my-plans."""
    url = f"{BACKEND_API_URL}/api/my-plans"
    headers = {"Authorization": f"Bearer {access_token}"}
    try:
        response = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT_SECONDS)
        if response.status_code == 200:
            body = response.json()
            return ApiResult(
                success=True,
                status_code=200,
                message="Subscriptions retrieved successfully",
                data=body,
            )
        return ApiResult(
            success=False,
            status_code=response.status_code,
            message=_extract_error_message(
                response, "Unable to load your active utility plans."
            ),
        )
    except requests.ConnectionError:
        return ApiResult(
            success=False,
            status_code=503,
            message="Cannot connect to the OG UTILITIES server.",
        )
    except requests.Timeout:
        return ApiResult(
            success=False,
            status_code=504,
            message="Request timed out while loading your plans.",
        )
    except requests.RequestException:
        return ApiResult(
            success=False,
            status_code=500,
            message="A network error occurred while loading your plans.",
        )


def subscribe_to_plans(access_token: str, plan_ids: List[int]) -> ApiResult:
    """Subscribe logged-in user to selected plans via POST /api/my-plans."""
    url = f"{BACKEND_API_URL}/api/my-plans"
    headers = {"Authorization": f"Bearer {access_token}"}
    payload = {"plan_ids": plan_ids}
    try:
        response = requests.post(
            url, json=payload, headers=headers, timeout=REQUEST_TIMEOUT_SECONDS
        )
        if response.status_code in (200, 201):
            body = response.json()
            return ApiResult(
                success=True,
                status_code=response.status_code,
                message=body.get("message", "Subscribed successfully!"),
                data=body,
            )
        return ApiResult(
            success=False,
            status_code=response.status_code,
            message=_extract_error_message(
                response, "Unable to complete plan subscription."
            ),
        )
    except requests.ConnectionError:
        return ApiResult(
            success=False,
            status_code=503,
            message="Cannot connect to the OG UTILITIES server.",
        )
    except requests.Timeout:
        return ApiResult(
            success=False,
            status_code=504,
            message="Subscription request timed out. Please try again.",
        )
    except requests.RequestException:
        return ApiResult(
            success=False,
            status_code=500,
            message="A network error occurred while subscribing.",
        )
