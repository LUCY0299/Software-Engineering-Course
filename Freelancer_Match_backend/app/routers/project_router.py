from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.services.project_service import ProjectService, ProposalService
from app.schemas.project_schema import (
    ProjectCreate, ProjectUpdate, ProjectOut,
    ProposalCreate, ProposalStatusUpdate, ProposalOut
)
from typing import List

router = APIRouter(
    prefix="/projects",
    tags=["Projects"]
)

# ========== PROJECT ENDPOINTS ==========

@router.post("", response_model=ProjectOut, status_code=status.HTTP_201_CREATED)
async def create_project(
    project_data: ProjectCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """建立新專案（僅限僱主）"""
    service = ProjectService(db)
    project = await service.create_project(current_user, project_data)
    return project

@router.get("/my", response_model=List[ProjectOut])
async def get_my_projects(
    skip: int = 0,
    limit: int = 20,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """取得當前僱主的所有專案"""
    service = ProjectService(db)
    projects = await service.get_my_projects(current_user, skip, limit)
    return projects

@router.get("", response_model=List[ProjectOut])
async def get_projects(
    skip: int = 0,
    limit: int = 20,
    status_filter: str = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """取得可用專案列表（自由工作者使用）"""
    service = ProjectService(db)
    projects = await service.get_projects(current_user, skip, limit, status_filter)
    return projects

@router.get("/{project_id}", response_model=ProjectOut)
async def get_project(
    project_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """取得特定專案詳情"""
    service = ProjectService(db)
    project = await service.get_project(project_id)
    return project

@router.put("/{project_id}", response_model=ProjectOut)
async def update_project(
    project_id: str,
    update_data: ProjectUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """更新專案（僅限專案擁有者）"""
    service = ProjectService(db)
    project = await service.update_project(current_user, project_id, update_data)
    return project

# ========== PROPOSAL ENDPOINTS ==========

@router.post("/{project_id}/proposals", response_model=ProposalOut, status_code=status.HTTP_201_CREATED)
async def submit_proposal(
    project_id: str,
    proposal_data: ProposalCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """提交提案（自由工作者）"""
    service = ProposalService(db)
    proposal = await service.submit_proposal(current_user, project_id, proposal_data)
    return proposal

@router.get("/{project_id}/proposals", response_model=List[ProposalOut])
async def get_project_proposals(
    project_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """取得專案的所有提案（僱主用）"""
    service = ProposalService(db)
    proposals = await service.get_project_proposals(current_user, project_id)
    return proposals

# 獨立的提案路由
proposal_router = APIRouter(
    prefix="/proposals",
    tags=["Proposals"]
)

@proposal_router.patch("/{proposal_id}/status", response_model=ProposalOut)
async def update_proposal_status(
    proposal_id: str,
    status_update: ProposalStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """更新提案狀態（僱主用）"""
    service = ProposalService(db)
    proposal = await service.update_proposal_status(current_user, proposal_id, status_update)
    return proposal

@proposal_router.delete("/{proposal_id}", status_code=status.HTTP_204_NO_CONTENT)
async def withdraw_proposal(
    proposal_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """撤回提案（自由工作者用）"""
    service = ProposalService(db)
    await service.withdraw_proposal(current_user, proposal_id)
    return None
