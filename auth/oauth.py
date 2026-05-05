"""
OAuth 2.0 routes for Google and GitHub via Authlib.
Requires env vars: GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET,
                   GITHUB_CLIENT_ID, GITHUB_CLIENT_SECRET,
                   SESSION_SECRET_KEY, FRONTEND_URL
"""
import os

from authlib.integrations.starlette_client import OAuth, OAuthError
from fastapi import APIRouter, Depends, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from auth.router import _set_auth_cookies
from auth.security import hash_password
from db.base import get_db
from db.crud import (
    create_oauth_account,
    create_user,
    get_oauth_account,
    get_user_by_email,
    get_user_by_id,
)

router = APIRouter(prefix="/api/auth/oauth", tags=["oauth"])

FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")
# In dev, OAuth callbacks go through the Vite proxy (FRONTEND_URL) so session
# cookies are consistent — same origin for the initial redirect and the callback.
# In prod, set OAUTH_CALLBACK_BASE to the public backend URL if needed.
OAUTH_CALLBACK_BASE = os.getenv("OAUTH_CALLBACK_BASE", FRONTEND_URL)

oauth = OAuth()

# ── Google ────────────────────────────────────────────────────────────────────

_google_id = os.getenv("GOOGLE_CLIENT_ID", "")
_google_secret = os.getenv("GOOGLE_CLIENT_SECRET", "")

if _google_id and _google_secret:
    oauth.register(
        name="google",
        client_id=_google_id,
        client_secret=_google_secret,
        server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
        client_kwargs={"scope": "openid email profile"},
    )

# ── GitHub ────────────────────────────────────────────────────────────────────

_github_id = os.getenv("GITHUB_CLIENT_ID", "")
_github_secret = os.getenv("GITHUB_CLIENT_SECRET", "")

if _github_id and _github_secret:
    oauth.register(
        name="github",
        client_id=_github_id,
        client_secret=_github_secret,
        access_token_url="https://github.com/login/oauth/access_token",
        authorize_url="https://github.com/login/oauth/authorize",
        api_base_url="https://api.github.com/",
        client_kwargs={"scope": "user:email"},
    )


# ── Helpers ───────────────────────────────────────────────────────────────────

async def _get_or_create_oauth_user(
    db: AsyncSession,
    provider: str,
    provider_user_id: str,
    email: str,
    username: str,
    access_token: str,
):
    """Return (User, created_new: bool)."""
    acct = await get_oauth_account(db, provider, str(provider_user_id))
    if acct:
        # Use an explicit async query — accessing acct.user directly triggers
        # lazy loading which raises MissingGreenlet in async SQLAlchemy.
        user = await get_user_by_id(db, acct.user_id)
        return user, False

    # Try to link to an existing account by email
    user = await get_user_by_email(db, email)
    if not user:
        # Create a brand-new user (no password — OAuth only)
        import re
        safe_username = re.sub(r"[^a-zA-Z0-9_]", "", username)[:30] or "user"
        base = safe_username
        idx = 1
        from db.crud import get_user_by_username
        while await get_user_by_username(db, safe_username):
            safe_username = f"{base}{idx}"
            idx += 1

        user = await create_user(db, email=email, username=safe_username)

    await create_oauth_account(db, user.id, provider, str(provider_user_id), access_token)
    return user, True


# ── Google routes ─────────────────────────────────────────────────────────────

@router.get("/google")
async def google_login(request: Request):
    if not _google_id:
        from fastapi import HTTPException
        raise HTTPException(status_code=501, detail="Google OAuth not configured")
    redirect_uri = f"{OAUTH_CALLBACK_BASE}/api/auth/oauth/google/callback"
    return await oauth.google.authorize_redirect(request, redirect_uri)


@router.get("/google/callback", name="google_callback")
async def google_callback(request: Request, db: AsyncSession = Depends(get_db)):
    try:
        token = await oauth.google.authorize_access_token(request)
    except OAuthError as e:
        print(f"[OAuth Error - Google]: {e.error} — {e.description}")
        return RedirectResponse(f"{FRONTEND_URL}/login?error=oauth_failed")

    userinfo = token.get("userinfo") or {}
    email = userinfo.get("email", "")
    name = userinfo.get("name", "user")
    provider_id = userinfo.get("sub", "")

    if not email or not provider_id:
        return RedirectResponse(f"{FRONTEND_URL}/login?error=missing_profile")

    user, _ = await _get_or_create_oauth_user(
        db, "google", provider_id, email, name, token.get("access_token", "")
    )
    await db.commit()

    response = RedirectResponse(f"{FRONTEND_URL}/jobs")
    _set_auth_cookies(response, user)
    return response


# ── GitHub routes ─────────────────────────────────────────────────────────────

@router.get("/github")
async def github_login(request: Request):
    if not _github_id:
        from fastapi import HTTPException
        raise HTTPException(status_code=501, detail="GitHub OAuth not configured")
    redirect_uri = f"{OAUTH_CALLBACK_BASE}/api/auth/oauth/github/callback"
    return await oauth.github.authorize_redirect(request, redirect_uri)


@router.get("/github/callback", name="github_callback")
async def github_callback(request: Request, db: AsyncSession = Depends(get_db)):
    try:
        token = await oauth.github.authorize_access_token(request)
    except OAuthError as e:
        print(f"[OAuth Error - GitHub]: {e.error} — {e.description}")
        return RedirectResponse(f"{FRONTEND_URL}/login?error=oauth_failed")

    resp = await oauth.github.get("user", token=token)
    profile = resp.json()

    provider_id = profile.get("id", "")
    username = profile.get("login", "user")
    email = profile.get("email", "")

    # GitHub may not return a public email; fetch via /user/emails
    if not email:
        emails_resp = await oauth.github.get("user/emails", token=token)
        for e in emails_resp.json():
            if e.get("primary") and e.get("verified"):
                email = e["email"]
                break

    if not email or not provider_id:
        return RedirectResponse(f"{FRONTEND_URL}/login?error=missing_profile")

    user, _ = await _get_or_create_oauth_user(
        db, "github", str(provider_id), email, username, token.get("access_token", "")
    )
    await db.commit()

    response = RedirectResponse(f"{FRONTEND_URL}/jobs")
    _set_auth_cookies(response, user)
    return response
