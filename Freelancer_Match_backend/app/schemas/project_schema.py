from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class ProjectCreate(BaseModel):
    title: str
    description: str
    budget: float
    budget_type: str  # "時薪制", "固定價格", "合約制"
    work_type: Optional[str] = None  # "remote", "onsite", "hybrid"
    location: Optional[str] = None
    required_skills: Optional[List[str]] = None  # list of skill tag IDs
    start_date: Optional[datetime] = None
    deadline: Optional[datetime] = None

class ProjectUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    budget: Optional[float] = None
    budget_type: Optional[str] = None
    work_type: Optional[str] = None
    location: Optional[str] = None
    required_skills: Optional[List[str]] = None
    status: Optional[str] = None
    deadline: Optional[datetime] = None

class ProjectOut(BaseModel):
    project_id: str
    employer_id: str
    title: str
    description: str
    budget: float
    budget_type: str
    work_type: Optional[str] = None
    location: Optional[str] = None
    status: str
    required_skills: Optional[str] = None
    start_date: Optional[datetime] = None
    deadline: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    proposal_count: Optional[int] = 0
    
    class Config:
        from_attributes = True

class ProposalCreate(BaseModel):
    cover_letter: Optional[str] = None
    proposed_rate: Optional[float] = None
    estimated_duration: Optional[str] = None

class ProposalStatusUpdate(BaseModel):
    status: str  # "accepted", "rejected", "withdrawn"

class ProposalOut(BaseModel):
    proposal_id: str
    project_id: str
    freelancer_id: str
    freelancer_name: Optional[str] = None
    cover_letter: Optional[str] = None
    proposed_rate: Optional[float] = None
    estimated_duration: Optional[str] = None
    status: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
