"""
Enhanced seed script - populate database with comprehensive sample data for ALL users
"""
import uuid
from datetime import datetime, timedelta
from decimal import Decimal
import sys
import os
import random
import json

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
    # Create sync engine
    sync_db_url = settings.DATABASE_URL.replace("mysql+aiomysql://", "mysql+pymysql://")
    engine = create_engine(sync_db_url, echo=False)
    
    # Reset database
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    
    with Session(engine) as session:
        try:
            # 1. Create Skills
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
            
            skills = {}
            for i, skill_name in enumerate(skill_names):
                skill = SkillTag(tag_id=str(uuid.uuid4()), name=skill_name, category="Development")
                session.add(skill)
                skills[skill_name] = skill
            session.commit()
            print(f"Created {len(skill_names)} skills")
            
            # 2. Create Users (10 freelancers + 10 employers)
            print("Creating users...")
            freelancers = []
            employers = []
            
            # Freelancers
            freelancer_emails = [
                "alice.dev@example.com", "bob.design@example.com", "charlie.mobile@example.com",
                "diana.fullstack@example.com", "eve.backend@example.com", "frank.devops@example.com",
                "grace.ui@example.com", "henry.qa@example.com", "iris.datascience@example.com",
                "jack.ml@example.com"
            ]
            
            for i, email in enumerate(freelancer_emails):
                user = User(user_id=str(uuid.uuid4()), email=email, 
                           password_hash=hash_password("password123"),
                           role=UserRoleEnum.freelancer)
                session.add(user)
                freelancers.append(user)
            
            # Employers
            employer_emails = [
                "startup1@company.com", "startup2@company.com", "techcorp@company.com",
                "innovate@company.com", "future@company.com", "smart@company.com",
                "cloud@company.com", "data@company.com", "mobile@company.com", "web@company.com"
            ]
            
            for i, email in enumerate(employer_emails):
                user = User(user_id=str(uuid.uuid4()), email=email,
                           password_hash=hash_password("password123"),
                           role=UserRoleEnum.employer)
                session.add(user)
                employers.append(user)
            
            session.commit()
            print(f"Created Created {len(freelancers)} freelancers and {len(employers)} employers")
            
            # 3. Create Freelancer Profiles
            print("Creating freelancer profiles...")
            freelancer_profiles = {}
            for freelancer in freelancers:
                profile = FreelancerProfile(profile_id=str(uuid.uuid4()), user_id=freelancer.user_id,
                                           full_name=f"Freelancer {freelancer.email.split('@')[0]}",
                                           bio="Experienced developer")
                session.add(profile)
                freelancer_profiles[freelancer.user_id] = profile
            session.commit()
            print(f"Created {len(freelancers)} freelancer profiles")
            
            # 4. Create Employer Profiles
            print("Creating employer profiles...")
            for employer in employers:
                profile = EmployerProfile(profile_id=str(uuid.uuid4()), user_id=employer.user_id,
                                         company_name=f"Company {employer.email.split('@')[0]}",
                                         company_description="Tech company")
                session.add(profile)
            session.commit()
            print(f"Created {len(employers)} employer profiles")

            # 5. Assign Skills to Freelancers
            print("Assigning skills to freelancers...")
            user_skill_tags = []
            skill_list = list(skills.values())
            for freelancer in freelancers:
                # Retrieve the committed profile to get its ID
                profile = freelancer_profiles[freelancer.user_id]
                num_skills = random.randint(3, 8)
                freelancer_skill_sample = random.sample(skill_list, num_skills)
                
                for skill_tag in freelancer_skill_sample:
                    user_skill = UserSkillTag(
                        profile_id=profile.profile_id,
                        tag_id=skill_tag.tag_id,
                        familiarity_level=random.randint(1, 5)
                    )
                    user_skill_tags.append(user_skill)
            
            session.add_all(user_skill_tags)
            session.commit()
            print(f"Assigned {len(user_skill_tags)} skill tags to freelancers")

            # 6. Create Projects (multiple per employer)
            print("Creating projects...")
            projects = []
            skill_names_list = list(skills.keys())
            for i, employer in enumerate(employers):
                # Each employer gets 3 projects
                for j in range(3):
                    # Add random skills to each project
                    num_project_skills = random.randint(2, 5)
                    required_skills_list = random.sample(skill_names_list, num_project_skills)
                    required_skills_json = json.dumps(required_skills_list)

                    project = Project(
                        project_id=str(uuid.uuid4()),
                        employer_id=employer.user_id,
                        title=f"Project {i*3+j+1}: {', '.join(required_skills_list)}",
                        description=f"This is a project requiring skills in {', '.join(required_skills_list)}. Project description {i*3+j+1}",
                        budget=Decimal(str(5000 + (i*3+j)*1000)),
                        budget_type=WorkType.fixed_price,
                        work_type="remote",
                        status=ProjectStatus.recruiting,
                        required_skills=required_skills_json,
                        created_at=datetime.now() - timedelta(days=30-i*2)
                    )
                    projects.append(project)
            
            session.add_all(projects)
            session.commit()
            print(f"Created {len(projects)} projects with skills")
            
            # 7. Create Proposals (multiple freelancers per project)
            print("Creating proposals...")
            proposals = []
            for i, project in enumerate(projects):
                # 2-3 freelancers apply per project
                for j in range(2):
                    freelancer = freelancers[(i + j) % len(freelancers)]
                    proposal = Proposal(
                        proposal_id=str(uuid.uuid4()),
                        project_id=project.project_id,
                        freelancer_id=freelancer.user_id,
                        proposed_rate=Decimal(str(int(project.budget * Decimal("0.8")) / 100)),
                        estimated_duration="30 days",
                        cover_letter=f"Proposal from {freelancer.email}",
                        status="accepted" if j == 0 else "pending",
                        created_at=datetime.now() - timedelta(days=25-i*2)
                    )
                    session.add(proposal)
                    proposals.append(proposal)
            
            session.commit()
            print(f"Created Created {len(proposals)} proposals")
            
            # 7. Create Contracts (for EVERY accepted proposal)
            print("Creating contracts...")
            contracts = []
            contract_statuses = [
                ContractStatus.in_progress, ContractStatus.negotiating,
                ContractStatus.completed, ContractStatus.freelancer_acceptance_requested
            ]
            
            accepted_proposals = [p for p in proposals if p.status == "accepted"]
            for i, proposal in enumerate(accepted_proposals):
                amount = proposal.project.budget * Decimal("0.8") if proposal.proposed_rate is None else proposal.proposed_rate * Decimal("100")
                contract = Contract(
                    contract_id=str(uuid.uuid4()),
                    proposal_id=proposal.proposal_id,
                    employer_id=proposal.project.employer_id,
                    freelancer_id=proposal.freelancer_id,
                    project_id=proposal.project_id,
                    title=f"Contract: {proposal.project.title}",
                    content=f"Contract terms for {proposal.project.title}",
                    amount=amount,
                    amount_paid=amount * Decimal("0.5") if i % 2 == 0 else Decimal("0"),
                    start_date=datetime.now() + timedelta(days=5),
                    end_date=datetime.now() + timedelta(days=65),
                    status=contract_statuses[i % len(contract_statuses)]
                )
                session.add(contract)
                contracts.append(contract)
            
            session.commit()
            print(f"Created Created {len(contracts)} contracts (from {len(accepted_proposals)} accepted proposals)")
            
            # 8. Create Deliverables
            print("Creating deliverables...")
            deliverable_count = 0
            for contract in contracts:
                for j in range(2):
                    session.add(Deliverable(
                        deliverable_id=str(uuid.uuid4()),
                        contract_id=contract.contract_id,
                        freelancer_id=contract.freelancer_id,
                        title=f"Deliverable {contract.title} - Part {j+1}",
                        description=f"Deliverable description",
                        file_url=f"https://example.com/deliverable_{contract.contract_id}_{j}.zip",
                        status=DeliverableStatus.accepted if j == 0 else DeliverableStatus.pending_acceptance
                    ))
                    deliverable_count += 1
            
            session.commit()
            print(f"Created Created {deliverable_count} deliverables")
            
            # 9. Create Chat Rooms
            print("Creating chat rooms...")
            chat_rooms = []
            
            # Project-based chat rooms
            for i, project in enumerate(projects[:10]):
                room = ChatRoom(
                    id=str(uuid.uuid4()),
                    project_id=project.project_id,
                    name=f"Project {i+1} Discussion",
                    description=f"Chat for project {project.title}"
                )
                session.add(room)
                chat_rooms.append(room)
            
            # Contract-based chat rooms
            for i, contract in enumerate(contracts):
                room = ChatRoom(
                    id=str(uuid.uuid4()),
                    contract_id=contract.contract_id,
                    name=f"Contract {i+1} Discussion",
                    description=f"Chat for contract {contract.title}"
                )
                session.add(room)
                chat_rooms.append(room)
            
            session.commit()
            print(f"Created Created {len(chat_rooms)} chat rooms")
            
            # 10. Create Messages
            print("Creating messages...")
            message_count = 0
            for i, room in enumerate(chat_rooms[:15]):  # Add messages to first 15 rooms
                for j in range(5):
                    sender = freelancers[i % len(freelancers)] if j % 2 == 0 else employers[i % len(employers)]
                    session.add(Message(
                        id=str(uuid.uuid4()),
                        chat_room_id=room.id,
                        sender_id=sender.user_id,
                        content=f"Message {j+1} in room {i+1}",
                        created_at=datetime.now() - timedelta(hours=5-j)
                    ))
                    message_count += 1
            
            session.commit()
            print(f"Created Created {message_count} messages")
            
            # 11. Create Notifications
            print("Creating notifications...")
            notification_count = 0
            
            for i, user in enumerate(freelancers + employers):
                for j in range(3):
                    session.add(Notification(
                        id=str(uuid.uuid4()),
                        user_id=user.user_id,
                        title=f"Notification {j+1}",
                        content=f"You have a new notification",
                        notification_type="new_message",
                        is_read=j > 0,  # First notification is unread
                        created_at=datetime.now() - timedelta(hours=j)
                    ))
                    notification_count += 1
            
            session.commit()
            print(f"Created Created {notification_count} notifications")
            
            print("\n" + "="*80)
            print("Database seeding completed successfully!")
            print("="*80)
            print(f"Summary:")
            print(f"  - Skills: {len(skill_names)}")
            print(f"  - Users: {len(freelancers)} freelancers + {len(employers)} employers")
            print(f"  - Projects: {len(projects)}")
            print(f"  - Proposals: {len(proposals)}")
            print(f"  - Contracts: {len(contracts)} (for all accepted proposals)")
            print(f"  - Deliverables: {deliverable_count}")
            print(f"  - Chat Rooms: {len(chat_rooms)}")
            print(f"  - Messages: {message_count}")
            print(f"  - Notifications: {notification_count}")
            print("\nTest Accounts:")
            print("Freelancers:")
            for email in freelancer_emails[:3]:
                print(f"  - {email}")
            print("Employers:")
            for email in employer_emails[:3]:
                print(f"  - {email}")
            print(f"Password: password123")
            
        except Exception as e:
            session.rollback()
            print(f"Error: {str(e)}")
            raise


if __name__ == "__main__":
    main()
