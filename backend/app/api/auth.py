"""Authentication endpoints: register, login, current-user profile."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import CurrentUser
from app.core.rate_limit import login_rate_limiter
from app.db.session import get_db
from app.schemas.common import ResponseEnvelope
from app.schemas.user import TokenResponse, UserCreate, UserLogin, UserResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=ResponseEnvelope[UserResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user account",
)
async def register(
    payload: UserCreate, db: Annotated[AsyncSession, Depends(get_db)]
) -> ResponseEnvelope[UserResponse]:
    service = AuthService(db)
    user = await service.register(email=payload.email, password=payload.password)
    return ResponseEnvelope(
        message="Account created successfully.", data=UserResponse.model_validate(user)
    )


@router.post(
    "/login",
    response_model=ResponseEnvelope[TokenResponse],
    dependencies=[Depends(login_rate_limiter)],
    summary="Authenticate and receive a JWT access token",
)
async def login(
    payload: UserLogin, db: Annotated[AsyncSession, Depends(get_db)]
) -> ResponseEnvelope[TokenResponse]:
    service = AuthService(db)
    user = await service.authenticate(email=payload.email, password=payload.password)
    access_token = service.issue_access_token(user)
    token = TokenResponse(access_token=access_token, expires_in=service.access_token_ttl_seconds)
    return ResponseEnvelope(message="Login successful.", data=token)


@router.get(
    "/me",
    response_model=ResponseEnvelope[UserResponse],
    summary="Get the current authenticated user's profile",
)
async def get_me(current_user: CurrentUser) -> ResponseEnvelope[UserResponse]:
    return ResponseEnvelope(
        message="Current user retrieved.", data=UserResponse.model_validate(current_user)
    )