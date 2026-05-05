"""
Regression test: _get_or_create_oauth_user must never trigger SQLAlchemy
lazy loading (which raises MissingGreenlet in async contexts).

The test verifies that when an OAuthAccount already exists, the returned
user is fetched via an explicit async query — not via acct.user lazy load.
"""
import asyncio
import sys
import pytest
from unittest.mock import AsyncMock, patch


# ── Minimal stubs ──────────────────────────────────────────────────────────────

class FakeUser:
    id = "user-123"
    email = "test@example.com"
    username = "testuser"
    is_active = True
    hashed_password = None
    api_key = None
    is_verified = False
    created_at = None

    def to_dict(self):
        return {"id": self.id, "email": self.email, "username": self.username}


class FakeOAuthAccount:
    user_id = "user-123"
    provider = "google"
    provider_user_id = "goog-001"
    # Deliberately omit `.user` attribute to ensure no lazy-load is attempted.


# ── Helpers ────────────────────────────────────────────────────────────────────

def run(coro):
    """Run a coroutine in the test event loop."""
    return asyncio.get_event_loop().run_until_complete(coro)


# ── Tests ──────────────────────────────────────────────────────────────────────

def test_existing_oauth_account_does_not_lazy_load_user():
    """
    When get_oauth_account returns an account, the implementation must call
    get_user_by_id (async) rather than accessing acct.user (lazy relationship).
    If the old code were still in place this test would raise AttributeError
    when accessing FakeOAuthAccount.user.
    """
    import auth.oauth as oauth_mod  # noqa: import inside test to pick up patches

    fake_acct = FakeOAuthAccount()
    fake_user = FakeUser()
    db = AsyncMock()

    async def _run():
        with (
            patch.object(oauth_mod, "get_oauth_account", AsyncMock(return_value=fake_acct)),
            patch.object(oauth_mod, "get_user_by_id",    AsyncMock(return_value=fake_user)) as mock_get_user,
            patch.object(oauth_mod, "get_user_by_email", AsyncMock(return_value=None)),
        ):
            user, created = await oauth_mod._get_or_create_oauth_user(
                db, "google", "goog-001", "test@example.com", "Test User", "tok"
            )
            assert user is fake_user, "Must return user from get_user_by_id"
            assert created is False
            mock_get_user.assert_awaited_once_with(db, "user-123")

    run(_run())


def test_new_oauth_user_created_without_lazy_load():
    """
    When no OAuth account exists and no user by email, a brand-new user is
    created and returned — no lazy relationship access should occur.
    """
    import auth.oauth as oauth_mod

    fake_user = FakeUser()
    db = AsyncMock()

    async def _run():
        with (
            patch.object(oauth_mod, "get_oauth_account",    AsyncMock(return_value=None)),
            patch.object(oauth_mod, "get_user_by_email",    AsyncMock(return_value=None)),
            patch.object(oauth_mod, "get_user_by_id",       AsyncMock(return_value=fake_user)),
            patch.object(oauth_mod, "create_user",          AsyncMock(return_value=fake_user)),
            patch.object(oauth_mod, "create_oauth_account", AsyncMock()),
        ):
            # Patch the inner import of get_user_by_username inside the function
            import db.crud as crud_mod
            with patch.object(crud_mod, "get_user_by_username", AsyncMock(return_value=None)):
                user, created = await oauth_mod._get_or_create_oauth_user(
                    db, "github", "gh-999", "new@example.com", "newuser", "tok"
                )
        assert user is fake_user
        assert created is True

    run(_run())
