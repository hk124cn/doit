from pydantic import BaseModel, ConfigDict
from typing import List, Optional, Any
from datetime import datetime

class SubmissionCreate(BaseModel):
    problem_id: str
    code: str
    language: str = "python"

class TestCaseResult(BaseModel):
    input: Any
    expected: Any
    actual: Optional[Any] = None
    passed: bool
    error: Optional[str] = None
    
    model_config = ConfigDict(arbitrary_types_allowed=True)

class SubmissionResponse(BaseModel):
    id: int
    user_id: int
    problem_id: str
    code: str
    language: str
    status: str
    execution_time_ms: Optional[int]
    score: Optional[int]
    feedback: Optional[dict]
    submitted_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

class ExecutionResult(BaseModel):
    total: int
    passed: int
    details: List[TestCaseResult]

class SubmissionReviewResponse(BaseModel):
    execution: ExecutionResult
    review: dict
    ai_available: bool
