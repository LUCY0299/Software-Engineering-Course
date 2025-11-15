"""
Recommendation Router - API endpoints for recommendation system

Endpoints:
- GET /recommendations/jobs - Get recommended projects for freelancer
- GET /recommendations/freelancers - Get recommended freelancers for employer
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, get_db
from app.models.user import User, UserRoleEnum
from app.services.recommendation_service import RecommendationService
from pydantic import BaseModel
from datetime import datetime


# Response models
class ProjectRecommendationOut(BaseModel):
    id: str
    title: str
    description: str
    budget: float
    timeline: Optional[str] = None
    status: str
    employer: dict

class JobRecommendationResponse(BaseModel):
    project: ProjectRecommendationOut
    score: float
    matched_skills: list[str]

class FreelancerProfileOut(BaseModel):
    bio: Optional[str] = None
    skills: list[str]

class FreelancerRecommendationOut(BaseModel):
    id: str
    username: str
    email: str
    profile: Optional[FreelancerProfileOut] = None

class FreelancerRecommendationResponse(BaseModel):
    freelancer: FreelancerRecommendationOut
    score: float
    matched_skills: list[str]


router = APIRouter(prefix="/recommendations", tags=["recommendations"])


@router.get("/jobs", response_model=list[JobRecommendationResponse])
async def get_recommended_jobs(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    """
    (Temporarily replaced with dummy data for debugging at router level)
    """
    # Dummy data to test the endpoint at the router level
    fake_project = {
        "id": "router-debug-project-002",
        "title": "ROUTER DEBUG: If you see this, the router is working",
        "description": "This response is sent directly from the router, bypassing the service layer.",
        "budget": 1337.0,
        "timeline": datetime.utcnow().isoformat(),
        "status": "招募中",
        "employer": {"id": "router-debug-employer", "username": "router@debug.com"}
    }

    fake_recommendation = {
        "project": fake_project,
        "score": 101.0,
        "matched_skills": ["Routing", "Debugging"]
    }

    return [fake_recommendation]


@router.get("/freelancers", response_model=list[FreelancerRecommendationResponse])
async def get_recommended_freelancers(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
    project_id: Optional[int] = Query(None),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    """
    Get recommended freelancers for the authenticated employer.

    **Story 5.2 Acceptance Criteria:**
    - Returns recommended freelancers based on employer's project requirements
    - Uses fuzzy matching for skill tags (python-Levenshtein)
    - Considers skill levels and experience
    - Returns freelancers in score order (highest first)

    Query Parameters:
    - project_id: Filter recommendations for specific project (optional)
    - limit: Number of recommendations (default: 10, max: 100)
    - offset: Pagination offset (default: 0)

    Returns:
    - List of freelancers with recommendation scores and matched skills
    """
    # role is an Enum (UserRoleEnum); compare against enum value
    if current_user.role != UserRoleEnum.employer:
        raise HTTPException(
            status_code=403,
            detail="Only employers can access freelancer recommendations"
        )

    service = RecommendationService()
    recommendations = await service.get_recommended_freelancers(
        session=session,
        employer_id=current_user.user_id,
        project_id=project_id,
        limit=limit,
        offset=offset
    )

    return recommendations
