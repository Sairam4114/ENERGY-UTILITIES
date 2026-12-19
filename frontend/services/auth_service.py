"""HTTP client service for communicating with OG UTILITIES FastAPI backend."""

from dataclasses import dataclass
from typing import Any, Dict, Optional

import requests

from config import BACKEND_API_URL, REQUEST_TIMEOUT_SECONDS


@dataclass
class ApiResult:
    """Normalized result from a FastAPI backend call."""

    success: bool
    status_code: int
    message: str
    data: Optional[Dict[str, Any]] = None


def _extract_error_message(response: requests.Response, fallback: str) -> str:
    """Extract a clean user-friendly error message from an API response."""
    try:
        payload = response.json()
        if isinstance(payload, dict):
            if payload.get("message"):
                return str(payload["message"])
            if payload.get("detail"):
                detail = payload["detail"]
                if isinstance(detail, str):
                    return detail
                if isinstance(detail, list) and detail:
                    first = detail[0]
                    if isinstance(first, dict) and first.get("msg"):
                        return str(first["msg"]).removeprefix("Value error, ")
    except ValueError:
        pass
    return fallback


def register_user(
    full_name: str,
    email: str,
    mobile_number: str,
    password: str,
) -> ApiResult:
    """Send registration request to POST /api/v1/auth/register."""
    url = f"{BACKEND_API_URL}/api/v1/auth/register"
    payload = {
        "full_name": full_name.strip(),
        "email": email.strip().lower(),
        "mobile_number": mobile_number.strip(),
        "password": password,
    }
    try:
        response = requests.post(url, json=payload, timeout=REQUEST_TIMEOUT_SECONDS)
        if response.status_code == 201:
            body = response.json()
            return ApiResult(
                success=True,
                status_code=201,
                message=body.get("message", "User registered successfully"),
                data=body.get("data"),
            )
        return ApiResult(
            success=False,
            status_code=response.status_code,
            message=_extract_error_message(
                response, "Unable to create account. Please verify your details."
            ),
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
            message="The server took too long to respond. Please try again.",
        )
    except requests.RequestException:
        return ApiResult(
            success=False,
            status_code=500,
            message="A network communication error occurred. Please try again.",
        )


def login_user(username: str, password: str) -> ApiResult:
    """Send login credentials to POST /api/v1/auth/login."""
    url = f"{BACKEND_API_URL}/api/v1/auth/login"
    payload = {
        "username": username.strip(),
        "password": password,
    }
    try:
        response = requests.post(url, json=payload, timeout=REQUEST_TIMEOUT_SECONDS)
        if response.status_code == 200:
            body = response.json()
            return ApiResult(
                success=True,
                status_code=200,
                message=body.get("message", "Login successful"),
                data=body.get("data"),
            )
        return ApiResult(
            success=False,
            status_code=response.status_code,
            message=_extract_error_message(
                response, "Invalid email/mobile number or password."
            ),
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
            message="Login request timed out. Please try again.",
        )
    except requests.RequestException:
        return ApiResult(
            success=False,
            status_code=500,
            message="A network communication error occurred. Please try again.",
        )


def get_current_profile(access_token: str) -> ApiResult:
    """Validate JWT and fetch user profile from GET /api/v1/auth/me."""
    url = f"{BACKEND_API_URL}/api/v1/auth/me"
    headers = {"Authorization": f"Bearer {access_token}"}
    try:
        response = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT_SECONDS)
        if response.status_code == 200:
            body = response.json()
            return ApiResult(
                success=True,
                status_code=200,
                message=body.get("message", "Profile retrieved successfully"),
                data=body.get("data"),
            )
        return ApiResult(
            success=False,
            status_code=response.status_code,
            message=_extract_error_message(
                response, "Your session has expired. Please sign in again."
            ),
        )
    except requests.ConnectionError:
        return ApiResult(
            success=False,
            status_code=503,
            message="Cannot reach the OG UTILITIES authentication server.",
        )
    except requests.Timeout:
        return ApiResult(
            success=False,
            status_code=504,
            message="Session verification timed out. Please try again.",
        )
    except requests.RequestException:
        return ApiResult(
            success=False,
            status_code=500,
            message="Unable to verify your session right now.",
        )
