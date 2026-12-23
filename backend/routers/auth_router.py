"""Authentication API routes for OG UTILITIES."""

from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from backend.core.dependencies import get_current_user
from backend.database import get_db
from backend.models.user import User
from backend.schemas.auth_schema import (
    LoginRequest,
    LoginResponse,
    LoginTokenData,
    LoginUserData,
    RegisteredUserData,
    RegisterRequest,
    RegisterResponse,
    UserProfileData,
    UserProfileResponse,
)
from backend.services.auth_service import authenticate_user, register_user

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new OG UTILITIES account",
)
def register(
    payload: RegisterRequest,
    db: Annotated[Session, Depends(get_db)],
) -> RegisterResponse:
    """Create a new user account with hashed password and unique email/mobile."""
    user = register_user(db=db, payload=payload)
    return RegisterResponse(
        success=True,
        message="User registered successfully",
        data=RegisteredUserData(
            user_id=user.user_id,
            full_name=user.full_name,
            email=user.email,
        ),
    )


@router.post(
    "/login",
    response_model=LoginResponse,
    status_code=status.HTTP_200_OK,
    summary="Sign in with email or mobile number",
)
def login(
    payload: LoginRequest,
    db: Annotated[Session, Depends(get_db)],
) -> LoginResponse:
    """Verify user credentials and issue a JWT Bearer access token."""
    access_token, user = authenticate_user(db=db, payload=payload)
    return LoginResponse(
        success=True,
        message="Login successful",
        data=LoginTokenData(
            access_token=access_token,
            token_type="bearer",
            user=LoginUserData(
                user_id=user.user_id,
                full_name=user.full_name,
                email=user.email,
            ),
        ),
    )


@router.get(
    "/me",
    response_model=UserProfileResponse,
    status_code=status.HTTP_200_OK,
    summary="Get authenticated user profile",
)
def get_me(
    current_user: Annotated[User, Depends(get_current_user)],
) -> UserProfileResponse:
    """Return the currently authenticated user's profile."""
    return UserProfileResponse(
        success=True,
        message="User profile retrieved successfully",
        data=UserProfileData(
            user_id=current_user.user_id,
            full_name=current_user.full_name,
            email=current_user.email,
            mobile_number=current_user.mobile_number,
            is_active=current_user.is_active,
            created_at=current_user.created_at,
        ),
    )
