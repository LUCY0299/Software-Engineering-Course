from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from sqlalchemy.orm import selectinload
from app.models.contract import Contract, Deliverable, ContractStatus, DeliverableStatus
from app.models.project import Proposal, Project
from app.models.user import User, UserRoleEnum
from app.models.message import Notification
from app.schemas.contract_schema import (
    ContractCreate, ContractUpdate, ContractStatusUpdate,
    DeliverableCreate, DeliverableStatusUpdate
)
from fastapi import HTTPException, status
from typing import List, Optional
from datetime import datetime
import logging


class ContractService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_contract(self, user: User, contract_data: ContractCreate) -> Contract:
        """建立新合約 (僅限僱主，基於已接受的提案)"""
        if user.role != UserRoleEnum.employer:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only employers can create contracts"
            )
        
        # 驗證提案存在且已被接受
        proposal_result = await self.db.execute(
            select(Proposal).where(Proposal.proposal_id == contract_data.proposal_id)
        )
        proposal = proposal_result.scalars().first()
        
        if not proposal:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Proposal not found"
            )
        
        if proposal.status != "已接受":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only accepted proposals can create contracts"
            )
        
        # 驗證專案存在且由當前用戶擁有
        project_result = await self.db.execute(
            select(Project).where(Project.project_id == proposal.project_id)
        )
        project = project_result.scalars().first()
        
        if project.employer_id != user.user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only create contracts for your own projects"
            )
        
        # 檢查是否已存在相同提案的合約
        existing_contract = await self.db.execute(
            select(Contract).where(Contract.proposal_id == contract_data.proposal_id)
        )
        if existing_contract.scalars().first():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A contract for this proposal already exists"
            )
        
        contract = Contract(
            proposal_id=contract_data.proposal_id,
            employer_id=user.user_id,
            freelancer_id=proposal.freelancer_id,
            project_id=proposal.project_id,
            title=contract_data.title,
            content=contract_data.content,
            amount=contract_data.amount,
            start_date=contract_data.start_date,
            end_date=contract_data.end_date,
            status=ContractStatus.negotiating
        )
        
        self.db.add(contract)
        await self.db.commit()
        await self.db.refresh(contract)
        
        return contract
    
    async def get_my_contracts(self, user: User, skip: int = 0, limit: int = 20) -> List[Contract]:
        """取得當前用戶的所有合約（僱主或自由工作者）"""
        logging.basicConfig(level=logging.INFO)
        logging.info(f"--- ContractService: get_my_contracts for user_id: {user.user_id} ---")

        query = select(Contract).where(
            (Contract.employer_id == user.user_id) | (Contract.freelancer_id == user.user_id)
        )
        
        result = await self.db.execute(
            query.offset(skip)
            .limit(limit)
            .order_by(Contract.created_at.desc())
        )
        contracts = result.scalars().all()
        
        logging.info(f"--- Found {len(contracts)} contracts for user_id: {user.user_id} ---")
        
        return contracts
    
    async def get_contract(self, user: User, contract_id: str) -> Contract:
        """取得特定合約詳情"""
        result = await self.db.execute(
            select(Contract).where(Contract.contract_id == contract_id)
        )
        contract = result.scalars().first()
        
        if not contract:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Contract not found"
            )
        
        # 驗證用戶是合約相關人員
        if contract.employer_id != user.user_id and contract.freelancer_id != user.user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have access to this contract"
            )
        
        return contract
    
    async def update_contract(
        self, 
        user: User, 
        contract_id: str, 
        update_data: ContractUpdate
    ) -> Contract:
        """更新合約詳情（僅限合約所有者，狀態仍為協商中）"""
        contract = await self.get_contract(user, contract_id)
        
        if contract.status != ContractStatus.negotiating:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Can only update contracts in negotiating status"
            )
        
        # 只有合約雙方都能編輯
        if contract.employer_id != user.user_id and contract.freelancer_id != user.user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to update this contract"
            )
        
        update_dict = update_data.model_dump(exclude_unset=True)
        
        for field, value in update_dict.items():
            if hasattr(contract, field):
                setattr(contract, field, value)
        
        await self.db.commit()
        await self.db.refresh(contract)
        
        return contract
    
    async def update_contract_status(
        self, 
        user: User, 
        contract_id: str, 
        status_update: ContractStatusUpdate
    ) -> Contract:
        """更新合約狀態"""
        contract = await self.get_contract(user, contract_id)
        
        # 驗證新狀態有效
        try:
            new_status = ContractStatus(status_update.status)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid contract status"
            )
        
        # 根據狀態驗證權限
        if new_status == ContractStatus.in_progress:
            # 雙方都能同意開始
            pass
        elif new_status == ContractStatus.freelancer_acceptance_requested:
            # 僅自由工作者可發出要求
            if contract.freelancer_id != user.user_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Only freelancer can request acceptance"
                )
        elif new_status == ContractStatus.employer_modification_requested:
            # 僅僱主可請求修改
            if contract.employer_id != user.user_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Only employer can request modifications"
                )
        elif new_status == ContractStatus.freelancer_modification_requested:
            # 僅自由工作者可請求修改
            if contract.freelancer_id != user.user_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Only freelancer can request modifications"
                )
        elif new_status == ContractStatus.completed:
            # 僱主確認完成
            if contract.employer_id != user.user_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Only employer can mark contract as completed"
                )
        elif new_status == ContractStatus.terminated:
            # 雙方都能終止
            pass
        
        old_status = contract.status
        contract.status = new_status
        await self.db.commit()
        await self.db.refresh(contract)
        
        # Create notification for the other party
        status_messages = {
            ContractStatus.in_progress: "合約已開始執行",
            ContractStatus.freelancer_acceptance_requested: "自由工作者要求驗收",
            ContractStatus.completed: "合約已完成",
            ContractStatus.employer_modification_requested: "僱主要求修改",
            ContractStatus.freelancer_modification_requested: "自由工作者要求修改",
            ContractStatus.terminated: "合約已終止"
        }
        
        notification_content = status_messages.get(
            new_status, 
            f"合約狀態已更新為: {new_status.value}"
        )
        
        # Notify the other party
        other_user_id = contract.freelancer_id if user.user_id == contract.employer_id else contract.employer_id
        
        notification = Notification(
            user_id=other_user_id,
            title="合約狀態更新",
            content=notification_content,
            notification_type="contract_status_changed",
            link_url=f"/contracts/{contract_id}"
        )
        self.db.add(notification)
        await self.db.commit()
        
        return contract


class DeliverableService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def submit_deliverable(
        self, 
        user: User, 
        deliverable_data: DeliverableCreate
    ) -> Deliverable:
        """提交交付物（僅限自由工作者）"""
        if user.role != UserRoleEnum.freelancer:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only freelancers can submit deliverables"
            )
        
        # 驗證合約存在
        contract_result = await self.db.execute(
            select(Contract).where(Contract.contract_id == deliverable_data.contract_id)
        )
        contract = contract_result.scalars().first()
        
        if not contract:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Contract not found"
            )
        
        # 驗證自由工作者是合約的自由工作者
        if contract.freelancer_id != user.user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only submit deliverables for your own contracts"
            )
        
        deliverable = Deliverable(
            contract_id=deliverable_data.contract_id,
            freelancer_id=user.user_id,
            title=deliverable_data.title,
            description=deliverable_data.description,
            file_url=deliverable_data.file_url,
            status=DeliverableStatus.pending_acceptance
        )
        
        self.db.add(deliverable)
        await self.db.commit()
        await self.db.refresh(deliverable)
        
        return deliverable
    
    async def get_contract_deliverables(
        self, 
        user: User, 
        contract_id: str
    ) -> List[Deliverable]:
        """取得合約的所有交付物"""
        # 驗證合約存在且用戶是相關人員
        contract_result = await self.db.execute(
            select(Contract).where(Contract.contract_id == contract_id)
        )
        contract = contract_result.scalars().first()
        
        if not contract:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Contract not found"
            )
        
        if contract.employer_id != user.user_id and contract.freelancer_id != user.user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have access to this contract"
            )
        
        result = await self.db.execute(
            select(Deliverable)
            .where(Deliverable.contract_id == contract_id)
            .order_by(Deliverable.submission_date.desc())
        )
        
        return result.scalars().all()
    
    async def update_deliverable_status(
        self, 
        user: User, 
        deliverable_id: str, 
        status_update: DeliverableStatusUpdate
    ) -> Deliverable:
        """更新交付物狀態（僅限僱主）"""
        if user.role != UserRoleEnum.employer:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only employers can review deliverables"
            )
        
        result = await self.db.execute(
            select(Deliverable).where(Deliverable.deliverable_id == deliverable_id)
        )
        deliverable = result.scalars().first()
        
        if not deliverable:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Deliverable not found"
            )
        
        # 驗證僱主是合約的僱主
        contract_result = await self.db.execute(
            select(Contract).where(Contract.contract_id == deliverable.contract_id)
        )
        contract = contract_result.scalars().first()
        
        if contract.employer_id != user.user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only review deliverables for your contracts"
            )
        
        # 驗證新狀態
        try:
            new_status = DeliverableStatus(status_update.status)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid deliverable status"
            )
        
        deliverable.status = new_status
        
        if new_status == DeliverableStatus.accepted:
            deliverable.acceptance_date = datetime.now()
        elif new_status == DeliverableStatus.revision_requested:
            deliverable.rejection_reason = status_update.rejection_reason
        
        await self.db.commit()
        await self.db.refresh(deliverable)
        
        return deliverable
