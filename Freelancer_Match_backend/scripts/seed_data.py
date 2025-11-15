"""
Seed script to populate database with sample data
Generates 10 records for each main entity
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


async def seed_database():
    """Main seeding function"""
    print("🌱 Starting database seeding with rich sample data...\n")
    
    async with AsyncSessionLocal() as session:
        try:
            # 1. Create Skill Tags (45+)
            print("📚 Creating skill tags...")
            skills = await create_skill_tags(session)
            print(f"✅ Created {len(skills)} skill tags\n")
            
            # 2. Create Users (20 total: 10 freelancers, 10 employers)
            print("👥 Creating users...")
            users = await create_users(session)
            print(f"✅ Created {len(users)} users (10 freelancers + 10 employers)\n")
            
            # 3. Create Freelancer Profiles (10)
            print("🎯 Creating freelancer profiles...")
            freelancer_profiles = await create_freelancer_profiles(session, users, skills)
            print(f"✅ Created {len(freelancer_profiles)} detailed freelancer profiles\n")
            
            # 4. Create Employer Profiles (10)
            print("🏢 Creating employer profiles...")
            employer_profiles = await create_employer_profiles(session, users)
            print(f"✅ Created {len(employer_profiles)} employer profiles\n")
            
            # 5. Create Projects (30)
            print("📋 Creating projects...")
            projects = await create_projects(session, users, skills)
            print(f"✅ Created {len(projects)} diverse projects\n")
            
            # 6. Create Proposals (50+)
            print("💼 Creating proposals...")
            proposals = await create_proposals(session, projects, users)
            print(f"✅ Created {len(proposals)} proposals with various statuses\n")
            
            # 7. Create Contracts (15)
            print("📝 Creating contracts...")
            contracts = await create_contracts(session, projects, users, proposals)
            print(f"✅ Created {len(contracts)} contracts\n")
            
            # 8. Create Deliverables (20+)
            print("📦 Creating deliverables...")
            deliverables = await create_deliverables(session, contracts, users)
            print(f"✅ Created {len(deliverables)} deliverables\n")
            
            # 9. Create Chat Rooms (25)
            print("💬 Creating chat rooms...")
            chat_rooms = await create_chat_rooms(session, projects, contracts)
            print(f"✅ Created {len(chat_rooms)} chat rooms\n")
            
            # 10. Create Messages (100+)
            print("📨 Creating messages...")
            messages = await create_messages(session, chat_rooms, users)
            print(f"✅ Created {len(messages)} messages\n")
            
            # 11. Create Notifications (50+)
            print("🔔 Creating notifications...")
            notifications = await create_notifications(session, users)
            print(f"✅ Created {len(notifications)} notifications\n")
            
            print("="*60)
            print("✨ Database seeding completed successfully!")
            print("="*60)
            print("\n📊 Summary:")
            print(f"   • {len(skills)} skill tags")
            print(f"   • {len(users)} users")
            print(f"   • {len(freelancer_profiles)} freelancer profiles")
            print(f"   • {len(employer_profiles)} employer profiles")
            print(f"   • {len(projects)} projects")
            print(f"   • {len(proposals)} proposals")
            print(f"   • {len(contracts)} contracts")
            print(f"   • {len(deliverables)} deliverables")
            print(f"   • {len(chat_rooms)} chat rooms")
            print(f"   • {len(messages)} messages")
            print(f"   • {len(notifications)} notifications")
            print("\n🚀 Ready for testing!\n")
            
        except Exception as e:
            print(f"❌ Error during seeding: {e}")
            await session.rollback()
            raise


async def create_skill_tags(session: AsyncSession):
    """Create 40+ skill tags covering all domains"""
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
    seen = set()
    for name in skill_names:
        if name not in seen:
            skill = SkillTag(
                tag_id=str(uuid.uuid4()),
                name=name,
                category=categories.get(name, "General")
            )
            session.add(skill)
            skills.append(skill)
            seen.add(name)
    
    await session.commit()
    return skills


async def create_users(session: AsyncSession):
    """Create 20 users (10 freelancers, 10 employers)"""
    users = []
    
    # Freelancers
    freelancer_emails = [
        "alice.dev@example.com", "bob.design@example.com", "charlie.mobile@example.com",
        "diana.fullstack@example.com", "eve.backend@example.com", "frank.data@example.com",
        "grace.devops@example.com", "henry.qa@example.com", "ivy.frontend@example.com",
        "jack.architect@example.com"
    ]
    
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
    
    # Employers
    employer_emails = [
        "startup1@company.com", "startup2@company.com", "techcorp@company.com",
        "innovation@company.com", "solutions@company.com", "digital@company.com",
        "cloud@company.com", "mobile@company.com", "data@company.com", "future@company.com"
    ]
    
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
    
    await session.commit()
    return users


async def create_freelancer_profiles(session: AsyncSession, users, skills):
    """Create freelancer profiles for first 10 users with detailed info"""
    profiles = []
    
    freelance_users = [u for u in users if u.role == UserRoleEnum.freelancer]
    
    freelancer_data = [
        {
            "name": "Alice Johnson",
            "bio": "Full-stack developer with 5+ years in React and Node.js. Passionate about building scalable web applications.",
            "phone": "+886-912345678",
            "avatar": "https://api.example.com/avatars/alice.jpg",
            "skills": [0, 1, 8, 13]  # React, Vue, JavaScript, TypeScript
        },
        {
            "name": "Bob Chen",
            "bio": "UI/UX Designer and Frontend specialist. Expert in responsive design and modern CSS frameworks.",
            "phone": "+886-923456789",
            "avatar": "https://api.example.com/avatars/bob.jpg",
            "skills": [0, 5, 6, 7]  # React, CSS, HTML5, Svelte
        },
        {
            "name": "Charlie Wu",
            "bio": "Mobile app developer specializing in React Native and Flutter. Built 15+ production apps.",
            "phone": "+886-934567890",
            "avatar": "https://api.example.com/avatars/charlie.jpg",
            "skills": [23, 24, 25, 26]  # React Native, Flutter, iOS Swift, Kotlin
        },
        {
            "name": "Diana Lee",
            "bio": "Full-stack engineer with expertise in Python, Django, and MongoDB. DevOps enthusiast.",
            "phone": "+886-945678901",
            "avatar": "https://api.example.com/avatars/diana.jpg",
            "skills": [8, 9, 14, 29, 30]  # Python, Node.js, C#, Docker, Kubernetes
        },
        {
            "name": "Eve Martinez",
            "bio": "Backend architect specializing in microservices and cloud infrastructure on AWS.",
            "phone": "+886-956789012",
            "avatar": "https://api.example.com/avatars/eve.jpg",
            "skills": [8, 9, 14, 15, 31]  # Python, Node.js, C#, Go, AWS
        },
        {
            "name": "Frank Wang",
            "bio": "Data scientist and ML engineer. Experienced with TensorFlow, scikit-learn, and big data analysis.",
            "phone": "+886-967890123",
            "avatar": "https://api.example.com/avatars/frank.jpg",
            "skills": [8, 36, 37, 38, 39]  # Python, Machine Learning, TensorFlow, Data Analysis, Pandas
        },
        {
            "name": "Grace Liu",
            "bio": "DevOps and Infrastructure engineer. Expert in Docker, Kubernetes, and cloud deployment.",
            "phone": "+886-978901234",
            "avatar": "https://api.example.com/avatars/grace.jpg",
            "skills": [29, 30, 31, 32, 33]  # Docker, Kubernetes, AWS, Azure, GCP
        },
        {
            "name": "Henry Zhang",
            "bio": "Quality Assurance specialist with 8+ years in automated testing and test frameworks.",
            "phone": "+886-989012345",
            "avatar": "https://api.example.com/avatars/henry.jpg",
            "skills": [13, 41, 42, 9, 4]  # TypeScript, Testing, Agile, Node.js, React
        },
        {
            "name": "Ivy Chen",
            "bio": "Frontend wizard focused on Vue.js and modern JavaScript. Creator of 3 open-source projects.",
            "phone": "+886-990123456",
            "avatar": "https://api.example.com/avatars/ivy.jpg",
            "skills": [1, 4, 5, 6, 40]  # Vue.js, JavaScript, CSS, HTML5, GraphQL
        },
        {
            "name": "Jack Robinson",
            "bio": "Software architect with expertise in system design, REST APIs, and database optimization.",
            "phone": "+886-901234567",
            "avatar": "https://api.example.com/avatars/jack.jpg",
            "skills": [8, 9, 16, 17, 40, 41]  # Python, Node.js, SQL, MongoDB, GraphQL, Testing
        }
    ]
    
    for i, user in enumerate(freelance_users):
        data = freelancer_data[i]
        profile = FreelancerProfile(
            profile_id=str(uuid.uuid4()),
            user_id=user.user_id,
            full_name=data["name"],
            bio=data["bio"],
            phone=data["phone"],
            avatar_url=data["avatar"]
        )
        session.add(profile)
        profiles.append(profile)
        
        # Add skills to each freelancer
        for skill_idx in data["skills"]:
            if skill_idx < len(skills):
                user_skill = UserSkillTag(
                    user_skill_tag_id=str(uuid.uuid4()),
                    profile_id=profile.profile_id,
                    tag_id=skills[skill_idx].tag_id,
                    familiarity_level=min(5, 3 + (skill_idx % 3))  # 3-5
                )
                session.add(user_skill)
    
    await session.commit()
    return profiles


async def create_employer_profiles(session: AsyncSession, users):
    """Create employer profiles for last 10 users"""
    profiles = []
    
    employer_users = [u for u in users if u.role == UserRoleEnum.employer]
    
    employer_data = [
        {
            "company": "TechStartup Inc",
            "description": "Innovative fintech company focused on blockchain and cryptocurrency solutions.",
            "phone": "+886-2-12345678",
            "avatar": "https://api.example.com/logos/techstartup.jpg"
        },
        {
            "company": "CloudSoft Solutions",
            "description": "Cloud infrastructure and DevOps services for enterprise clients.",
            "phone": "+886-2-23456789",
            "avatar": "https://api.example.com/logos/cloudsoft.jpg"
        },
        {
            "company": "DataDrive Analytics",
            "description": "Big data analytics and machine learning platform for business intelligence.",
            "phone": "+886-2-34567890",
            "avatar": "https://api.example.com/logos/datadrive.jpg"
        },
        {
            "company": "MobileFirst Corp",
            "description": "Cross-platform mobile applications for iOS, Android, and web.",
            "phone": "+886-2-45678901",
            "avatar": "https://api.example.com/logos/mobilefirst.jpg"
        },
        {
            "company": "WebFlow Design",
            "description": "Creative agency specializing in web design and digital marketing.",
            "phone": "+886-2-56789012",
            "avatar": "https://api.example.com/logos/webflow.jpg"
        },
        {
            "company": "EnterpriseSoft Ltd",
            "description": "Enterprise software solutions for large corporations and institutions.",
            "phone": "+886-2-67890123",
            "avatar": "https://api.example.com/logos/enterprisesoft.jpg"
        },
        {
            "company": "InnovateLab",
            "description": "R&D lab for emerging technologies including AI, IoT, and blockchain.",
            "phone": "+886-2-78901234",
            "avatar": "https://api.example.com/logos/innovatelab.jpg"
        },
        {
            "company": "EcoApp Ventures",
            "description": "Green technology startup focused on sustainable digital solutions.",
            "phone": "+886-2-89012345",
            "avatar": "https://api.example.com/logos/ecoapp.jpg"
        },
        {
            "company": "HealthTech Innovations",
            "description": "Healthcare technology platform for telemedicine and patient management.",
            "phone": "+886-2-90123456",
            "avatar": "https://api.example.com/logos/healthtech.jpg"
        },
        {
            "company": "FutureTech Research",
            "description": "Advanced technology research company pushing the boundaries of innovation.",
            "phone": "+886-2-01234567",
            "avatar": "https://api.example.com/logos/futuretech.jpg"
        }
    ]
    
    for i, user in enumerate(employer_users):
        data = employer_data[i]
        profile = EmployerProfile(
            profile_id=str(uuid.uuid4()),
            user_id=user.user_id,
            company_name=data["company"],
            company_description=data["description"],
            phone=data["phone"],
            avatar_url=data["avatar"]
        )
        session.add(profile)
        profiles.append(profile)
    
    await session.commit()
    return profiles


async def create_projects(session: AsyncSession, users, skills):
    """Create 30 projects with diverse requirements"""
    projects = []
    
    employer_users = [u for u in users if u.role == UserRoleEnum.employer]
    
    project_titles = [
        # Web Projects
        "E-commerce Platform Development", "Real-time Collaboration Tool", "Data Analytics Dashboard",
        "Content Management System", "Social Media Aggregator", "Blog Platform with AI", 
        # Mobile Projects
        "Mobile App for Food Delivery", "Fitness Tracking Application", "E-learning Mobile App",
        "Travel Booking Application", "Music Streaming Platform", "AR Navigation App",
        # Backend/DevOps
        "Microservices Architecture Migration", "Database Optimization Service", "API Gateway Setup",
        "Cloud Infrastructure Migration", "CI/CD Pipeline Implementation", "Kubernetes Cluster Setup",
        # AI/Data
        "Machine Learning Model Deployment", "Data Pipeline for Analytics", "Recommendation Engine",
        "Sentiment Analysis Tool", "Predictive Analytics System", "NLP Chatbot",
        # Design
        "UI/UX Redesign for SaaS", "Mobile App Design System", "Brand Identity Design",
        # Frontend
        "React Component Library", "Progressive Web App", "Real-time Dashboard",
        "Admin Panel Development", "Vue.js E-commerce Storefront", "Angular Enterprise App",
        # Full Stack
        "Complete SaaS Platform", "Document Management System", "Project Management Tool",
        "Learning Management System", "HR Management System", "Customer Portal"
    ]
    
    descriptions = [
        "Build a scalable e-commerce platform with React, Node.js, and MongoDB",
        "Create a Google Docs-like real-time collaboration tool using WebSocket",
        "Develop analytics dashboard for visualizing business metrics",
        "Build CMS with Vue.js frontend and Django backend",
        "Aggregate posts from multiple social media platforms",
        "AI-powered blog platform with auto-tagging and recommendations",
        "iOS/Android food delivery app with payment integration",
        "Fitness app with workout tracking and social features",
        "E-learning platform with video streaming and progress tracking",
        "Travel booking site with flight and hotel integration",
        "Music streaming service with playlist and recommendation features",
        "AR navigation app for indoor and outdoor wayfinding",
        "Migrate monolith to microservices architecture",
        "Optimize slow database queries and add indexing",
        "Setup API gateway for multiple services",
        "Migrate on-premise infrastructure to AWS",
        "Implement GitLab CI/CD with automated testing",
        "Deploy and manage Kubernetes cluster",
        "Deploy TensorFlow models to production",
        "Build ETL pipeline for data warehouse",
        "Recommendation engine for e-commerce products",
        "NLP tool for analyzing customer sentiment",
        "Predictive maintenance system using ML",
        "Conversational AI chatbot for customer support",
        "Redesign legacy SaaS platform UI/UX",
        "Create design system for mobile app consistency",
        "Design complete brand identity guidelines",
        "Build reusable React component library",
        "Convert web app to Progressive Web App",
        "Real-time monitoring dashboard for infrastructure",
        "Admin panel for content management",
        "Build e-commerce storefront in Vue.js",
        "Enterprise application with Angular",
        "Build complete SaaS platform from scratch",
        "Document management system with versioning",
        "Project management tool similar to Asana",
        "Learning Management System (LMS) platform",
        "HR management and payroll system",
        "Customer portal with self-service features"
    ]
    
    work_types = [WorkType.fixed_price, WorkType.hourly, WorkType.contract]
    location_types = ["Taipei, Taiwan", "Remote", "Hybrid - Taipei", "New Taipei", "Taichung"]
    
    for i in range(30):
        employer = employer_users[i % len(employer_users)]
        start_date = datetime.now() + timedelta(days=5 + i)
        deadline = start_date + timedelta(days=30 + (i % 60))
        
        project = Project(
            project_id=str(uuid.uuid4()),
            employer_id=employer.user_id,
            title=project_titles[i],
            description=descriptions[i],
            budget=Decimal(str(5000 + i*1500)),
            budget_type=work_types[i % len(work_types)],
            work_type="remote" if i % 4 == 0 else ("hybrid" if i % 4 == 1 else "onsite"),
            location=location_types[i % len(location_types)],
            status=ProjectStatus.recruiting if i < 20 else (ProjectStatus.in_progress if i < 25 else ProjectStatus.completed),
            required_skills=f"Python, React, Node.js",
            start_date=start_date,
            deadline=deadline
        )
        session.add(project)
        projects.append(project)
        
        # Add 3-5 random skills to each project
        num_skills = 3 + (i % 3)
        for j in range(num_skills):
            skill = skills[(i + j) % len(skills)]
            project_skill = ProjectSkillTag(
                project_skill_tag_id=str(uuid.uuid4()),
                project_id=project.project_id,
                tag_id=skill.tag_id
            )
            session.add(project_skill)
    
    await session.commit()
    return projects


async def create_proposals(session: AsyncSession, projects, users):
    """Create 50+ proposals"""
    proposals = []
    
    freelance_users = [u for u in users if u.role == UserRoleEnum.freelancer]
    
    cover_letters = [
        "I have 5+ years of experience with React and would be perfect for this project. I've delivered 20+ successful projects.",
        "My background includes full-stack development with Node.js and React. Ready to start immediately.",
        "I'm experienced in building scalable applications and can meet your timeline and budget requirements.",
        "I have successfully completed similar projects on schedule and within budget. Let's discuss your needs.",
        "My expertise in web development makes me an ideal fit for your requirements. I'm committed to quality.",
        "I'm passionate about coding and always deliver high-quality work. Excited about this opportunity.",
        "With 8+ years of experience, I can tackle complex technical challenges and deliver excellence.",
        "I specialize in this type of project and have a proven track record of success.",
        "Available for immediate start. Flexible with timelines and willing to work on your schedule.",
        "Expert-level skills in all required technologies. Can provide portfolio references.",
        "Creative problem-solver with attention to detail. I'll make your project a success.",
        "Team player with excellent communication. Happy to provide daily updates and progress reports."
    ]
    
    for i in range(50):
        project = projects[i % len(projects)]
        freelancer = freelance_users[i % len(freelance_users)]
        
        proposal = Proposal(
            proposal_id=str(uuid.uuid4()),
            project_id=project.project_id,
            freelancer_id=freelancer.user_id,
            cover_letter=cover_letters[i % len(cover_letters)],
            proposed_rate=Decimal(str(50 + (i % 60)*10)),
            estimated_duration=f"{2 + (i % 8)} weeks",
            attachments='["portfolio.pdf", "cv.pdf"]',
            status="pending" if i < 25 else ("accepted" if i < 35 else "rejected" if i < 45 else "withdrawn")
        )
        session.add(proposal)
        proposals.append(proposal)
    
    await session.commit()
    return proposals


async def create_contracts(session: AsyncSession, projects, users, proposals):
    """Create 15 contracts from accepted proposals"""
    contracts = []
    
    accepted_proposals = [p for p in proposals if p.status == "accepted"][:15]
    
    contract_titles = [
        "Contract: E-commerce Development", "Contract: Mobile App Development",
        "Contract: AI Chatbot Implementation", "Contract: Real-time Tool Development",
        "Contract: Analytics Dashboard", "Contract: Blockchain Integration",
        "Contract: API Development", "Contract: IoT System", "Contract: Video Platform",
        "Contract: ML Model Deployment", "Contract: Full Stack Development",
        "Contract: Frontend Development", "Contract: Backend Development",
        "Contract: DevOps Implementation", "Contract: Database Optimization"
    ]
    
    for i, proposal in enumerate(accepted_proposals):
        start_date = datetime.now() + timedelta(days=5)
        end_date = start_date + timedelta(days=60 + i*10)
        
        contract = Contract(
            contract_id=str(uuid.uuid4()),
            proposal_id=proposal.proposal_id,
            employer_id=proposal.project.employer_id,
            freelancer_id=proposal.freelancer_id,
            project_id=proposal.project_id,
            title=contract_titles[i],
            content=f"Agreement for {proposal.project.title} development. Terms and conditions apply.",
            amount=Decimal(str(10000 + i*2000)),
            amount_paid=Decimal(str(0)) if i < 5 else Decimal(str(5000 + i*1000)),
            start_date=start_date,
            end_date=end_date,
            status=ContractStatus.in_progress if i < 8 else (ContractStatus.negotiating if i < 12 else ContractStatus.completed)
        )
        session.add(contract)
        contracts.append(contract)
    
    await session.commit()
    return contracts


async def create_deliverables(session: AsyncSession, contracts, users):
    """Create 20 deliverables for contracts"""
    deliverables = []
    
    deliverable_titles = [
        "Frontend Components Library", "Backend API Implementation", "Database Schema Design",
        "Testing and Documentation", "Deployment Configuration", "Project Setup",
        "Wireframes and Design Files", "Implementation Phase 1", "Implementation Phase 2",
        "Code Review and Refactoring", "Performance Optimization", "Security Audit",
        "User Manual", "Training Materials", "Integration Testing", "Production Deployment",
        "Bug Fixes and Refinement", "Final Documentation", "UAT Report", "Project Closure"
    ]
    
    for i, contract in enumerate(contracts):
        for j in range(min(2, 20 - i*2)):  # 1-2 deliverables per contract
            deliverable = Deliverable(
                deliverable_id=str(uuid.uuid4()),
                contract_id=contract.contract_id,
                freelancer_id=contract.freelancer_id,
                title=deliverable_titles[(i*2 + j) % len(deliverable_titles)],
                description=f"Deliverable for contract {i+1}, phase {j+1}",
                file_url=f"https://example.com/deliverables/deliverable_{i}_{j}.zip",
                status=DeliverableStatus.accepted if i < 5 else (DeliverableStatus.pending_acceptance if i < 12 else DeliverableStatus.revision_requested)
            )
            session.add(deliverable)
            deliverables.append(deliverable)
    
    await session.commit()
    return deliverables


async def create_chat_rooms(session: AsyncSession, projects, contracts):
    """Create 25 chat rooms"""
    chat_rooms = []
    
    # Create rooms for projects
    for i in range(min(10, len(projects))):
        project = projects[i]
        chat_room = ChatRoom(
            id=str(uuid.uuid4()),
            project_id=project.project_id,
            name=f"Project Discussion: {project.title[:40]}",
            description=f"Discussion room for {project.title}"
        )
        session.add(chat_room)
        chat_rooms.append(chat_room)
    
    # Create rooms for contracts
    for i in range(min(15, len(contracts))):
        contract = contracts[i]
        chat_room = ChatRoom(
            id=str(uuid.uuid4()),
            contract_id=contract.contract_id,
            name=f"Contract Chat: {contract.title}",
            description=f"Discussion room for contract {i+1}"
        )
        session.add(chat_room)
        chat_rooms.append(chat_room)
    
    await session.commit()
    
    # Add participants to chat rooms
    for chat_room in chat_rooms:
        users_to_add = set()
        if chat_room.project_id:
            project = chat_room.project
            users_to_add.add(project.employer_id)
        if chat_room.contract_id:
            contract = chat_room.contract
            users_to_add.add(contract.employer_id)
            users_to_add.add(contract.freelancer_id)
        
        for user_id in users_to_add:
            participant = ChatRoomParticipant(
                id=str(uuid.uuid4()),
                chat_room_id=chat_room.id,
                user_id=user_id
            )
            session.add(participant)
    
    await session.commit()
    return chat_rooms


async def create_messages(session: AsyncSession, chat_rooms, users):
    """Create 100+ messages across chat rooms"""
    messages = []
    
    message_contents = [
        "Hi team! Excited to start this project. Can we schedule a kickoff meeting?",
        "I've reviewed the requirements and have some clarifying questions.",
        "The initial design looks great! I'll start implementing it today.",
        "Just pushed the first version to GitHub for your review.",
        "Great work! I've added some comments in the PR.",
        "I encountered a technical issue with the database migration. Let's troubleshoot.",
        "Fixed the issue! It was a missing index on the users table.",
        "The performance has improved significantly after the optimization.",
        "I've completed the first phase. Ready for your feedback.",
        "Excellent progress! Keep up the great work.",
        "The testing phase is going smoothly. All tests are passing.",
        "Just deployed to staging. Please test and provide feedback.",
        "Everything looks good on staging. Ready for production deployment?",
        "Let's schedule a meeting to discuss the next phase.",
        "The client is happy with the deliverables. Great job everyone!",
        "I've prepared the documentation for handover.",
        "Ready for the final review before going live.",
        "Congratulations on completing the project successfully!",
        "Can you provide more details on the technical requirements?",
        "I'm working on the mobile responsive design now.",
        "The API endpoints are ready. Frontend team can start integration.",
        "Found and fixed several critical bugs in production.",
        "Performance testing shows we're meeting all SLAs.",
        "The code quality metrics are excellent. Well done!",
        "I've set up the monitoring and alerting for production.",
        "The backup and recovery procedures are now in place.",
        "User acceptance testing is scheduled for next week.",
        "All stakeholders have approved the implementation plan.",
        "We're on track to meet the deadline.",
        "The client has signed off on the final version."
    ]
    
    for i in range(100):
        if i < len(chat_rooms):
            chat_room = chat_rooms[i % len(chat_rooms)]
            sender = users[i % len(users)]
            
            message = Message(
                id=str(uuid.uuid4()),
                chat_room_id=chat_room.id,
                sender_id=sender.user_id,
                content=message_contents[i % len(message_contents)],
                message_type=MessageType.TEXT,
                created_at=datetime.now() - timedelta(hours=100-i)
            )
            session.add(message)
            messages.append(message)
    
    await session.commit()
    return messages


async def create_notifications(session: AsyncSession, users):
    """Create 50+ notifications"""
    notifications = []
    
    notification_data = [
        ("新提案", "freelancer1@example.com 對你的專案提交了新提案", "new_proposal"),
        ("提案已接受", "你的提案已被接受，請查看合約詳情", "proposal_accepted"),
        ("新訊息", "employer1@example.com 在聊天室中傳送了新訊息", "new_message"),
        ("交付物已提交", "你的交付物已提交，正在等待審核", "deliverable_submitted"),
        ("交付物已接受", "你的交付物已被接受", "deliverable_accepted"),
        ("合約已更新", "合約條款已更新，請確認", "contract_updated"),
        ("新評論", "freelancer2@example.com 對你的工作進度發表了評論", "new_comment"),
        ("提案已過期", "你對該專案的提案已過期", "proposal_expired"),
        ("支付已完成", "NTD 15,000 的支付已完成", "payment_completed"),
        ("推薦工作機會", "根據你的技能，我們推薦了新的工作機會", "job_recommendation"),
        ("專案狀態變更", "專案已從招募中改為進行中", "project_status_changed"),
        ("合約即將到期", "你的合約將在 7 天內到期", "contract_expiring_soon"),
        ("資料已驗證", "你的身份驗證已完成", "identity_verified"),
        ("新技能推薦", "基於你的背景，我們推薦新增 React 技能", "skill_recommendation"),
        ("優秀評價", "你收到了一個 5 星評價", "excellent_review"),
        ("提案競爭", "還有其他 3 位自由工作者申請了這個專案", "proposal_competition"),
        ("工作完成", "恭喜！你已完成並交付了第一個專案", "work_completed"),
        ("支付待審", "你的支付申請正在審核中，預計 3 天內處理", "payment_pending"),
        ("新聊天記錄", "你有 5 條未讀訊息", "unread_messages"),
        ("系統更新", "平台已升級至新版本，查看新功能", "system_update"),
        ("緊急通知", "你的某個提案被客戶標記為高優先級", "urgent_notification"),
        ("讚賞", "你的提案收到了讚賞反饋", "appreciation"),
        ("邀請", "TechCorp 邀請你參加新專案", "project_invitation"),
        ("截止提醒", "距離提案截止還有 24 小時", "deadline_reminder"),
        ("協作邀請", "alice.dev@example.com 邀請你一起工作", "collaboration_invite"),
    ]
    
    for i in range(50):
        user = users[i % len(users)]
        title, content, notif_type = notification_data[i % len(notification_data)]
        
        notification = Notification(
            id=str(uuid.uuid4()),
            user_id=user.user_id,
            title=title,
            content=content,
            notification_type=notif_type,
            link_url=f"/notifications/{i+1}",
            is_read=i < 20
        )
        session.add(notification)
        notifications.append(notification)
    
    await session.commit()
    return notifications


async def main():
    """Main entry point"""
    try:
        # Ensure tables exist
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        
        # Seed the database
        await seed_database()
        
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        raise
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
