from sqlalchemy import Column, String, TEXT, ForeignKey, DateTime, func
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime
from app.core.database import Base

class FreelancerProfile(Base):
    __tablename__ = "freelancer_profiles"
    
    profile_id = Column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(CHAR(36), ForeignKey("users.user_id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    full_name = Column(String(100))
    bio = Column(TEXT)
    phone = Column(String(50))
    avatar_url = Column(String(500))
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="freelancer_profile")
    skills = relationship(
        "UserSkillTag",
        back_populates="profile",
        cascade="all, delete-orphan"
    )

class EmployerProfile(Base):
    __tablename__ = "employer_profiles"
    
    profile_id = Column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(CHAR(36), ForeignKey("users.user_id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    company_name = Column(String(255))
    company_description = Column(TEXT)
    phone = Column(String(50))
    avatar_url = Column(String(500))
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="employer_profile")
