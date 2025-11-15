from sqlalchemy import Column, String, TEXT, ForeignKey, DateTime, func, Enum, DECIMAL, Integer
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship
import enum
import uuid
from datetime import datetime
from app.core.database import Base
from app.models.skill import SkillTag

class ProjectStatus(str, enum.Enum):
    recruiting = "招募中"
    in_progress = "進行中"
    completed = "已完成"
    closed = "已關閉"
    cancelled = "已取消"

class WorkType(str, enum.Enum):
    hourly = "時薪制"
    fixed_price = "固定價格"
    contract = "合約制"

class Project(Base):
    __tablename__ = "projects"
    
    project_id = Column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    employer_id = Column(CHAR(36), ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    description = Column(TEXT, nullable=False)
    budget = Column(DECIMAL(10, 2), nullable=False)
    budget_type = Column(Enum(WorkType), nullable=False)  # hourly/fixed_price/contract
    work_type = Column(String(100))  # remote/onsite/hybrid
    location = Column(String(255))
    status = Column(Enum(ProjectStatus), default=ProjectStatus.recruiting)
    required_skills = Column(TEXT)  # JSON string of skill names
    start_date = Column(DateTime)
    deadline = Column(DateTime)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    employer = relationship(
        "User",
        foreign_keys=[employer_id],
        backref="projects_owned"
    )
    proposals = relationship(
        "Proposal",
        back_populates="project",
        cascade="all, delete-orphan"
    )
    skill_requirements = relationship("ProjectSkillTag", back_populates="project")
    
    @property
    def proposal_count(self):
        """Return the count of proposals for this project"""
        return len(self.proposals) if self.proposals else 0

class ProjectSkillTag(Base):
    __tablename__ = "project_skill_tags"
    
    project_skill_tag_id = Column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(CHAR(36), ForeignKey("projects.project_id", ondelete="CASCADE"), nullable=False)
    tag_id = Column(CHAR(36), ForeignKey("skill_tags.tag_id", ondelete="CASCADE"), nullable=False)

    project = relationship("Project", back_populates="skill_requirements")
    tag = relationship("SkillTag")

class Proposal(Base):
    __tablename__ = "proposals"
    
    proposal_id = Column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(CHAR(36), ForeignKey("projects.project_id", ondelete="CASCADE"), nullable=False, index=True)
    freelancer_id = Column(CHAR(36), ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False, index=True)
    cover_letter = Column(TEXT)
    proposed_rate = Column(DECIMAL(10, 2))
    estimated_duration = Column(String(100))  # e.g., "2 weeks", "1 month"
    attachments = Column(TEXT)  # JSON string of file paths
    status = Column(String(50), default="pending")  # pending/accepted/rejected/withdrawn
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    project = relationship("Project", back_populates="proposals")
    freelancer = relationship(
        "User",
        foreign_keys=[freelancer_id],
        backref="proposals_submitted"
    )
    
    @property
    def freelancer_name(self):
        """Return the freelancer's email as their name"""
        return self.freelancer.email if self.freelancer else "Unknown"
