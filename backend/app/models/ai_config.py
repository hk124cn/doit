from sqlalchemy import Column, Integer, String, DateTime, Text, JSON, Boolean, ForeignKey, Float
from sqlalchemy.orm import relationship
from ..core.database import Base
from datetime import datetime

class AIConfig(Base):
    __tablename__ = "ai_configs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(100), nullable=False)
    provider = Column(String(50), nullable=False)  # openai/claude/deepseek/ollama/custom
    base_url = Column(String(500), nullable=False)
    api_key = Column(String(500), nullable=False)  # Encrypted
    model_name = Column(String(100), nullable=False)
    max_tokens = Column(Integer, default=2000)
    temperature = Column(Float, default=0.3)
    is_active = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_tested_at = Column(DateTime, nullable=True)
    last_test_status = Column(String(20), nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="ai_configs")
