"""Pydantic schemas for authentication, registration, and user profile."""

import re
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, field_validator

NAME_PATTERN = re.compile(r"^[A-Za-z][A-Za-z\s.\-']{1,119}$")
INDIAN_MOBILE_PATTERN = re.compile(r"^[6-9]\d{9}$")
EMAIL_QUICK_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class RegisterRequest(BaseModel):
    """Request payload for user registration."""

    full_name: str = Field(..., min_length=2, max_length=120, examples=["Sairam"])
    email: EmailStr = Field(..., examples=["sairam@example.com"])
    mobile_number: str = Field(..., min_length=10, max_length=10, examples=["9876543210"])
    password: str = Field(..., min_length=8, max_length=128, examples=["SecurePassword@123"])

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, value: str) -> str:
        cleaned = " ".join(value.strip().split())
        if not NAME_PATTERN.match(cleaned):
            raise ValueError(
                "Full name must contain only letters, spaces, dots, hyphens, or apostrophes."
            )
        return cleaned

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()

    @field_validator("mobile_number")
    @classmethod
    def validate_mobile_number(cls, value: str) -> str:
        cleaned = value.strip()
        if not INDIAN_MOBILE_PATTERN.match(cleaned):
            raise ValueError(
                "Mobile number must be a valid 10-digit Indian mobile number starting with 6-9."
            )
        return cleaned

    @field_validator("password")
    @classmethod
    def validate_password_policy(cls, value: str) -> str:
        if len(value) < 8:
            raise ValueError("Password must be at least 8 characters long.")
        if not re.search(r"[A-Z]", value):
            raise ValueError("Password must contain at least one uppercase letter.")
        if not re.search(r"[a-z]", value):
            raise ValueError("Password must contain at least one lowercase letter.")
        if not re.search(r"\d", value):
            raise ValueError("Password must contain at least one digit.")
        if not re.search(r"[^A-Za-z0-9]", value):
            raise ValueError("Password must contain at least one special character.")
        return value


class LoginRequest(BaseModel):
    """Request payload for user login using email or mobile number."""

    username: str = Field(..., min_length=3, max_length=255, examples=["sairam@example.com"])
    password: str = Field(..., min_length=1, max_length=128, examples=["SecurePassword@123"])

    @field_validator("username")
    @classmethod
    def validate_username(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Email address or mobile number is required.")
        is_email = bool(EMAIL_QUICK_PATTERN.match(cleaned))
        is_mobile = bool(INDIAN_MOBILE_PATTERN.match(cleaned))
        if not (is_email or is_mobile):
            raise ValueError("Enter a valid email address or 10-digit Indian mobile number.")
        return cleaned.lower() if is_email else cleaned


class RegisteredUserData(BaseModel):
    """User summary returned after successful registration."""

    user_id: str
    full_name: str
    email: EmailStr


class RegisterResponse(BaseModel):
    """Standard registration success response."""

    success: bool = True
    message: str = "User registered successfully"
    data: RegisteredUserData


class LoginUserData(BaseModel):
    """Authenticated user basic info returned in login response."""

    user_id: str
    full_name: str
    email: EmailStr


class LoginTokenData(BaseModel):
    """JWT token bundle returned on login."""

    access_token: str
    token_type: str = "bearer"
    user: LoginUserData


class LoginResponse(BaseModel):
    """Standard login success response."""

    success: bool = True
    message: str = "Login successful"
    data: LoginTokenData


class UserProfileData(BaseModel):
    """Authenticated user profile details."""

    user_id: str
    full_name: str
    email: EmailStr
    mobile_number: str
    is_active: bool
    created_at: Optional[datetime] = None


class UserProfileResponse(BaseModel):
    """Standard profile response."""

    success: bool = True
    message: str = "User profile retrieved successfully"
    data: UserProfileData
