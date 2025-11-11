from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.services.profile_service import ProfileService
from app.schemas.profile_schema import (
    FreelancerProfileCreate, EmployerProfileCreate,
    FreelancerProfileOut, EmployerProfileOut,
    UserSkillsUpdate, UserSkillTagOut,
    FreelancerProfileUpdate, EmployerProfileUpdate
)
from typing import Union, List

router = APIRouter(
    prefix="/profiles",
    tags=["Profiles"]
)

@router.get("/me", response_model=Union[FreelancerProfileOut, EmployerProfileOut, None])
async def get_my_profile(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """取得當前用戶的 profile"""
    service = ProfileService(db)
    profile = await service.get_my_profile(current_user)
    return profile

@router.post("/me", response_model=Union[FreelancerProfileOut, EmployerProfileOut])
async def create_my_profile(
    profile_data: Union[FreelancerProfileCreate, EmployerProfileCreate],
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """建立當前用戶的 profile"""
    service = ProfileService(db)
    new_profile = await service.create_my_profile(current_user, profile_data)
    profile = await service.get_my_profile(current_user)
    return profile

@router.put("/me", response_model=Union[FreelancerProfileOut, EmployerProfileOut])
async def update_my_profile(
    update_data: Union[FreelancerProfileUpdate, EmployerProfileUpdate],
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """更新當前用戶的 profile"""
    service = ProfileService(db)
    await service.update_my_profile(current_user, update_data)
    profile = await service.get_my_profile(current_user)
    return profile

@router.put("/freelancer/skills", response_model=List[UserSkillTagOut])
async def update_freelancer_skills(
    skills_data: UserSkillsUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """更新自由工作者技能"""
    service = ProfileService(db)
    updated_skills = await service.update_my_skills(current_user, skills_data)
    return updated_skills
