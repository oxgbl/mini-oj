from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.tag import Tag
from app.models.user import User
from app.schemas.problem import TagCreate, TagResponse
from app.dependencies import require_admin
from app.core.exceptions import NotFoundError, ConflictError

router = APIRouter()


@router.get("", response_model=list[TagResponse])
async def list_tags(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Tag).order_by(Tag.name))
    return result.scalars().all()


@router.post("", response_model=TagResponse)
async def create_tag(
    req: TagCreate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    existing = await db.execute(select(Tag).where((Tag.name == req.name) | (Tag.slug == req.slug)))
    if existing.scalar_one_or_none():
        raise ConflictError("Tag already exists")

    tag = Tag(name=req.name, slug=req.slug)
    db.add(tag)
    await db.flush()
    await db.refresh(tag)
    return tag


@router.delete("/{tag_id}")
async def delete_tag(
    tag_id: int,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    result = await db.execute(select(Tag).where(Tag.id == tag_id))
    tag = result.scalar_one_or_none()
    if not tag:
        raise NotFoundError("Tag not found")
    await db.delete(tag)
    return {"message": "Tag deleted"}
