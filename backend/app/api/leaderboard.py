from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.models.submission import Submission, SubmissionStatus
from app.dependencies import get_current_user

router = APIRouter()


@router.get("")
async def get_leaderboard(
    page: int = Query(1, ge=1),
    size: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    query = (
        select(
            User.id,
            User.username,
            User.avatar_url,
            func.count(Submission.id).label("solved_count"),
        )
        .join(Submission, Submission.user_id == User.id)
        .where(Submission.status == SubmissionStatus.ACCEPTED.value)
        .group_by(User.id, User.username, User.avatar_url)
        .order_by(func.count(Submission.id).desc())
        .offset((page - 1) * size)
        .limit(size)
    )
    result = await db.execute(query)
    rows = result.all()

    return [
        {
            "rank": (page - 1) * size + i + 1,
            "user_id": row.id,
            "username": row.username,
            "avatar_url": row.avatar_url,
            "solved_count": row.solved_count,
        }
        for i, row in enumerate(rows)
    ]


@router.get("/rank/me")
async def get_my_rank(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    # Count users with more solved problems than current user
    user_solved = (
        select(func.count(Submission.id).label("cnt"))
        .where(Submission.user_id == user.id, Submission.status == SubmissionStatus.ACCEPTED.value)
        .correlate(User)
        .scalar_subquery()
    )

    subquery = (
        select(
            Submission.user_id,
            func.count(Submission.id).label("solved_count"),
        )
        .where(Submission.status == SubmissionStatus.ACCEPTED.value)
        .group_by(Submission.user_id)
        .subquery()
    )

    better = await db.execute(
        select(func.count()).select_from(subquery).where(subquery.c.solved_count > (
            select(subquery.c.solved_count).where(subquery.c.user_id == user.id).scalar_subquery()
        ))
    )
    rank = (better.scalar() or 0) + 1

    solved_result = await db.execute(
        select(func.count(Submission.id))
        .where(Submission.user_id == user.id, Submission.status == SubmissionStatus.ACCEPTED.value)
    )
    solved = solved_result.scalar() or 0

    return {"rank": rank, "solved_count": solved}
