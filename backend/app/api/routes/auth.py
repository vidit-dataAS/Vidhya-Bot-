"""Authentication routes: register, login, profile."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status

from ...core.security import VALID_ROLES, create_access_token
from ...db import user_store
from ...schemas import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)
from ..deps import get_current_user

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=TokenResponse)
def register(req: RegisterRequest):
    if req.role not in VALID_ROLES:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Invalid role '{req.role}'")
    try:
        user = user_store.create(req.email, req.password, req.name, req.role)
    except ValueError as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc))
    token = create_access_token(user.email, user.role)
    return TokenResponse(access_token=token, role=user.role, name=user.name)


@router.post("/login", response_model=TokenResponse)
def login(req: LoginRequest):
    user = user_store.authenticate(req.email, req.password)
    if not user:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid credentials")
    token = create_access_token(user.email, user.role)
    return TokenResponse(access_token=token, role=user.role, name=user.name)


@router.get("/me", response_model=UserResponse)
def me(current=Depends(get_current_user)):
    user = user_store.get(current["sub"])
    if not user:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")
    return UserResponse(email=user.email, name=user.name, role=user.role)
