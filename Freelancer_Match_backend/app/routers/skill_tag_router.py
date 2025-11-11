from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.skill import SkillTag
from app.schemas.profile_schema import SkillTagOut
from typing import List

router = APIRouter(
    prefix="/skill-tags",
    tags=["Skills"]
)

@router.get("/", response_model=List[SkillTagOut])
async def get_all_skills(db: AsyncSession = Depends(get_db)):
    """取得所有可用技能標籤"""
    result = await db.execute(select(SkillTag))
    skills = result.scalars().all()
    return skills

@router.post("/", response_model=SkillTagOut)
async def create_skill_tag(
    skill_data: dict,
    db: AsyncSession = Depends(get_db)
):
    """建立新技能標籤 (管理員用)"""
    skill = SkillTag(
        name=skill_data.get("name"),
        category=skill_data.get("category")
    )
    db.add(skill)
    await db.commit()
    await db.refresh(skill)
    return skill
