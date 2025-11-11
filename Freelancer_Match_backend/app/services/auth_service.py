from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.user import User, UserRoleEnum
from app.schemas.user_schema import UserCreate
from app.core.security import hash_password, verify_password, create_access_token
from fastapi import HTTPException, status

class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def register_user(self, user_data: UserCreate) -> User:
        """註冊新用戶"""
        # 檢查用戶是否已存在
        result = await self.db.execute(select(User).where(User.email == user_data.email))
        existing_user = result.scalars().first()
        
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # 驗證角色
        try:
            role = UserRoleEnum(user_data.role)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid role. Must be 'Freelancer' or 'Employer'"
            )
        
        # 建立新用戶
        hashed_password = hash_password(user_data.password)
        new_user = User(
            email=user_data.email,
            password_hash=hashed_password,
            role=role
        )
        
        self.db.add(new_user)
        await self.db.commit()
        await self.db.refresh(new_user)
        
        return new_user
    
    async def authenticate_user(self, email: str, password: str) -> User:
        """驗證用戶憑證"""
        result = await self.db.execute(select(User).where(User.email == email))
        user = result.scalars().first()
        
        if not user or not verify_password(password, user.password_hash):
            return None
        
        if not user.is_active:
            return None
        
        return user
    
    def create_login_token(self, user: User) -> str:
        """建立登入令牌"""
        data = {"sub": user.user_id}
        return create_access_token(data)
