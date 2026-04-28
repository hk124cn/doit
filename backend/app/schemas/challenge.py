from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
from datetime import datetime

class ChallengeStartRequest(BaseModel):
    difficulty: str = Field(..., description="easy/medium/hard")
    category: Optional[str] = None
    count: int = Field(10, ge=1, le=20)

class ChallengeStartResponse(BaseModel):
    challenge_id: int
    problems: List[dict]
    difficulty: str
    total: int

class ChallengeSubmitRequest(BaseModel):
    answers: List[dict]  # [{"problem_id": "xxx", "code": "..."}]

class ChallengeSubmitResponse(BaseModel):
    challenge_id: int
    score: int  # 0-100
    correct_count: int
    total: int
    passed: bool

class ChallengeRecordResponse(BaseModel):
    id: int
    difficulty: str
    score: int
    correct_count: int
    total_count: int
    started_at: datetime
    finished_at: Optional[datetime]
    
    model_config = ConfigDict(from_attributes=True)

class ChallengeBestScoreResponse(BaseModel):
    best_score: int
    difficulty: str
    total_attempts: int
