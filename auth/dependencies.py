"""
FastAPI authentication dependencies.

- get_current_user_optional  — returns User | None; never raises
- require_user               — raises HTTP 401 if no authenticated user
"""
from typing import Optional

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from auth.security import decode_token
from db.base import get_db
from db.crud import get_user_by_api_key, get_user_by_id
from db.models import User


async def get_current_user_optional(
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> Optional[User]:
    """
    Check X-Api-Key header first, then access_token cookie.
    Returns the User if authenticated, None otherwise.
    Never raises an exception.
    """
    # 1. API key header
    api_key = request.headers.get("X-Api-Key")
    if api_key:
        user = await get_user_by_api_key(db, api_key)
        if user and user.is_active:
            return user
        return None

    # 2. Access token cookie
    token = request.cookies.get("access_token")
    if not token:
        return None

    payload = decode_token(token)
    if not payload or payload.get("type") != "access":
        return None

    user_id = payload.get("sub")
    if not user_id:
        return None

    user = await get_user_by_id(db, user_id)
    if user and user.is_active:
        return user
    return None


async def require_user(
    user: Optional[User] = Depends(get_current_user_optional),
) -> User:
    """Raises HTTP 401 if the request is not authenticated."""
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user
