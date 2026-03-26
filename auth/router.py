"""
Authentication router — all /api/auth/* endpoints.
"""
import os
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from pydantic import BaseModel, EmailStr
from sqlalchemy.ext.asyncio import AsyncSession

from auth.dependencies import get_current_user_optional, require_user
from auth.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    generate_api_key,
    hash_password,
    verify_password,
    REFRESH_TOKEN_TTL_DAYS,
)
from db.base import get_db
from db.crud import (
    create_user,
    get_user_by_email,
    get_user_by_username,
    update_user_api_key,
)
from db.models import User

router = APIRouter(prefix="/api/auth", tags=["auth"])

FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")

# ── Cookie helpers ────────────────────────────────────────────────────────────

_IS_PROD = os.getenv("ENV", "development") == "production"

def _set_auth_cookies(response: Response, user: User) -> None:
    access_token = create_access_token(user.id, user.email)
    refresh_token = create_refresh_token(user.id)

    response.set_cookie(
        "access_token",
        access_token,
        httponly=True,
        secure=_IS_PROD,
        samesite="lax",
        max_age=30 * 60,  # 30 minutes
        path="/",
    )
    response.set_cookie(
        "refresh_token",
        refresh_token,
        httponly=True,
        secure=_IS_PROD,
        samesite="lax",
        max_age=REFRESH_TOKEN_TTL_DAYS * 24 * 60 * 60,
        path="/api/auth/refresh",  # scoped to the refresh endpoint only
    )


def _clear_auth_cookies(response: Response) -> None:
    response.delete_cookie("access_token", path="/")
    response.delete_cookie("refresh_token", path="/api/auth/refresh")


# ── Request/Response schemas ──────────────────────────────────────────────────

class RegisterRequest(BaseModel):
    email: EmailStr
    username: str
    password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(
    body: RegisterRequest,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    """Create a new account and set auth cookies."""
    if len(body.username) < 3:
        raise HTTPException(status_code=400, detail="Username must be at least 3 characters")
    if len(body.password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters")

    if await get_user_by_email(db, body.email):
        raise HTTPException(status_code=409, detail="Email already registered")
    if await get_user_by_username(db, body.username):
        raise HTTPException(status_code=409, detail="Username already taken")

    user = await create_user(
        db,
        email=body.email,
        username=body.username,
        hashed_password=hash_password(body.password),
    )
    _set_auth_cookies(response, user)
    return {"message": "Account created successfully", "user": user.to_dict()}


@router.post("/login")
async def login(
    body: LoginRequest,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    """Password login — sets auth cookies on success."""
    user = await get_user_by_email(db, body.email)
    if not user or not user.hashed_password:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if not verify_password(body.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account disabled")

    _set_auth_cookies(response, user)
    return {"message": "Logged in successfully", "user": user.to_dict()}


@router.post("/logout")
async def logout(response: Response):
    """Clear auth cookies."""
    _clear_auth_cookies(response)
    return {"message": "Logged out successfully"}


@router.get("/me")
async def me(user: User = Depends(require_user)):
    """Return the current authenticated user."""
    return {"user": user.to_dict()}


@router.post("/refresh")
async def refresh_token(
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    """Issue a new access token from a valid refresh token cookie."""
    from db.crud import get_user_by_id

    token = request.cookies.get("refresh_token")
    if not token:
        raise HTTPException(status_code=401, detail="No refresh token")

    payload = decode_token(token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    user = await get_user_by_id(db, payload["sub"])
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="User not found or inactive")

    # Issue a new access token (keep the same refresh token)
    access_token = create_access_token(user.id, user.email)
    response.set_cookie(
        "access_token",
        access_token,
        httponly=True,
        secure=_IS_PROD,
        samesite="lax",
        max_age=30 * 60,
        path="/",
    )
    return {"message": "Token refreshed"}


@router.post("/api-key")
async def generate_key(
    response: Response,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_user),
):
    """Generate a new API key (replaces any existing key)."""
    key = generate_api_key()
    await update_user_api_key(db, user.id, key)
    return {"api_key": key}


@router.delete("/api-key", status_code=status.HTTP_204_NO_CONTENT)
async def revoke_key(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_user),
):
    """Revoke the current API key."""
    await update_user_api_key(db, user.id, None)
