"""
Database CRUD operations for CodeGuardian.
All functions are async and accept an AsyncSession.
"""
from datetime import datetime
from typing import Optional, List

from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession

from db.models import User, OAuthAccount, Job, WatchedRepo


# ── User ──────────────────────────────────────────────────────────────────────

async def get_user_by_id(db: AsyncSession, user_id: str) -> Optional[User]:
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()


async def get_user_by_email(db: AsyncSession, email: str) -> Optional[User]:
    result = await db.execute(select(User).where(User.email == email))
    return result.scalar_one_or_none()


async def get_user_by_username(db: AsyncSession, username: str) -> Optional[User]:
    result = await db.execute(select(User).where(User.username == username))
    return result.scalar_one_or_none()


async def get_user_by_api_key(db: AsyncSession, api_key: str) -> Optional[User]:
    result = await db.execute(select(User).where(User.api_key == api_key))
    return result.scalar_one_or_none()


async def create_user(
    db: AsyncSession,
    email: str,
    username: str,
    hashed_password: Optional[str] = None,
) -> User:
    user = User(email=email, username=username, hashed_password=hashed_password)
    db.add(user)
    await db.flush()
    await db.refresh(user)
    return user


async def update_user_api_key(db: AsyncSession, user_id: str, api_key: Optional[str]) -> None:
    await db.execute(
        update(User).where(User.id == user_id).values(api_key=api_key)
    )


# ── OAuth ─────────────────────────────────────────────────────────────────────

async def get_oauth_account(
    db: AsyncSession, provider: str, provider_user_id: str
) -> Optional[OAuthAccount]:
    result = await db.execute(
        select(OAuthAccount).where(
            OAuthAccount.provider == provider,
            OAuthAccount.provider_user_id == provider_user_id,
        )
    )
    return result.scalar_one_or_none()


async def create_oauth_account(
    db: AsyncSession,
    user_id: str,
    provider: str,
    provider_user_id: str,
    access_token: Optional[str] = None,
) -> OAuthAccount:
    acct = OAuthAccount(
        user_id=user_id,
        provider=provider,
        provider_user_id=provider_user_id,
        access_token=access_token,
    )
    db.add(acct)
    await db.flush()
    return acct


# ── Job ───────────────────────────────────────────────────────────────────────

async def create_job(
    db: AsyncSession,
    job_id: str,
    user_id: Optional[str],
    repo_url: Optional[str],
    target_path: Optional[str],
    workflow: Optional[dict] = None,
) -> Job:
    job = Job(
        id=job_id,
        user_id=user_id,
        status="queued",
        progress=0,
        current_step="",
        repo_url=repo_url,
        target_path=target_path,
        workflow=workflow,
    )
    db.add(job)
    await db.flush()
    return job


async def get_job(db: AsyncSession, job_id: str) -> Optional[Job]:
    result = await db.execute(select(Job).where(Job.id == job_id))
    return result.scalar_one_or_none()


async def get_jobs_for_user(db: AsyncSession, user_id: str) -> List[Job]:
    result = await db.execute(
        select(Job).where(Job.user_id == user_id).order_by(Job.created_at.desc())
    )
    return list(result.scalars().all())


async def update_job(db: AsyncSession, job_id: str, **kwargs) -> None:
    """Generic partial update for a job row."""
    if not kwargs:
        return
    await db.execute(update(Job).where(Job.id == job_id).values(**kwargs))


async def delete_job(db: AsyncSession, job_id: str) -> None:
    await db.execute(delete(Job).where(Job.id == job_id))


async def delete_expired_jobs(db: AsyncSession, older_than: datetime) -> List[str]:
    """Return IDs of deleted jobs so callers can clean up files."""
    result = await db.execute(
        select(Job.id).where(Job.created_at < older_than)
    )
    ids = [row[0] for row in result.all()]
    if ids:
        await db.execute(delete(Job).where(Job.id.in_(ids)))
    return ids


# ── WatchedRepo ────────────────────────────────────────────────────────────────

async def create_watched_repo(
    db: AsyncSession,
    user_id: str,
    repo_url: str,
    frequency: str = "manual",
) -> WatchedRepo:
    repo = WatchedRepo(user_id=user_id, repo_url=repo_url, frequency=frequency)
    db.add(repo)
    await db.flush()
    await db.refresh(repo)
    return repo


async def get_watched_repos_for_user(db: AsyncSession, user_id: str) -> List[WatchedRepo]:
    result = await db.execute(
        select(WatchedRepo)
        .where(WatchedRepo.user_id == user_id)
        .order_by(WatchedRepo.created_at.desc())
    )
    return list(result.scalars().all())


async def get_watched_repo(db: AsyncSession, repo_id: str) -> Optional[WatchedRepo]:
    result = await db.execute(select(WatchedRepo).where(WatchedRepo.id == repo_id))
    return result.scalar_one_or_none()


async def update_watched_repo(db: AsyncSession, repo_id: str, **kwargs) -> None:
    if not kwargs:
        return
    await db.execute(update(WatchedRepo).where(WatchedRepo.id == repo_id).values(**kwargs))


async def delete_watched_repo(db: AsyncSession, repo_id: str) -> None:
    await db.execute(delete(WatchedRepo).where(WatchedRepo.id == repo_id))


async def get_watchlist_trend(
    db: AsyncSession, user_id: str, repo_url: str
) -> List[dict]:
    """Return [{date, total_issues}] for jobs matching this repo_url, newest first."""
    result = await db.execute(
        select(Job)
        .where(Job.user_id == user_id, Job.repo_url == repo_url, Job.status == "completed")
        .order_by(Job.created_at.desc())
        .limit(20)
    )
    jobs = list(result.scalars().all())
    trend = []
    for job in jobs:
        results = job.results or {}
        trend.append({
            "date": job.created_at.isoformat() if job.created_at else None,
            "total_issues": results.get("total_issues", 0),
            "job_id": job.id,
        })
    return trend
