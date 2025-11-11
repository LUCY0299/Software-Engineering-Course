"""
Recommendation Service for Freelancer Match Platform

Provides intelligent recommendations for:
1. Project recommendations for freelancers based on skills
2. Freelancer recommendations for employers based on project requirements
"""

from typing import List, Optional, Tuple
from datetime import datetime, timedelta
from sqlalchemy import select, and_, or_, desc, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
import Levenshtein

from app.models.project import Project, ProjectSkillRequirement
from app.models.profile import Profile, UserSkill
from app.models.contract import Contract
from app.models.user import User


class RecommendationService:
    """Service for generating intelligent recommendations"""

    # Skill matching threshold (0-100, where 100 is exact match)
    SKILL_MATCH_THRESHOLD = 60

    # Recommendation algorithm weights
    WEIGHT_SKILL_MATCH = 0.5  # 50% based on skill match
    WEIGHT_RECENCY = 0.3  # 30% based on project recency
    WEIGHT_RELEVANCE = 0.2  # 20% based on user's experience

    @staticmethod
    def _fuzzy_match_skill(skill1: str, skill2: str) -> float:
        """
        Calculate fuzzy match score between two skills using Levenshtein distance.

        Args:
            skill1: First skill name
            skill2: Second skill name

        Returns:
            Match score from 0 to 100 (100 = exact match)
        """
        # Normalize skills to lowercase
        s1 = skill1.lower().strip()
        s2 = skill2.lower().strip()

        # Check for exact match
        if s1 == s2:
            return 100.0

        # Calculate Levenshtein distance
        max_length = max(len(s1), len(s2))
        if max_length == 0:
            return 0.0

        distance = Levenshtein.distance(s1, s2)
        similarity = (max_length - distance) / max_length * 100
        return similarity

    @staticmethod
    def _calculate_skill_match_score(
        freelancer_skills: List[Tuple[str, int]], 
        project_required_skills: List[Tuple[str, int]]
    ) -> Tuple[float, List[str]]:
        """
        Calculate skill match score between freelancer and project.

        Args:
            freelancer_skills: List of (skill_name, familiarity_level) tuples
            project_required_skills: List of (skill_name, required_level) tuples

        Returns:
            Tuple of (match_score: 0-100, matched_skills: list of matched skill names)
        """
        if not project_required_skills:
            return 100.0, []

        matched_skills = []
        total_match_score = 0.0
        matched_count = 0

        # For each required skill, find best match from freelancer's skills
        for req_skill, req_level in project_required_skills:
            best_match_score = 0.0
            best_skill_name = None

            # Find the best matching freelancer skill
            for free_skill, free_level in freelancer_skills:
                match_score = RecommendationService._fuzzy_match_skill(req_skill, free_skill)

                # Consider familiarity level match
                level_match = 1.0 if free_level >= req_level else (free_level / max(req_level, 1))
                weighted_score = (match_score * 0.7 + level_match * 100 * 0.3)

                if weighted_score > best_match_score:
                    best_match_score = weighted_score
                    best_skill_name = free_skill

            # Only count as matched if score exceeds threshold
            if best_match_score >= RecommendationService.SKILL_MATCH_THRESHOLD:
                matched_skills.append(best_skill_name)
                total_match_score += best_match_score
                matched_count += 1

        # Calculate average match score
        avg_match_score = (total_match_score / matched_count) if matched_count > 0 else 0.0

        # Adjust score based on match percentage
        match_percentage = (matched_count / len(project_required_skills)) * 100
        final_score = (avg_match_score * 0.6 + match_percentage * 0.4)

        return final_score, matched_skills

    @staticmethod
    def _calculate_recency_score(project_created_at: datetime) -> float:
        """
        Calculate recency score (newer projects score higher).

        Args:
            project_created_at: Project creation timestamp

        Returns:
            Recency score from 0 to 100
        """
        now = datetime.utcnow()
        days_old = (now - project_created_at).days

        # Score decreases over time: 100 for today, decreasing to 0 after 30 days
        if days_old <= 0:
            return 100.0
        elif days_old >= 30:
            return 0.0
        else:
            return (30 - days_old) / 30 * 100

    @staticmethod
    def _calculate_relevance_score(
        freelancer_id: int,
        project_category: Optional[str]
    ) -> float:
        """
        Calculate relevance score based on freelancer's past experience.

        Args:
            freelancer_id: Freelancer user ID
            project_category: Project category

        Returns:
            Relevance score from 0 to 100
        """
        # Base relevance score
        return 50.0  # Neutral score; can be enhanced with more data

    async def get_recommended_projects(
        self,
        session: AsyncSession,
        freelancer_id: int,
        limit: int = 10,
        offset: int = 0
    ) -> List[dict]:
        """
        Get recommended projects for a freelancer based on skills.

        Args:
            session: Database session
            freelancer_id: Freelancer user ID
            limit: Maximum number of recommendations
            offset: Pagination offset

        Returns:
            List of recommended projects with scores
        """
        # Get freelancer's skills
        freelancer_skills_result = await session.execute(
            select(UserSkill)
            .where(UserSkill.user_id == freelancer_id)
            .selectinload(UserSkill)
        )
        freelancer_skills_db = freelancer_skills_result.scalars().all()
        freelancer_skills = [(skill.skill_name, skill.familiarity_level) for skill in freelancer_skills_db]

        if not freelancer_skills:
            # Return recent projects if freelancer has no skills
            result = await session.execute(
                select(Project)
                .where(Project.status == "open")
                .order_by(desc(Project.created_at))
                .limit(limit)
                .offset(offset)
                .selectinload(Project.employer)
                .selectinload(Project.skill_requirements)
            )
            projects = result.scalars().unique().all()
            return [
                {
                    "project": {
                        "id": p.id,
                        "title": p.title,
                        "description": p.description,
                        "budget": p.budget,
                        "timeline": p.timeline,
                        "status": p.status,
                        "employer": {"id": p.employer.id, "username": p.employer.username},
                        "skills": [sr.skill_name for sr in p.skill_requirements],
                    },
                    "score": 50.0,  # Neutral score
                    "matched_skills": [],
                }
                for p in projects
            ]

        # Get open projects with skill requirements
        result = await session.execute(
            select(Project)
            .where(Project.status == "open")
            .selectinload(Project.employer)
            .selectinload(Project.skill_requirements)
        )
        projects = result.scalars().unique().all()

        # Calculate recommendation scores
        recommendations = []
        for project in projects:
            # Skip if freelancer is the employer
            if project.employer_id == freelancer_id:
                continue

            # Skip if freelancer already has a contract for this project
            contract_result = await session.execute(
                select(Contract).where(
                    and_(
                        Contract.project_id == project.id,
                        Contract.freelancer_id == freelancer_id
                    )
                )
            )
            if contract_result.scalars().first():
                continue

            # Get project's skill requirements
            project_required_skills = [
                (sr.skill_name, sr.required_level) for sr in project.skill_requirements
            ]

            # Calculate scores
            skill_match_score, matched_skills = RecommendationService._calculate_skill_match_score(
                freelancer_skills, project_required_skills
            )
            recency_score = RecommendationService._calculate_recency_score(project.created_at)
            relevance_score = RecommendationService._calculate_relevance_score(freelancer_id, None)

            # Calculate weighted final score
            final_score = (
                skill_match_score * RecommendationService.WEIGHT_SKILL_MATCH +
                recency_score * RecommendationService.WEIGHT_RECENCY +
                relevance_score * RecommendationService.WEIGHT_RELEVANCE
            )

            # Only include if meets minimum skill threshold
            if skill_match_score >= RecommendationService.SKILL_MATCH_THRESHOLD or skill_match_score == 0:
                recommendations.append({
                    "project": {
                        "id": project.id,
                        "title": project.title,
                        "description": project.description,
                        "budget": project.budget,
                        "timeline": project.timeline,
                        "status": project.status,
                        "employer": {"id": project.employer.id, "username": project.employer.username},
                        "skills": [sr.skill_name for sr in project.skill_requirements],
                    },
                    "score": round(final_score, 2),
                    "matched_skills": matched_skills,
                })

        # Sort by score (descending) and apply pagination
        recommendations.sort(key=lambda x: x["score"], reverse=True)
        return recommendations[offset : offset + limit]

    async def get_recommended_freelancers(
        self,
        session: AsyncSession,
        employer_id: int,
        project_id: Optional[int] = None,
        limit: int = 10,
        offset: int = 0
    ) -> List[dict]:
        """
        Get recommended freelancers for an employer based on project requirements.

        Args:
            session: Database session
            employer_id: Employer user ID
            project_id: Optional specific project ID to get recommendations for
            limit: Maximum number of recommendations
            offset: Pagination offset

        Returns:
            List of recommended freelancers with scores
        """
        # Get employer's projects (or specific project)
        if project_id:
            project_result = await session.execute(
                select(Project)
                .where(Project.id == project_id)
                .selectinload(Project.skill_requirements)
            )
            project = project_result.scalars().first()
            if not project:
                return []
            projects = [project]
        else:
            # Get all active projects from employer
            result = await session.execute(
                select(Project)
                .where(Project.employer_id == employer_id)
                .selectinload(Project.skill_requirements)
            )
            projects = result.scalars().unique().all()

        if not projects:
            return []

        # Get required skills from employer's projects
        all_required_skills = []
        for project in projects:
            all_required_skills.extend([
                (sr.skill_name, sr.required_level) for sr in project.skill_requirements
            ])

        if not all_required_skills:
            # Return random freelancers if no specific skills required
            result = await session.execute(
                select(User)
                .where(User.role == "freelancer")
                .selectinload(User.profile)
                .selectinload(User.skills)
                .limit(limit)
                .offset(offset)
            )
            freelancers = result.scalars().unique().all()
            return [
                {
                    "freelancer": {
                        "id": f.id,
                        "username": f.username,
                        "email": f.email,
                        "profile": {
                            "bio": f.profile.bio if f.profile else None,
                            "skills": [s.skill_name for s in f.skills],
                        } if f.profile else None,
                    },
                    "score": 50.0,
                    "matched_skills": [],
                }
                for f in freelancers
            ]

        # Get all freelancers with skills
        result = await session.execute(
            select(User)
            .where(User.role == "freelancer")
            .selectinload(User.profile)
            .selectinload(User.skills)
        )
        freelancers = result.scalars().unique().all()

        # Calculate recommendation scores
        recommendations = []
        for freelancer in freelancers:
            # Skip if already has contract for any of these projects
            contract_result = await session.execute(
                select(func.count(Contract.id)).where(
                    and_(
                        Contract.project_id.in_([p.id for p in projects]),
                        Contract.freelancer_id == freelancer.id
                    )
                )
            )
            if contract_result.scalar() > 0:
                continue

            # Get freelancer's skills
            freelancer_skills = [
                (skill.skill_name, skill.familiarity_level) for skill in freelancer.skills
            ]

            # Calculate scores
            skill_match_score, matched_skills = RecommendationService._calculate_skill_match_score(
                freelancer_skills, all_required_skills
            )
            relevance_score = RecommendationService._calculate_relevance_score(freelancer.id, None)

            # Calculate weighted final score
            final_score = (
                skill_match_score * RecommendationService.WEIGHT_SKILL_MATCH +
                relevance_score * RecommendationService.WEIGHT_RELEVANCE +
                50.0 * 0.3  # Neutral recency for freelancer profiles
            )

            recommendations.append({
                "freelancer": {
                    "id": freelancer.id,
                    "username": freelancer.username,
                    "email": freelancer.email,
                    "profile": {
                        "bio": freelancer.profile.bio if freelancer.profile else None,
                        "skills": [s.skill_name for s in freelancer.skills],
                    } if freelancer.profile else None,
                },
                "score": round(final_score, 2),
                "matched_skills": matched_skills,
            })

        # Sort by score (descending) and apply pagination
        recommendations.sort(key=lambda x: x["score"], reverse=True)
        return recommendations[offset : offset + limit]
