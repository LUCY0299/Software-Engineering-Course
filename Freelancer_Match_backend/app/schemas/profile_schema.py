from pydantic import BaseModel
from typing import Optional, List
from .user_schema import UserOut

class SkillTagOut(BaseModel):
    tag_id: str
    name: str
    category: Optional[str] = None
    
    class Config:
        from_attributes = True

class UserSkillTagOut(BaseModel):
    user_skill_tag_id: str
    tag_id: str
    familiarity_level: int
    tag: SkillTagOut
    
    class Config:
        from_attributes = True

class FreelancerProfileCreate(BaseModel):
    full_name: Optional[str] = None
    bio: Optional[str] = None
    phone: Optional[str] = None
    avatar_url: Optional[str] = None

class FreelancerProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    bio: Optional[str] = None
    phone: Optional[str] = None
    avatar_url: Optional[str] = None

class FreelancerProfileOut(BaseModel):
    profile_id: str
    user_id: str
    full_name: Optional[str] = None
    bio: Optional[str] = None
    phone: Optional[str] = None
    avatar_url: Optional[str] = None
    skills: List[UserSkillTagOut] = []
    user: UserOut
    
    class Config:
        from_attributes = True

class EmployerProfileCreate(BaseModel):
    company_name: Optional[str] = None
    company_description: Optional[str] = None
    phone: Optional[str] = None
    avatar_url: Optional[str] = None

class EmployerProfileUpdate(BaseModel):
    company_name: Optional[str] = None
    company_description: Optional[str] = None
    phone: Optional[str] = None
    avatar_url: Optional[str] = None

class EmployerProfileOut(BaseModel):
    profile_id: str
    user_id: str
    company_name: Optional[str] = None
    company_description: Optional[str] = None
    phone: Optional[str] = None
    avatar_url: Optional[str] = None
    user: UserOut
    
    class Config:
        from_attributes = True

class UserSkillsUpdate(BaseModel):
    tag_ids: List[str]
    familiarity_levels: Optional[dict] = None  # {tag_id: level}
