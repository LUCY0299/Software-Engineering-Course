from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.services.contract_service import ContractService, DeliverableService
from app.schemas.contract_schema import (
    ContractCreate, ContractUpdate, ContractStatusUpdate, ContractOut,
    DeliverableCreate, DeliverableStatusUpdate, DeliverableOut
)
from typing import List

router = APIRouter(
    prefix="/contracts",
    tags=["Contracts"]
)

# ========== CONTRACT ENDPOINTS ==========

@router.post("", response_model=ContractOut, status_code=status.HTTP_201_CREATED)
async def create_contract(
    contract_data: ContractCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """建立新合約（僅限僱主）"""
    service = ContractService(db)
    contract = await service.create_contract(current_user, contract_data)
    return contract

@router.get("/my", response_model=List[ContractOut])
async def get_my_contracts(
    skip: int = 0,
    limit: int = 20,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """取得當前用戶的所有合約"""
    service = ContractService(db)
    contracts = await service.get_my_contracts(current_user, skip, limit)
    return contracts

@router.get("/{contract_id}", response_model=ContractOut)
async def get_contract(
    contract_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """取得特定合約詳情"""
    service = ContractService(db)
    contract = await service.get_contract(current_user, contract_id)
    return contract

@router.put("/{contract_id}", response_model=ContractOut)
async def update_contract(
    contract_id: str,
    update_data: ContractUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """更新合約詳情（協商中狀態）"""
    service = ContractService(db)
    contract = await service.update_contract(current_user, contract_id, update_data)
    return contract

@router.patch("/{contract_id}/status", response_model=ContractOut)
async def update_contract_status(
    contract_id: str,
    status_update: ContractStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """更新合約狀態"""
    service = ContractService(db)
    contract = await service.update_contract_status(current_user, contract_id, status_update)
    return contract

# ========== DELIVERABLE ENDPOINTS ==========

deliverable_router = APIRouter(
    prefix="/deliverables",
    tags=["Deliverables"]
)

@deliverable_router.post("", response_model=DeliverableOut, status_code=status.HTTP_201_CREATED)
async def submit_deliverable(
    deliverable_data: DeliverableCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """提交交付物（自由工作者用）"""
    service = DeliverableService(db)
    deliverable = await service.submit_deliverable(current_user, deliverable_data)
    return deliverable

@deliverable_router.get("/contract/{contract_id}", response_model=List[DeliverableOut])
async def get_contract_deliverables(
    contract_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """取得合約的所有交付物"""
    service = DeliverableService(db)
    deliverables = await service.get_contract_deliverables(current_user, contract_id)
    return deliverables

@deliverable_router.patch("/{deliverable_id}/status", response_model=DeliverableOut)
async def update_deliverable_status(
    deliverable_id: str,
    status_update: DeliverableStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """更新交付物狀態（僱主用）"""
    service = DeliverableService(db)
    deliverable = await service.update_deliverable_status(current_user, deliverable_id, status_update)
    return deliverable
