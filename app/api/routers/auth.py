"""Registration and login endpoints."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.deps import get_auth_service
from app.web.schemas import LoginRequest, RegisterRequest, TokenOut, UserOut
from app.services.auth import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=UserOut,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
)
async def register(
    payload: RegisterRequest,
    auth: Annotated[AuthService, Depends(get_auth_service)],
) -> UserOut:
    user = await auth.register(payload)
    return UserOut.model_validate(user)


@router.post("/login", response_model=TokenOut, summary="Authenticate and receive a JWT")
async def login(
    payload: LoginRequest,
    auth: Annotated[AuthService, Depends(get_auth_service)],
) -> TokenOut:
    token = await auth.authenticate(payload)
    return TokenOut(access_token=token)
