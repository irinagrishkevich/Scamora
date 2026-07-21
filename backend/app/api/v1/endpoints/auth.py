"""Эндпоинты аутентификации."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm

from app.core.dependencies import DbSession
from app.schemas.auth import LoginRequest, RefreshRequest, RegisterRequest, TokenPair
from app.schemas.user import UserOut
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def register(data: RegisterRequest, session: DbSession) -> UserOut:
    user = await AuthService(session).register(data)
    return UserOut.model_validate(user)


@router.post("/login", response_model=TokenPair)
async def login(
    session: DbSession,
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
) -> TokenPair:
    """Логин через форму OAuth2 (username = email). Совместим со Swagger Authorize."""
    service = AuthService(session)
    user = await service.authenticate(
        LoginRequest(email=form.username, password=form.password)
    )
    return service.issue_tokens(user)


@router.post("/refresh", response_model=TokenPair)
async def refresh(data: RefreshRequest, session: DbSession) -> TokenPair:
    return await AuthService(session).refresh(data.refresh_token)
