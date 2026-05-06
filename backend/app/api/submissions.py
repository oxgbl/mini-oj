import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.submission import Submission, SubmissionStatus
from app.models.problem import Problem
from app.models.user import User
from app.schemas.submission import SubmissionCreate, SubmissionResponse, SubmissionListItem
from app.schemas.common import PaginatedResponse
from app.dependencies import get_current_user
from app.core.exceptions import NotFoundError, BadRequestError

router = APIRouter()


@router.post("", response_model=SubmissionResponse)
async def create_submission(
    req: SubmissionCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    result = await db.execute(select(Problem).where(Problem.id == req.problem_id))
    problem = result.scalar_one_or_none()
    if not problem:
        raise NotFoundError("Problem not found")
    if not problem.is_published:
        raise BadRequestError("Problem is not published")
    if req.language not in ("c", "cpp"):
        raise BadRequestError("Unsupported language. Use 'c' or 'cpp'")

    submission = Submission(
        user_id=user.id,
        problem_id=req.problem_id,
        language=req.language,
        source_code=req.source_code,
        status=SubmissionStatus.PENDING.value,
    )
    db.add(submission)
    await db.flush()
    await db.refresh(submission)

    # Enqueue judge task (will be implemented in Phase 2)
    try:
        from app.tasks.judge_task import judge_submission
        judge_submission.delay(str(submission.id))
    except Exception:
        pass  # Celery not available yet in Phase 1

    return SubmissionResponse(
        id=str(submission.id),
        problem_id=submission.problem_id,
        language=submission.language,
        status=submission.status,
        compile_output=submission.compile_output,
        runtime_output=submission.runtime_output,
        exec_time_ms=submission.exec_time_ms,
        memory_used_kb=submission.memory_used_kb,
        test_cases_passed=submission.test_cases_passed,
        test_cases_total=submission.test_cases_total,
        score=submission.score,
        error_message=submission.error_message,
        created_at=submission.created_at.isoformat(),
        judged_at=submission.judged_at.isoformat() if submission.judged_at else None,
    )


@router.get("/{submission_id}", response_model=SubmissionResponse)
async def get_submission(
    submission_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Submission).where(Submission.id == uuid.UUID(submission_id))
    )
    submission = result.scalar_one_or_none()
    if not submission:
        raise NotFoundError("Submission not found")
    if submission.user_id != user.id and user.role != "admin":
        raise NotFoundError("Submission not found")

    return SubmissionResponse(
        id=str(submission.id),
        problem_id=submission.problem_id,
        language=submission.language,
        status=submission.status,
        compile_output=submission.compile_output,
        runtime_output=submission.runtime_output,
        exec_time_ms=submission.exec_time_ms,
        memory_used_kb=submission.memory_used_kb,
        test_cases_passed=submission.test_cases_passed,
        test_cases_total=submission.test_cases_total,
        score=submission.score,
        error_message=submission.error_message,
        created_at=submission.created_at.isoformat(),
        judged_at=submission.judged_at.isoformat() if submission.judged_at else None,
    )


@router.get("", response_model=PaginatedResponse)
async def list_my_submissions(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    problem_id: int | None = None,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    query = select(Submission).where(Submission.user_id == user.id)
    if problem_id is not None:
        query = query.where(Submission.problem_id == problem_id)

    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar()

    query = query.order_by(Submission.created_at.desc()).offset((page - 1) * size).limit(size)
    result = await db.execute(query)
    submissions = result.scalars().all()

    return PaginatedResponse(
        items=[
            SubmissionListItem(
                id=str(s.id),
                problem_id=s.problem_id,
                language=s.language,
                status=s.status,
                exec_time_ms=s.exec_time_ms,
                memory_used_kb=s.memory_used_kb,
                test_cases_passed=s.test_cases_passed,
                test_cases_total=s.test_cases_total,
                score=s.score,
                created_at=s.created_at.isoformat(),
            )
            for s in submissions
        ],
        total=total,
        page=page,
        size=size,
        pages=(total + size - 1) // size,
    )
