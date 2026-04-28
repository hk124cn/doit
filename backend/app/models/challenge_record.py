from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from ..core.database import Base
from datetime import datetime

class ChallengeRecord(Base):
    __tablename__ = "challenge_records"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    difficulty = Column(String(10), nullable=False)
    score = Column(Integer, nullable=False)  # 0-100
    correct_count = Column(Integer, nullable=False)
    total_count = Column(Integer, default=10)
    started_at = Column(DateTime, default=datetime.utcnow)
    finished_at = Column(DateTime, nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="challenge_records")
