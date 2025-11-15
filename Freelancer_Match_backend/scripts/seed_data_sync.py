"""
Seed script - populate database with comprehensive sample data (Sync version)
"""
import uuid
from datetime import datetime, timedelta
from decimal import Decimal
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from app.core.database import Base
from app.core.config import settings
from app.models.user import User, UserRoleEnum
from app.models.profile import FreelancerProfile, EmployerProfile
from app.models.skill import SkillTag, UserSkillTag
from app.models.project import Project, ProjectSkillTag, Proposal, WorkType, ProjectStatus
from app.models.contract import Contract, Deliverable, ContractStatus, DeliverableStatus
from app.models.message import ChatRoom, ChatRoomParticipant, Message, Notification, MessageType
from app.core.security import hash_password


def main():
    # Create sync engine (convert async URL to sync)
    sync_db_url = settings.DATABASE_URL.replace("mysql+aiomysql://", "mysql+pymysql://")
    engine = create_engine(sync_db_url, echo=False)
    
    # Reset database
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    
    with Session(engine) as session:
        try:
            # 1. Skills
            print("Creating skills...")
            skill_names = [
                "React", "Vue.js", "Angular", "JavaScript", "TypeScript", "CSS", "HTML5", "Svelte",
                "Python", "Node.js", "Java", "C#", "Go", "Rust", "PHP", "Ruby",
                "SQL", "MongoDB", "PostgreSQL", "MySQL", "Redis", "Firebase", "Elasticsearch",
                "Docker", "Kubernetes", "AWS", "Azure", "GCP", "Terraform", "Jenkins",
                "React Native", "Flutter", "iOS Swift", "Kotlin", "Android",
                "Machine Learning", "TensorFlow", "Data Analysis", "Pandas", "NumPy",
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
                skill = SkillTag(tag_id=str(uuid.uuid4()), name=name, category=categories.get(name, "General"))
                session.add(skill)
                skills.append(skill)
            session.commit()
            print(f"✓ Created {len(skills)} skills")
            
            # 2. Users
            print("Creating users...")
            users = []
            for email in ["alice.dev@example.com", "bob.design@example.com", "charlie.mobile@example.com",
                          "diana.fullstack@example.com", "eve.backend@example.com", "frank.data@example.com",
                          "grace.devops@example.com", "henry.qa@example.com", "ivy.frontend@example.com",
                          "jack.architect@example.com"]:
                user = User(user_id=str(uuid.uuid4()), email=email, password_hash=hash_password("password123"), 
                           role=UserRoleEnum.freelancer, is_active=True)
                session.add(user)
                users.append(user)
            
            for email in ["startup1@company.com", "startup2@company.com", "techcorp@company.com",
                          "innovation@company.com", "solutions@company.com", "digital@company.com",
                          "cloud@company.com", "mobile@company.com", "data@company.com", "future@company.com"]:
                user = User(user_id=str(uuid.uuid4()), email=email, password_hash=hash_password("password123"), 
                           role=UserRoleEnum.employer, is_active=True)
                session.add(user)
                users.append(user)
            session.commit()
            print(f"✓ Created {len(users)} users")
            
            # 3. Freelancer Profiles
            print("Creating freelancer profiles...")
            freelance_users = [u for u in users if u.role == UserRoleEnum.freelancer]
            freelancer_data = [
                {"name": "Alice Johnson", "bio": "Full-stack developer with 5+ years", "skills": [0, 1, 8, 13]},
                {"name": "Bob Chen", "bio": "UI/UX Designer and Frontend", "skills": [0, 5, 6, 7]},
                {"name": "Charlie Wu", "bio": "Mobile app developer", "skills": [23, 24, 25, 26]},
                {"name": "Diana Lee", "bio": "Full-stack engineer", "skills": [8, 9, 14, 29, 30]},
                {"name": "Eve Martinez", "bio": "Backend architect", "skills": [8, 9, 14, 15, 31]},
                {"name": "Frank Wang", "bio": "Data scientist", "skills": [8, 36, 37, 38, 39]},
                {"name": "Grace Liu", "bio": "DevOps engineer", "skills": [29, 30, 31, 32, 33]},
                {"name": "Henry Zhang", "bio": "QA specialist", "skills": [13, 41, 42, 9, 4]},
                {"name": "Ivy Chen", "bio": "Frontend expert", "skills": [1, 4, 5, 6, 40]},
                {"name": "Jack Robinson", "bio": "Software architect", "skills": [8, 9, 16, 17, 40, 41]}
            ]
            
            for i, user in enumerate(freelance_users):
                data = freelancer_data[i]
                profile = FreelancerProfile(profile_id=str(uuid.uuid4()), user_id=user.user_id, full_name=data["name"],
                                           bio=data["bio"], phone=f"+886-91{1000000 + i*100000}",
                                           avatar_url=f"https://api.example.com/avatars/freelancer{i}.jpg")
                session.add(profile)
                for skill_idx in data["skills"]:
                    if skill_idx < len(skills):
                        session.add(UserSkillTag(user_skill_tag_id=str(uuid.uuid4()), profile_id=profile.profile_id,
                                                tag_id=skills[skill_idx].tag_id, familiarity_level=min(5, 3 + (skill_idx % 3))))
            session.commit()
            print(f"✓ Created 10 freelancer profiles")
            
            # 4. Employer Profiles
            print("Creating employer profiles...")
            employer_users = [u for u in users if u.role == UserRoleEnum.employer]
            employer_data = [
                {"company": "TechStartup Inc", "desc": "Innovative fintech"},
                {"company": "CloudSoft Solutions", "desc": "Cloud infrastructure"},
                {"company": "DataDrive Analytics", "desc": "Big data analytics"},
                {"company": "MobileFirst Corp", "desc": "Mobile apps"},
                {"company": "WebFlow Design", "desc": "Web design"},
                {"company": "EnterpriseSoft Ltd", "desc": "Enterprise software"},
                {"company": "InnovateLab", "desc": "R&D lab"},
                {"company": "EcoApp Ventures", "desc": "Green tech"},
                {"company": "HealthTech Innovations", "desc": "Healthcare tech"},
                {"company": "FutureTech Research", "desc": "Advanced tech"}
            ]
            
            for i, user in enumerate(employer_users):
                data = employer_data[i]
                profile = EmployerProfile(profile_id=str(uuid.uuid4()), user_id=user.user_id, company_name=data["company"],
                                         company_description=data["desc"], phone=f"+886-2-{10000000 + i*100000}",
                                         avatar_url=f"https://api.example.com/logos/company{i}.jpg")
                session.add(profile)
            session.commit()
            print(f"✓ Created 10 employer profiles")
            
            # 5. Projects
            print("Creating projects...")
            projects = []
            for i in range(30):
                employer = employer_users[i % len(employer_users)]
                project = Project(project_id=str(uuid.uuid4()), employer_id=employer.user_id,
                                title=f"Project {i+1}", description=f"Description {i+1}",
                                budget=Decimal(str(5000 + i*1500)), budget_type=[WorkType.fixed_price, WorkType.hourly, WorkType.contract][i % 3],
                                work_type=["remote", "hybrid", "onsite"][i % 3], location=["Taipei", "Remote"][i % 2],
                                status=[ProjectStatus.recruiting, ProjectStatus.in_progress, ProjectStatus.completed][i % 3],
                                start_date=datetime.now() + timedelta(days=5+i), deadline=datetime.now() + timedelta(days=35+i))
                session.add(project)
                projects.append(project)
                for j in range(3 + (i % 3)):
                    session.add(ProjectSkillTag(project_skill_tag_id=str(uuid.uuid4()), project_id=project.project_id,
                                               tag_id=skills[(i + j) % len(skills)].tag_id))
            session.commit()
            print(f"✓ Created 30 projects")
            
            # 6. Proposals
            print("Creating proposals...")
            proposals = []
            for i in range(50):
                proposal = Proposal(proposal_id=str(uuid.uuid4()), project_id=projects[i % len(projects)].project_id,
                                   freelancer_id=freelance_users[i % len(freelance_users)].user_id,
                                   cover_letter=f"Proposal {i+1}", proposed_rate=Decimal(str(50 + (i % 60)*10)),
                                   estimated_duration=f"{2 + (i % 8)} weeks", attachments='["resume.pdf"]',
                                   status=["pending", "pending", "accepted", "rejected", "withdrawn"][i % 5])
                session.add(proposal)
                proposals.append(proposal)
            session.commit()
            print(f"✓ Created 50 proposals")
            
            # 7. Contracts
            print("Creating contracts...")
            contracts = []
            accepted_proposals = [p for p in proposals if p.status == "accepted"][:15]
            for i, proposal in enumerate(accepted_proposals):
                contract = Contract(contract_id=str(uuid.uuid4()), proposal_id=proposal.proposal_id,
                                   employer_id=proposal.project.employer_id, freelancer_id=proposal.freelancer_id,
                                   project_id=proposal.project_id, title=f"Contract {i+1}", content="Terms",
                                   amount=Decimal(str(10000 + i*2000)), amount_paid=Decimal(str(5000 if i < 5 else 0)),
                                   start_date=datetime.now() + timedelta(days=5), end_date=datetime.now() + timedelta(days=65),
                                   status=[ContractStatus.in_progress, ContractStatus.negotiating, ContractStatus.completed][i % 3])
                session.add(contract)
                contracts.append(contract)
            session.commit()
            print(f"✓ Created 15 contracts")
            
            # 8. Deliverables
            print("Creating deliverables...")
            for i, contract in enumerate(contracts):
                for j in range(2):
                    session.add(Deliverable(deliverable_id=str(uuid.uuid4()), contract_id=contract.contract_id,
                                           freelancer_id=contract.freelancer_id, title=f"Deliverable {i}_{j}",
                                           description="Deliverable", file_url=f"https://example.com/{i}_{j}.zip",
                                           status=[DeliverableStatus.accepted, DeliverableStatus.pending_acceptance][i % 2]))
            session.commit()
            print(f"✓ Created 20 deliverables")
            
            # 9. Chat Rooms
            print("Creating chat rooms...")
            chat_rooms = []
            for i in range(10):
                room = ChatRoom(id=str(uuid.uuid4()), project_id=projects[i].project_id, name=f"Chat {i}", description="Chat")
                session.add(room)
                chat_rooms.append(room)
            for i in range(min(15, len(contracts))):
                room = ChatRoom(id=str(uuid.uuid4()), contract_id=contracts[i].contract_id, name=f"Chat {i+10}", description="Chat")
                session.add(room)
                chat_rooms.append(room)
            session.commit()
            
            for room in chat_rooms:
                user_set = set()
                if room.project_id:
                    user_set.add(room.project.employer_id)
                if room.contract_id:
                    user_set.add(room.contract.employer_id)
                    user_set.add(room.contract.freelancer_id)
                for user_id in user_set:
                    session.add(ChatRoomParticipant(id=str(uuid.uuid4()), chat_room_id=room.id, user_id=user_id))
            session.commit()
            print(f"✓ Created 25 chat rooms")
            
            # 10. Messages
            print("Creating messages...")
            for i in range(100):
                session.add(Message(id=str(uuid.uuid4()), chat_room_id=chat_rooms[i % len(chat_rooms)].id,
                                   sender_id=users[i % len(users)].user_id, content=f"Message {i+1}",
                                   message_type=MessageType.TEXT, created_at=datetime.now() - timedelta(hours=100-i)))
            session.commit()
            print(f"✓ Created 100 messages")
            
            # 11. Notifications
            print("Creating notifications...")
            for i in range(50):
                session.add(Notification(id=str(uuid.uuid4()), user_id=users[i % len(users)].user_id,
                                        title=f"Notif {i+1}", content=f"Content {i+1}", notification_type="message",
                                        link_url=f"/notif/{i+1}", is_read=i < 20))
            session.commit()
            print(f"✓ Created 50 notifications")
            
            print("\n" + "="*60)
            print("✅ Success! Database populated with comprehensive test data:")
            print("="*60)
            print("- 48 skills")
            print("- 20 users (10 freelancers + 10 employers)")
            print("- 30 projects")
            print("- 50 proposals")
            print("- 15 contracts")
            print("- 20 deliverables")
            print("- 25 chat rooms")
            print("- 100 messages")
            print("- 50 notifications")
            print("="*60)
            
        except Exception as e:
            print(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()
            raise
        finally:
            session.close()


if __name__ == "__main__":
    main()
