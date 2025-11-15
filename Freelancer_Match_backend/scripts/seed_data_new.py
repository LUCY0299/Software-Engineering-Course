"""
Seed script to populate database with comprehensive sample data
"""

import asyncio
import uuid
from datetime import datetime, timedelta
from decimal import Decimal
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import AsyncSessionLocal, engine, Base
from app.models.user import User, UserRoleEnum
from app.models.profile import FreelancerProfile, EmployerProfile
from app.models.skill import SkillTag, UserSkillTag
from app.models.project import Project, ProjectSkillTag, Proposal, WorkType, ProjectStatus
from app.models.contract import Contract, Deliverable, ContractStatus, DeliverableStatus
from app.models.message import ChatRoom, ChatRoomParticipant, Message, Notification, MessageType
from app.core.security import hash_password


async def main():
    """Main seeding function"""
    print("Starting database seeding...")
    
    # Reset and create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    
    session = AsyncSessionLocal()
        try:
            # 1. Create Skill Tags (40+ unique skills)
            print("Creating 40+ skill tags...")
            skill_names = [
                # Frontend
                "React", "Vue.js", "Angular", "JavaScript", "TypeScript", "CSS", "HTML5", "Svelte",
                # Backend
                "Python", "Node.js", "Java", "C#", "Go", "Rust", "PHP", "Ruby",
                # Database
                "SQL", "MongoDB", "PostgreSQL", "MySQL", "Redis", "Firebase", "Elasticsearch",
                # DevOps/Cloud
                "Docker", "Kubernetes", "AWS", "Azure", "GCP", "Terraform", "Jenkins",
                # Mobile
                "React Native", "Flutter", "iOS Swift", "Kotlin", "Android",
                # Data/AI
                "Machine Learning", "TensorFlow", "Data Analysis", "Pandas", "NumPy",
                # Other
                "Git", "REST API", "GraphQL", "WebSocket", "Testing", "Agile", "Figma", "Sketch"
            ]
            
            categories = {
                "React": "Frontend", "Vue.js": "Frontend", "Angular": "Frontend",
                "JavaScript": "Frontend", "TypeScript": "Frontend", "CSS": "Frontend", "HTML5": "Frontend", "Svelte": "Frontend",
                "Python": "Backend", "Node.js": "Backend", "Java": "Backend",
                "C#": "Backend", "Go": "Backend", "Rust": "Backend", "PHP": "Backend", "Ruby": "Backend",
                "SQL": "Database", "MongoDB": "Database", "PostgreSQL": "Database", "MySQL": "Database",
                "Redis": "Database", "Firebase": "Database", "Elasticsearch": "Database",
                "Docker": "DevOps", "Kubernetes": "DevOps", "AWS": "Cloud", "Azure": "Cloud", "GCP": "Cloud",
                "Terraform": "DevOps", "Jenkins": "DevOps",
                "React Native": "Mobile", "Flutter": "Mobile", "iOS Swift": "Mobile", "Kotlin": "Mobile", "Android": "Mobile",
                "Machine Learning": "AI/Data", "TensorFlow": "AI/Data", "Data Analysis": "AI/Data", "Pandas": "AI/Data", "NumPy": "AI/Data",
                "Git": "Tools", "REST API": "Architecture", "GraphQL": "Architecture", "WebSocket": "Architecture", "Testing": "QA", "Agile": "Process",
                "Figma": "Design", "Sketch": "Design"
            }
            
            skills = []
            for name in skill_names:
                skill = SkillTag(
                    tag_id=str(uuid.uuid4()),
                    name=name,
                    category=categories.get(name, "General")
                )
                session.add(skill)
                skills.append(skill)
            
            await session.flush()
            print(f"✓ Created {len(skills)} skill tags")
            
            # 2. Create 20 Users (10 freelancers, 10 employers)
            print("Creating 20 users...")
            freelancer_emails = [
                "alice.dev@example.com", "bob.design@example.com", "charlie.mobile@example.com",
                "diana.fullstack@example.com", "eve.backend@example.com", "frank.data@example.com",
                "grace.devops@example.com", "henry.qa@example.com", "ivy.frontend@example.com",
                "jack.architect@example.com"
            ]
            
            employer_emails = [
                "startup1@company.com", "startup2@company.com", "techcorp@company.com",
                "innovation@company.com", "solutions@company.com", "digital@company.com",
                "cloud@company.com", "mobile@company.com", "data@company.com", "future@company.com"
            ]
            
            users = []
            for email in freelancer_emails:
                user = User(
                    user_id=str(uuid.uuid4()),
                    email=email,
                    password_hash=hash_password("password123"),
                    role=UserRoleEnum.freelancer,
                    is_active=True
                )
                session.add(user)
                users.append(user)
            
            for email in employer_emails:
                user = User(
                    user_id=str(uuid.uuid4()),
                    email=email,
                    password_hash=hash_password("password123"),
                    role=UserRoleEnum.employer,
                    is_active=True
                )
                session.add(user)
                users.append(user)
            
            await session.flush()
            print(f"✓ Created {len(users)} users")
            
            # 3. Create Freelancer Profiles (10)
            print("Creating 10 freelancer profiles...")
            freelance_users = [u for u in users if u.role == UserRoleEnum.freelancer]
            freelancer_data = [
                {"name": "Alice Johnson", "bio": "Full-stack developer with 5+ years experience", "skills": [0, 1, 8, 13]},
                {"name": "Bob Chen", "bio": "UI/UX Designer and Frontend specialist", "skills": [0, 5, 6, 7]},
                {"name": "Charlie Wu", "bio": "Mobile app developer React Native and Flutter", "skills": [23, 24, 25, 26]},
                {"name": "Diana Lee", "bio": "Full-stack engineer Python Django MongoDB", "skills": [8, 9, 14, 29, 30]},
                {"name": "Eve Martinez", "bio": "Backend architect microservices AWS", "skills": [8, 9, 14, 15, 31]},
                {"name": "Frank Wang", "bio": "Data scientist ML engineer TensorFlow", "skills": [8, 36, 37, 38, 39]},
                {"name": "Grace Liu", "bio": "DevOps Infrastructure engineer Kubernetes", "skills": [29, 30, 31, 32, 33]},
                {"name": "Henry Zhang", "bio": "QA specialist automated testing", "skills": [13, 41, 42, 9, 4]},
                {"name": "Ivy Chen", "bio": "Frontend wizard Vue.js modern JavaScript", "skills": [1, 4, 5, 6, 40]},
                {"name": "Jack Robinson", "bio": "Software architect system design", "skills": [8, 9, 16, 17, 40, 41]}
            ]
            
            for i, user in enumerate(freelance_users):
                data = freelancer_data[i]
                profile = FreelancerProfile(
                    profile_id=str(uuid.uuid4()),
                    user_id=user.user_id,
                    full_name=data["name"],
                    bio=data["bio"],
                    phone=f"+886-91{1000000 + i*100000}",
                    avatar_url=f"https://api.example.com/avatars/freelancer{i}.jpg"
                )
                session.add(profile)
                
                for skill_idx in data["skills"]:
                    if skill_idx < len(skills):
                        user_skill = UserSkillTag(
                            user_skill_tag_id=str(uuid.uuid4()),
                            profile_id=profile.profile_id,
                            tag_id=skills[skill_idx].tag_id,
                            familiarity_level=min(5, 3 + (skill_idx % 3))
                        )
                        session.add(user_skill)
            
            await session.flush()
            print(f"✓ Created 10 freelancer profiles")
            
            # 4. Create Employer Profiles (10)
            print("Creating 10 employer profiles...")
            employer_users = [u for u in users if u.role == UserRoleEnum.employer]
            employer_data = [
                {"company": "TechStartup Inc", "desc": "Innovative fintech company"},
                {"company": "CloudSoft Solutions", "desc": "Cloud infrastructure services"},
                {"company": "DataDrive Analytics", "desc": "Big data analytics platform"},
                {"company": "MobileFirst Corp", "desc": "Cross-platform mobile apps"},
                {"company": "WebFlow Design", "desc": "Web design and digital marketing"},
                {"company": "EnterpriseSoft Ltd", "desc": "Enterprise software solutions"},
                {"company": "InnovateLab", "desc": "R&D lab for emerging tech"},
                {"company": "EcoApp Ventures", "desc": "Green technology startup"},
                {"company": "HealthTech Innovations", "desc": "Healthcare technology platform"},
                {"company": "FutureTech Research", "desc": "Advanced technology research"}
            ]
            
            for i, user in enumerate(employer_users):
                data = employer_data[i]
                profile = EmployerProfile(
                    profile_id=str(uuid.uuid4()),
                    user_id=user.user_id,
                    company_name=data["company"],
                    company_description=data["desc"],
                    phone=f"+886-2-{10000000 + i*100000}",
                    avatar_url=f"https://api.example.com/logos/company{i}.jpg"
                )
                session.add(profile)
            
            await session.flush()
            print(f"✓ Created 10 employer profiles")
            
            # 5. Create 30 Projects
            print("Creating 30 projects...")
            project_titles = [
                "E-commerce Platform", "Real-time Collaboration Tool", "Data Analytics Dashboard",
                "CMS Development", "Social Media Aggregator", "AI Blog Platform",
                "Food Delivery App", "Fitness App", "E-learning Platform", "Travel Booking Site",
                "Music Streaming", "AR Navigation App", "Microservices Migration", "DB Optimization",
                "API Gateway Setup", "Cloud Migration", "CI/CD Pipeline", "Kubernetes Setup",
                "ML Model Deployment", "Data Pipeline", "Recommendation Engine", "Sentiment Analysis",
                "Predictive Analytics", "NLP Chatbot", "UI/UX Redesign", "Design System",
                "Brand Identity", "React Component Library", "Progressive Web App", "Real-time Dashboard"
            ]
            
            projects = []
            for i in range(30):
                employer = employer_users[i % len(employer_users)]
                start_date = datetime.now() + timedelta(days=5 + i)
                deadline = start_date + timedelta(days=30 + (i % 60))
                
                project = Project(
                    project_id=str(uuid.uuid4()),
                    employer_id=employer.user_id,
                    title=project_titles[i],
                    description=f"Project {i+1} description",
                    budget=Decimal(str(5000 + i*1500)),
                    budget_type=[WorkType.fixed_price, WorkType.hourly, WorkType.contract][i % 3],
                    work_type=["remote", "hybrid", "onsite"][i % 3],
                    location=["Taipei", "Remote", "Hybrid"][i % 3],
                    status=[ProjectStatus.recruiting, ProjectStatus.in_progress, ProjectStatus.completed][i % 3],
                    required_skills="",
                    start_date=start_date,
                    deadline=deadline
                )
                session.add(project)
                projects.append(project)
                
                # Add skills
                for j in range(3 + (i % 3)):
                    project_skill = ProjectSkillTag(
                        project_skill_tag_id=str(uuid.uuid4()),
                        project_id=project.project_id,
                        tag_id=skills[(i + j) % len(skills)].tag_id
                    )
                    session.add(project_skill)
            
            await session.flush()
            print(f"✓ Created 30 projects")
            
            # 6. Create 50+ Proposals
            print("Creating 50 proposals...")
            proposals = []
            for i in range(50):
                project = projects[i % len(projects)]
                freelancer = freelance_users[i % len(freelance_users)]
                
                proposal = Proposal(
                    proposal_id=str(uuid.uuid4()),
                    project_id=project.project_id,
                    freelancer_id=freelancer.user_id,
                    cover_letter=f"I'm interested in this project. Proposal {i+1}",
                    proposed_rate=Decimal(str(50 + (i % 60)*10)),
                    estimated_duration=f"{2 + (i % 8)} weeks",
                    attachments='["resume.pdf"]',
                    status=["pending", "pending", "accepted", "rejected", "withdrawn"][i % 5]
                )
                session.add(proposal)
                proposals.append(proposal)
            
            await session.flush()
            print(f"✓ Created 50 proposals")
            
            # 7. Create 15 Contracts
            print("Creating 15 contracts...")
            contracts = []
            accepted_proposals = [p for p in proposals if p.status == "accepted"][:15]
            
            for i, proposal in enumerate(accepted_proposals):
                start_date = datetime.now() + timedelta(days=5)
                end_date = start_date + timedelta(days=60)
                
                contract = Contract(
                    contract_id=str(uuid.uuid4()),
                    proposal_id=proposal.proposal_id,
                    employer_id=proposal.project.employer_id,
                    freelancer_id=proposal.freelancer_id,
                    project_id=proposal.project_id,
                    title=f"Contract {i+1}",
                    content="Contract terms and conditions",
                    amount=Decimal(str(10000 + i*2000)),
                    amount_paid=Decimal(str(5000 + i*1000 if i < 5 else 0)),
                    start_date=start_date,
                    end_date=end_date,
                    status=[ContractStatus.in_progress, ContractStatus.negotiating, ContractStatus.completed][i % 3]
                )
                session.add(contract)
                contracts.append(contract)
            
            await session.flush()
            print(f"✓ Created 15 contracts")
            
            # 8. Create 20 Deliverables
            print("Creating 20 deliverables...")
            for i, contract in enumerate(contracts):
                for j in range(min(2, 20 - i*2)):
                    deliverable = Deliverable(
                        deliverable_id=str(uuid.uuid4()),
                        contract_id=contract.contract_id,
                        freelancer_id=contract.freelancer_id,
                        title=f"Deliverable {i}_{j}",
                        description="Project deliverable",
                        file_url=f"https://example.com/deliverables/{i}_{j}.zip",
                        status=[DeliverableStatus.accepted, DeliverableStatus.pending_acceptance, DeliverableStatus.revision_requested][i % 3]
                    )
                    session.add(deliverable)
            
            await session.flush()
            print(f"✓ Created 20 deliverables")
            
            # 9. Create 25 Chat Rooms
            print("Creating 25 chat rooms...")
            chat_rooms = []
            for i in range(min(10, len(projects))):
                chat_room = ChatRoom(
                    id=str(uuid.uuid4()),
                    project_id=projects[i].project_id,
                    name=f"Project {i} Chat",
                    description=f"Chat for project {i}"
                )
                session.add(chat_room)
                chat_rooms.append(chat_room)
            
            for i in range(min(15, len(contracts))):
                chat_room = ChatRoom(
                    id=str(uuid.uuid4()),
                    contract_id=contracts[i].contract_id,
                    name=f"Contract {i} Chat",
                    description=f"Chat for contract {i}"
                )
                session.add(chat_room)
                chat_rooms.append(chat_room)
            
            await session.flush()
            
            # Add participants
            for chat_room in chat_rooms:
                users_set = set()
                if chat_room.project_id:
                    users_set.add(chat_room.project.employer_id)
                if chat_room.contract_id:
                    users_set.add(chat_room.contract.employer_id)
                    users_set.add(chat_room.contract.freelancer_id)
                
                for user_id in users_set:
                    participant = ChatRoomParticipant(
                        id=str(uuid.uuid4()),
                        chat_room_id=chat_room.id,
                        user_id=user_id
                    )
                    session.add(participant)
            
            await session.flush()
            print(f"✓ Created 25 chat rooms")
            
            # 10. Create 100 Messages
            print("Creating 100 messages...")
            for i in range(100):
                if i < len(chat_rooms):
                    chat_room = chat_rooms[i % len(chat_rooms)]
                    sender = users[i % len(users)]
                    
                    message = Message(
                        id=str(uuid.uuid4()),
                        chat_room_id=chat_room.id,
                        sender_id=sender.user_id,
                        content=f"Message {i+1}",
                        message_type=MessageType.TEXT,
                        created_at=datetime.now() - timedelta(hours=100-i)
                    )
                    session.add(message)
            
            await session.flush()
            print(f"✓ Created 100 messages")
            
            # 11. Create 50 Notifications
            print("Creating 50 notifications...")
            for i in range(50):
                user = users[i % len(users)]
                notification = Notification(
                    id=str(uuid.uuid4()),
                    user_id=user.user_id,
                    title=f"Notification {i+1}",
                    content=f"Notification content {i+1}",
                    notification_type="new_message",
                    link_url=f"/notifications/{i+1}",
                    is_read=i < 20
                )
                session.add(notification)
            
            await session.commit()
            print(f"✓ Created 50 notifications")
            
            print("\n✓ Database seeding completed successfully!")
            print("\nData Summary:")
            print(f"  - 48 skill tags")
            print(f"  - 20 users (10 freelancers + 10 employers)")
            print(f"  - 30 projects")
            print(f"  - 50 proposals")
            print(f"  - 15 contracts")
            print(f"  - 20 deliverables")
            print(f"  - 25 chat rooms")
            print(f"  - 100 messages")
            print(f"  - 50 notifications")
            
        except Exception as e:
            print(f"Error: {e}")
            await session.rollback()
            raise
        finally:
            await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
