from sqlalchemy import Column, String, Text, Integer, DateTime, JSON, Boolean
from sqlalchemy.orm import relationship
from ..core.database import Base
from datetime import datetime

class Problem(Base):
    __tablename__ = "problems"
    
    id = Column(String(50), primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    language = Column(String(20), nullable=False, default="python")
    category = Column(String(50), nullable=False)
    difficulty = Column(String(10), nullable=False, default="easy")  # easy/medium/hard
    tags = Column(JSON, nullable=False, default=[])
    test_cases = Column(JSON, nullable=False, default=[])
    expected_outputs = Column(JSON, nullable=True)
    starter_code = Column(Text, nullable=True)
    example_solution = Column(Text, nullable=True)
    reference_solution = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    submissions = relationship("Submission", back_populates="problem")
