from datetime import datetime
from typing import Optional
from sqlalchemy.orm import Session
from ..models.user import User
from ..schemas.user import UserCreate, UserResponse
from ..core.security import get_password_hash, verify_password
from ..core.jwt import create_access_token

class AuthService:
    """User authentication service"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def register(self, username: str, password: str, email: Optional[str] = None) -> User:
        """Register a new user"""
        # Check if user exists
        existing = self.db.query(User).filter(
            (User.username == username) | (User.email == email)
        ).first()
        if existing:
            raise ValueError("用户名或邮箱已存在")
        
        # Create user
        hashed_password = get_password_hash(password)
        user = User(
            username=username,
            email=email,
            hashed_password=hashed_password
        )
        
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user
    
    def authenticate(self, username: str, password: str) -> Optional[User]:
        """Authenticate user with username/password"""
        user = self.db.query(User).filter(User.username == username).first()
        if not user:
            return None
        
        if not verify_password(password, user.hashed_password):
            return None
        
        return user
    
    def create_access_token(self, user: User) -> str:
        """Generate JWT access token"""
        return create_access_token(data={"sub": str(user.id)})
