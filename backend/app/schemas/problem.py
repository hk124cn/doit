from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
from datetime import datetime

class ProblemBase(BaseModel):
    title: str = Field(..., max_length=200)
    description: str
    language: str = "python"
    category: str
    difficulty: str = "easy"  # easy/medium/hard
    tags: List[str] = []
    test_cases: List[dict] = []
    expected_outputs: Optional[list] = None
    starter_code: Optional[str] = None
    example_solution: Optional[str] = None

class ProblemCreate(ProblemBase):
    id: str = Field(..., min_length=1, max_length=50)

class ProblemResponse(ProblemBase):
    id: str
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

class ProblemListResponse(BaseModel):
    problems: List[ProblemResponse]
    total: int
