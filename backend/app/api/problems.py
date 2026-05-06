from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models.problem import Problem
from app.models.tag import Tag
from app.models.testcase import TestCase
from app.models.user import User
from app.schemas.problem import (
    ProblemCreate,
    ProblemUpdate,
    ProblemListItem,
    ProblemDetail,
    TestCaseCreate,
    TestCaseResponse,
    TagResponse,
)
from app.schemas.common import PaginatedResponse
from app.dependencies import get_current_user, require_admin
from app.core.exceptions import NotFoundError, ConflictError

router = APIRouter()


@router.get("", response_model=PaginatedResponse)
async def list_problems(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    difficulty: int | None = None,
    tag: str | None = None,
    q: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    query = select(Problem).options(selectinload(Problem.tags)).where(Problem.is_published == True)

    if difficulty is not None:
        query = query.where(Problem.difficulty == difficulty)
    if q:
        query = query.where(Problem.title.ilike(f"%{q}%"))
    if tag:
        query = query.join(Problem.tags).where(Tag.slug == tag)

    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar()

    query = query.order_by(Problem.id).offset((page - 1) * size).limit(size)
    result = await db.execute(query)
    problems = result.scalars().unique().all()

    return PaginatedResponse(
        items=[ProblemListItem.model_validate(p) for p in problems],
        total=total,
        page=page,
        size=size,
        pages=(total + size - 1) // size,
    )


@router.get("/{problem_id}", response_model=ProblemDetail)
async def get_problem(problem_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Problem).options(selectinload(Problem.tags)).where(Problem.id == problem_id)
    )
    problem = result.scalar_one_or_none()
    if not problem:
        raise NotFoundError("Problem not found")
    return problem


@router.post("", response_model=ProblemDetail)
async def create_problem(
    req: ProblemCreate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    existing = await db.execute(select(Problem).where(Problem.slug == req.slug))
    if existing.scalar_one_or_none():
        raise ConflictError("Slug already exists")

    problem = Problem(
        title=req.title,
        slug=req.slug,
        description=req.description,
        input_desc=req.input_desc,
        output_desc=req.output_desc,
        sample_input=req.sample_input,
        sample_output=req.sample_output,
        hint=req.hint,
        difficulty=req.difficulty,
        time_limit_ms=req.time_limit_ms,
        memory_limit_mb=req.memory_limit_mb,
        is_published=req.is_published,
        author_id=admin.id,
    )

    if req.tag_ids:
        tags_result = await db.execute(select(Tag).where(Tag.id.in_(req.tag_ids)))
        problem.tags = list(tags_result.scalars().all())

    db.add(problem)
    await db.flush()
    await db.refresh(problem, ["tags"])
    return problem


@router.put("/{problem_id}", response_model=ProblemDetail)
async def update_problem(
    problem_id: int,
    req: ProblemUpdate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    result = await db.execute(
        select(Problem).options(selectinload(Problem.tags)).where(Problem.id == problem_id)
    )
    problem = result.scalar_one_or_none()
    if not problem:
        raise NotFoundError("Problem not found")

    for field, value in req.model_dump(exclude_unset=True).items():
        if field == "tag_ids":
            if value is not None:
                tags_result = await db.execute(select(Tag).where(Tag.id.in_(value)))
                problem.tags = list(tags_result.scalars().all())
        else:
            setattr(problem, field, value)

    await db.flush()
    await db.refresh(problem, ["tags"])
    return problem


@router.delete("/{problem_id}")
async def delete_problem(
    problem_id: int,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    result = await db.execute(select(Problem).where(Problem.id == problem_id))
    problem = result.scalar_one_or_none()
    if not problem:
        raise NotFoundError("Problem not found")
    await db.delete(problem)
    return {"message": "Problem deleted"}


@router.get("/{problem_id}/test-cases", response_model=list[TestCaseResponse])
async def list_test_cases(
    problem_id: int,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    result = await db.execute(
        select(TestCase).where(TestCase.problem_id == problem_id).order_by(TestCase.sort_order)
    )
    return result.scalars().all()


@router.post("/{problem_id}/test-cases", response_model=TestCaseResponse)
async def create_test_case(
    problem_id: int,
    req: TestCaseCreate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    tc = TestCase(problem_id=problem_id, **req.model_dump())
    db.add(tc)
    await db.flush()
    await db.refresh(tc)
    return tc


@router.put("/{problem_id}/test-cases/{tc_id}", response_model=TestCaseResponse)
async def update_test_case(
    problem_id: int,
    tc_id: int,
    req: TestCaseCreate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    result = await db.execute(
        select(TestCase).where(TestCase.id == tc_id, TestCase.problem_id == problem_id)
    )
    tc = result.scalar_one_or_none()
    if not tc:
        raise NotFoundError("Test case not found")

    for field, value in req.model_dump().items():
        setattr(tc, field, value)

    await db.flush()
    await db.refresh(tc)
    return tc


@router.delete("/{problem_id}/test-cases/{tc_id}")
async def delete_test_case(
    problem_id: int,
    tc_id: int,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    result = await db.execute(
        select(TestCase).where(TestCase.id == tc_id, TestCase.problem_id == problem_id)
    )
    tc = result.scalar_one_or_none()
    if not tc:
        raise NotFoundError("Test case not found")
    await db.delete(tc)
    return {"message": "Test case deleted"}
