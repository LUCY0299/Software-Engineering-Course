from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from sqlalchemy.orm import selectinload
from app.models.project import Project, Proposal, ProjectStatus
from app.models.user import User, UserRoleEnum
from app.models.message import Notification
from app.schemas.project_schema import ProjectCreate, ProjectUpdate, ProposalCreate, ProposalStatusUpdate
from app.schemas.message_schema import NotificationCreate
from fastapi import HTTPException, status
from typing import List, Optional
import json

class ProjectService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_project(self, user: User, project_data: ProjectCreate) -> Project:
        """建立新專案（僅限僱主）"""
        if user.role != UserRoleEnum.employer:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only employers can create projects"
            )
        
        # 轉換 required_skills 為 JSON 字串
        required_skills_json = None
        if project_data.required_skills:
            required_skills_json = json.dumps(project_data.required_skills)
        
        project = Project(
            employer_id=user.user_id,
            title=project_data.title,
            description=project_data.description,
            budget=project_data.budget,
            budget_type=project_data.budget_type,
            work_type=project_data.work_type,
            location=project_data.location,
            required_skills=required_skills_json,
            start_date=project_data.start_date,
            deadline=project_data.deadline
        )
        
        self.db.add(project)
        await self.db.commit()
        await self.db.refresh(project)
        
        return project
    
    async def get_my_projects(self, user: User, skip: int = 0, limit: int = 20) -> List[Project]:
        """取得當前僱主的所有專案"""
        if user.role != UserRoleEnum.employer:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only employers can view their projects"
            )
        
        result = await self.db.execute(
            select(Project)
            .where(Project.employer_id == user.user_id)
            .options(selectinload(Project.proposals))
            .offset(skip)
            .limit(limit)
            .order_by(Project.created_at.desc())
        )
        return result.scalars().all()
    
    async def get_project(self, project_id: str) -> Project:
        """取得特定專案詳情"""
        result = await self.db.execute(
            select(Project)
            .where(Project.project_id == project_id)
            .options(selectinload(Project.proposals))
        )
        project = result.scalars().first()
        
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
        
        return project
    
    async def get_projects(
        self, 
        user: User,
        skip: int = 0, 
        limit: int = 20,
        status_filter: Optional[str] = None,
        skill_filter: Optional[List[str]] = None
    ) -> List[Project]:
        """取得可用專案列表（僅限自由工作者）"""
        if user.role != UserRoleEnum.freelancer:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only freelancers can browse projects"
            )
        
        query = select(Project).where(
            Project.status == ProjectStatus.recruiting
        ).options(selectinload(Project.proposals))
        
        if status_filter:
            query = query.where(Project.status == status_filter)
        
        result = await self.db.execute(
            query.offset(skip)
            .limit(limit)
            .order_by(Project.created_at.desc())
        )
        
        return result.scalars().all()
    
    async def update_project(
        self, 
        user: User, 
        project_id: str, 
        update_data: ProjectUpdate
    ) -> Project:
        """更新專案（僅限專案擁有者）"""
        project = await self.get_project(project_id)
        
        if project.employer_id != user.user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only update your own projects"
            )
        
        update_dict = update_data.model_dump(exclude_unset=True)
        
        # 轉換 required_skills
        if "required_skills" in update_dict and update_dict["required_skills"]:
            update_dict["required_skills"] = json.dumps(update_dict["required_skills"])
        
        for field, value in update_dict.items():
            if hasattr(project, field):
                setattr(project, field, value)
        
        await self.db.commit()
        await self.db.refresh(project)
        
        return project

class ProposalService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def submit_proposal(
        self, 
        user: User, 
        project_id: str, 
        proposal_data: ProposalCreate
    ) -> Proposal:
        """提交提案（僅限自由工作者）"""
        if user.role != UserRoleEnum.freelancer:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only freelancers can submit proposals"
            )
        
        # 驗證專案存在
        project_result = await self.db.execute(
            select(Project).where(Project.project_id == project_id)
        )
        project = project_result.scalars().first()
        
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
        
        # 檢查是否已提交提案
        existing_result = await self.db.execute(
            select(Proposal).where(
                and_(
                    Proposal.project_id == project_id,
                    Proposal.freelancer_id == user.user_id
                )
            )
        )
        existing_proposal = existing_result.scalars().first()
        
        if existing_proposal:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You have already submitted a proposal for this project"
            )
        
        proposal = Proposal(
            project_id=project_id,
            freelancer_id=user.user_id,
            cover_letter=proposal_data.cover_letter,
            proposed_rate=proposal_data.proposed_rate,
            estimated_duration=proposal_data.estimated_duration
        )
        
        self.db.add(proposal)
        await self.db.commit()
        await self.db.refresh(proposal)
        
        return proposal
    
    async def get_project_proposals(
        self, 
        user: User, 
        project_id: str
    ) -> List[Proposal]:
        """取得專案的所有提案（僅限專案擁有者）"""
        # 驗證專案所有者
        project_result = await self.db.execute(
            select(Project).where(Project.project_id == project_id)
        )
        project = project_result.scalars().first()
        
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
        
        if project.employer_id != user.user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only view proposals for your own projects"
            )
        
        result = await self.db.execute(
            select(Proposal)
            .where(Proposal.project_id == project_id)
            .options(selectinload(Proposal.freelancer))
            .order_by(Proposal.created_at.desc())
        )
        
        return result.scalars().all()
    
    async def update_proposal_status(
        self, 
        user: User, 
        proposal_id: str, 
        status_update: ProposalStatusUpdate
    ) -> Proposal:
        """更新提案狀態（僅限專案擁有者）"""
        result = await self.db.execute(
            select(Proposal).where(Proposal.proposal_id == proposal_id)
        )
        proposal = result.scalars().first()
        
        if not proposal:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Proposal not found"
            )
        
        # 驗證用戶是否為專案擁有者
        project = await self.db.execute(
            select(Project).where(Project.project_id == proposal.project_id)
        )
        project_obj = project.scalars().first()
        
        if project_obj.employer_id != user.user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only update proposals for your own projects"
            )
        
        old_status = proposal.status
        proposal.status = status_update.status
        await self.db.commit()
        await self.db.refresh(proposal)
        
        # Create notification for freelancer
        status_messages = {
            "已接受": "您的提案已被接受！",
            "已拒絕": "您的提案已被拒絕。"
        }
        
        notification_title = "提案狀態更新"
        notification_content = status_messages.get(
            status_update.status, 
            f"您的提案狀態已更新為: {status_update.status}"
        )
        
        notification = Notification(
            user_id=proposal.freelancer_id,
            title=notification_title,
            content=notification_content,
            notification_type="proposal_updated",
            link_url=f"/projects/{proposal.project_id}"
        )
        self.db.add(notification)
        await self.db.commit()
        
        return proposal
    
    async def withdraw_proposal(
        self, 
        user: User, 
        proposal_id: str
    ) -> Proposal:
        """撤回提案（僅限提案者）"""
        result = await self.db.execute(
            select(Proposal).where(Proposal.proposal_id == proposal_id)
        )
        proposal = result.scalars().first()
        
        if not proposal:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Proposal not found"
            )
        
        if proposal.freelancer_id != user.user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only withdraw your own proposals"
            )
        
        await self.db.delete(proposal)
        await self.db.commit()
        
        return proposal
