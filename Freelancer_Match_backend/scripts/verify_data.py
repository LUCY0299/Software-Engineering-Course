"""Verify database contents"""
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models.user import User
from app.models.project import Project, Proposal
from app.models.contract import Contract
from app.models.skill import SkillTag
from app.models.message import Message, Notification, ChatRoom

sync_db_url = settings.DATABASE_URL.replace('mysql+aiomysql://', 'mysql+pymysql://')
engine = create_engine(sync_db_url)

with Session(engine) as session:
    print('Database Verification:')
    print('=' * 50)
    print(f'Skills: {session.query(SkillTag).count()}')
    print(f'Users: {session.query(User).count()}')
    print(f'Projects: {session.query(Project).count()}')
    print(f'Proposals: {session.query(Proposal).count()}')
    print(f'Contracts: {session.query(Contract).count()}')
    print(f'Chat Rooms: {session.query(ChatRoom).count()}')
    print(f'Messages: {session.query(Message).count()}')
    print(f'Notifications: {session.query(Notification).count()}')
    print('=' * 50)
    
    freelancers = session.query(User).filter_by(role='freelancer').count()
    employers = session.query(User).filter_by(role='employer').count()
    print(f'Users breakdown:')
    print(f'  - Freelancers: {freelancers}')
    print(f'  - Employers: {employers}')
