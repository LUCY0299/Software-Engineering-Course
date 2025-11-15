from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.models.user import User, UserRoleEnum
from app.models.profile import FreelancerProfile, EmployerProfile
from app.models.skill import SkillTag, UserSkillTag
from app.schemas.profile_schema import (
    FreelancerProfileCreate, EmployerProfileCreate,
    UserSkillsUpdate, FreelancerProfileUpdate, EmployerProfileUpdate
)
from fastapi import HTTPException, status
from typing import Union

class ProfileService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_my_profile(self, user: User) -> Union[FreelancerProfile, EmployerProfile, None]:
        """取得當前用戶的 profile"""
        if user.role == UserRoleEnum.freelancer:
            result = await self.db.execute(
                select(FreelancerProfile)
                .where(FreelancerProfile.user_id == user.user_id)
                .options(selectinload(FreelancerProfile.skills).selectinload(UserSkillTag.tag))
            )
            return result.scalars().first()
        else:
            result = await self.db.execute(
                select(EmployerProfile)
                .where(EmployerProfile.user_id == user.user_id)
                .options(selectinload(EmployerProfile.user))
            )
            return result.scalars().first()
    
    async def create_my_profile(
        self, 
        user: User, 
        profile_data: Union[FreelancerProfileCreate, EmployerProfileCreate]
    ) -> Union[FreelancerProfile, EmployerProfile]:
        """建立當前用戶的 profile"""
        
        # 檢查是否已存在
        existing_profile = await self.get_my_profile(user)
        if existing_profile:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Profile already exists"
            )
        
        if user.role == UserRoleEnum.freelancer:
            profile = FreelancerProfile(
                user_id=user.user_id,
                **profile_data.model_dump()
            )
        else:
            profile = EmployerProfile(
                user_id=user.user_id,
                **profile_data.model_dump()
            )
        
        self.db.add(profile)
        await self.db.commit()
        await self.db.refresh(profile)
        
        return profile
    
    async def update_my_profile(
        self,
        user: User,
        update_data: Union[FreelancerProfileUpdate, EmployerProfileUpdate]
    ) -> Union[FreelancerProfile, EmployerProfile]:
        """更新當前用戶的 profile"""
        
        profile = await self.get_my_profile(user)
        if not profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Profile not found"
            )
        
        # 更新欄位
        update_dict = update_data.model_dump(exclude_unset=True)
        for field, value in update_dict.items():
            if hasattr(profile, field):
                setattr(profile, field, value)
        
        await self.db.commit()
        await self.db.refresh(profile)
        
        return profile
    
    async def update_my_skills(
        self,
        user: User,
        skills_data: UserSkillsUpdate
    ) -> list:
        """更新自由工作者的技能"""
        
        if user.role != UserRoleEnum.freelancer:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only freelancers can update skills"
            )
        
        profile = await self.get_my_profile(user)
        if not profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Freelancer profile not found"
            )
        
        # 刪除現有技能
        result = await self.db.execute(
            select(UserSkillTag).where(UserSkillTag.profile_id == profile.profile_id)
        )
        existing_skills = result.scalars().all()
        for skill in existing_skills:
            await self.db.delete(skill)
        
        # 新增新技能
        new_skills = []
        for tag_id in skills_data.tag_ids:
            # 檢查 tag 是否存在，若不存在則建立
            tag_result = await self.db.execute(select(SkillTag).where(SkillTag.tag_id == tag_id))
            tag = tag_result.scalars().first()
            
            if not tag:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Skill tag {tag_id} not found"
                )
            
            familiarity = 3  # Default level
            if skills_data.familiarity_levels and tag_id in skills_data.familiarity_levels:
                familiarity = skills_data.familiarity_levels[tag_id]
            
            user_skill = UserSkillTag(
                profile_id=profile.profile_id,
                tag_id=tag_id,
                familiarity_level=familiarity
            )
            self.db.add(user_skill)
            new_skills.append(user_skill)
        
        await self.db.commit()
        
        # 返回更新後的技能
        result = await self.db.execute(
            select(UserSkillTag)
            .where(UserSkillTag.profile_id == profile.profile_id)
            .options(selectinload(UserSkillTag.tag))
        )
        return result.scalars().all()
