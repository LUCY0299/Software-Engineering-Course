"""
種子數據：初始化預設技能標籤
運行：python -m scripts.seed_skills
"""
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
from app.models import SkillTag

async def seed_skills():
    """建立預設技能標籤"""
    engine = create_async_engine(settings.DATABASE_URL)
    AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    skills = [
        # Programming Languages
        SkillTag(name="Python", category="Programming Languages"),
        SkillTag(name="JavaScript", category="Programming Languages"),
        SkillTag(name="TypeScript", category="Programming Languages"),
        SkillTag(name="Java", category="Programming Languages"),
        SkillTag(name="C++", category="Programming Languages"),
        SkillTag(name="Go", category="Programming Languages"),
        SkillTag(name="Rust", category="Programming Languages"),
        
        # Frontend
        SkillTag(name="React", category="Frontend"),
        SkillTag(name="Vue.js", category="Frontend"),
        SkillTag(name="Angular", category="Frontend"),
        SkillTag(name="CSS", category="Frontend"),
        SkillTag(name="HTML", category="Frontend"),
        
        # Backend
        SkillTag(name="FastAPI", category="Backend"),
        SkillTag(name="Django", category="Backend"),
        SkillTag(name="Node.js", category="Backend"),
        SkillTag(name="Express", category="Backend"),
        SkillTag(name="Flask", category="Backend"),
        
        # Databases
        SkillTag(name="MySQL", category="Databases"),
        SkillTag(name="PostgreSQL", category="Databases"),
        SkillTag(name="MongoDB", category="Databases"),
        SkillTag(name="Redis", category="Databases"),
        
        # DevOps
        SkillTag(name="Docker", category="DevOps"),
        SkillTag(name="Kubernetes", category="DevOps"),
        SkillTag(name="AWS", category="DevOps"),
        SkillTag(name="CI/CD", category="DevOps"),
        
        # Design
        SkillTag(name="UI Design", category="Design"),
        SkillTag(name="UX Design", category="Design"),
        SkillTag(name="Figma", category="Design"),
    ]
    
    async with AsyncSessionLocal() as session:
        for skill in skills:
            session.add(skill)
        await session.commit()
        print(f"✓ 已建立 {len(skills)} 個技能標籤")

if __name__ == "__main__":
    asyncio.run(seed_skills())
