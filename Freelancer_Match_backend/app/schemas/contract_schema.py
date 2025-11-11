from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class ContractCreate(BaseModel):
    proposal_id: str
    title: str
    content: str
    amount: float
    start_date: datetime
    end_date: datetime

class ContractUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    amount: Optional[float] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None

class ContractStatusUpdate(BaseModel):
    status: str  # e.g., "進行中", "已完成", "工作者要求驗收"

class ContractOut(BaseModel):
    contract_id: str
    proposal_id: str
    employer_id: str
    freelancer_id: str
    project_id: str
    
    title: str
    content: str
    amount: float
    amount_paid: float
    
    start_date: datetime
    end_date: datetime
    
    status: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class DeliverableCreate(BaseModel):
    contract_id: str
    title: str
    description: Optional[str] = None
    file_url: Optional[str] = None

class DeliverableStatusUpdate(BaseModel):
    status: str  # "已接受", "請求修改"
    rejection_reason: Optional[str] = None

class DeliverableOut(BaseModel):
    deliverable_id: str
    contract_id: str
    freelancer_id: str
    
    title: str
    description: Optional[str] = None
    file_url: Optional[str] = None
    submission_date: datetime
    
    status: str
    acceptance_date: Optional[datetime] = None
    rejection_reason: Optional[str] = None
    
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
