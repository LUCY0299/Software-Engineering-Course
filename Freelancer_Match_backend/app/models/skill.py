from sqlalchemy import Column, String, ForeignKey, DateTime, func, INT
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime
from app.core.database import Base

class SkillTag(Base):
    __tablename__ = "skill_tags"
    
    tag_id = Column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(100), unique=True, nullable=False)
    category = Column(String(100))
    created_at = Column(DateTime, server_default=func.now())
    
    # Relationships
    profiles = relationship(
        "UserSkillTag",
        back_populates="tag",
        cascade="all, delete-orphan"
    )
    projects = relationship(
        "ProjectSkillTag",
        back_populates="tag",
        cascade="all, delete-orphan"
    )

class UserSkillTag(Base):
    __tablename__ = "user_skill_tags"
    
    user_skill_tag_id = Column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    profile_id = Column(CHAR(36), ForeignKey("freelancer_profiles.profile_id", ondelete="CASCADE"), nullable=False, index=True)
    tag_id = Column(CHAR(36), ForeignKey("skill_tags.tag_id", ondelete="CASCADE"), nullable=False, index=True)
    familiarity_level = Column(INT, default=3)  # 1-5 level
    created_at = Column(DateTime, server_default=func.now())
    
    # Relationships
    profile = relationship("FreelancerProfile", back_populates="skills")
    tag = relationship("SkillTag", back_populates="profiles")
