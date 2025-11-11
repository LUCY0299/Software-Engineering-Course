from sqlalchemy import Column, String, TEXT, ForeignKey, DateTime, func, Enum, DECIMAL, Integer
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship
import enum
import uuid
from datetime import datetime
from app.core.database import Base

class ContractStatus(str, enum.Enum):
    negotiating = "協商中"
    in_progress = "進行中"
    freelancer_acceptance_requested = "工作者要求驗收"
    completed = "已完成"
    employer_modification_requested = "雇主請求修改"
    freelancer_modification_requested = "工作者請求修改"
    terminated = "終止"

class DeliverableStatus(str, enum.Enum):
    pending_acceptance = "待驗收"
    accepted = "已接受"
    revision_requested = "請求修改"

class Contract(Base):
    __tablename__ = "contracts"
    
    contract_id = Column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    proposal_id = Column(CHAR(36), ForeignKey("proposals.proposal_id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    employer_id = Column(CHAR(36), ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False, index=True)
    freelancer_id = Column(CHAR(36), ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False, index=True)
    project_id = Column(CHAR(36), ForeignKey("projects.project_id", ondelete="CASCADE"), nullable=False, index=True)
    
    title = Column(String(255), nullable=False)
    content = Column(TEXT, nullable=False)
    amount = Column(DECIMAL(10, 2), nullable=False)
    amount_paid = Column(DECIMAL(10, 2), default=0)
    
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)
    
    status = Column(Enum(ContractStatus), default=ContractStatus.negotiating)
    
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    proposal = relationship("Proposal", foreign_keys=[proposal_id])
    employer = relationship("User", foreign_keys=[employer_id], backref="contracts_as_employer")
    freelancer = relationship("User", foreign_keys=[freelancer_id], backref="contracts_as_freelancer")
    project = relationship("Project", foreign_keys=[project_id])
    deliverables = relationship(
        "Deliverable",
        back_populates="contract",
        cascade="all, delete-orphan"
    )

class Deliverable(Base):
    __tablename__ = "deliverables"
    
    deliverable_id = Column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    contract_id = Column(CHAR(36), ForeignKey("contracts.contract_id", ondelete="CASCADE"), nullable=False, index=True)
    freelancer_id = Column(CHAR(36), ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False, index=True)
    
    title = Column(String(255), nullable=False)
    description = Column(TEXT)
    file_url = Column(TEXT)  # URL or path to uploaded file
    submission_date = Column(DateTime, server_default=func.now())
    
    status = Column(Enum(DeliverableStatus), default=DeliverableStatus.pending_acceptance)
    acceptance_date = Column(DateTime)
    rejection_reason = Column(TEXT)  # Reason for revision request
    
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    contract = relationship("Contract", back_populates="deliverables")
    freelancer = relationship("User", foreign_keys=[freelancer_id], backref="deliverables_submitted")
