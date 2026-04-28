from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from typing import List, Optional
from ..core.database import get_db
from ..models.user import User
from ..models.problem import Problem
from ..models.challenge_record import ChallengeRecord
from ..schemas.challenge import (
    ChallengeStartRequest, ChallengeStartResponse,
    ChallengeSubmitRequest, ChallengeSubmitResponse,
    ChallengeRecordResponse, ChallengeBestScoreResponse
)
from ..services.code_executor import DockerExecutor
import random
from datetime import datetime, timedelta

router = APIRouter(prefix="/challenges", tags=["challenges"])

def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Not authenticated")
    token = auth_header.split(" ")[1]
    try:
        from jose import jwt
        from ...core.config import settings
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: int = int(payload.get("sub"))
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.post("/start", response_model=ChallengeStartResponse)
def start_challenge(
    request: ChallengeStartRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Start a new challenge"""
    # Get problems based on difficulty and optional category
    problems = ProblemCRUD.get_random(
        db=db,
        difficulty=request.difficulty,
        category=request.category,
        count=request.count
    )
    
    if len(problems) < request.count:
        raise HTTPException(
            status_code=400,
            detail=f"Not enough problems for difficulty '{request.difficulty}' and category '{request.category}'"
        )
    
    return ChallengeStartResponse(
        challenge_id=0,  # Temporary, will be set after submission
        problems=[{
            "id": p.id,
            "title": p.title,
            "description": p.description,
            "difficulty": p.difficulty,
            "category": p.category,
            "starter_code": p.starter_code
        } for p in problems],
        difficulty=request.difficulty,
        total=len(problems)
    )

@router.post("/submit", response_model=ChallengeSubmitResponse)
async def submit_challenge(
    request: ChallengeSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Submit challenge answers"""
    # Note: In a real implementation, we would have a challenge_id to track state
    # For simplicity, we'll evaluate all submissions immediately
    
    correct_count = 0
    executor = DockerExecutor()
    ai_service = AIReviewService(db)
    
    for answer in request.answers:
        problem = db.query(Problem).filter(Problem.id == answer["problem_id"]).first()
        if not problem:
            continue
        
        # Execute code
        try:
            result = await executor.execute(
                code=answer["code"],
                test_cases=problem.test_cases
            )
            if result["all_passed"]:
                correct_count += 1
        except Exception:
            continue
    
    total = len(request.answers)
    score = int((correct_count / total) * 100) if total > 0 else 0
    
    # Record challenge result
    record = ChallengeRecord(
        user_id=current_user.id,
        difficulty=request.difficulty if hasattr(request, 'difficulty') else 'medium',
        score=score,
        correct_count=correct_count,
        total_count=total,
        finished_at=datetime.utcnow()
    )
    db.add(record)
    db.commit()
    
    return ChallengeSubmitResponse(
        challenge_id=record.id,
        score=score,
        correct_count=correct_count,
        total=total,
        passed=correct_count == total
    )

@router.get("/records", response_model=List[ChallengeRecordResponse])
def get_challenge_records(
    skip: int = 0,
    limit: int = 20,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's challenge records"""
    records = db.query(ChallengeRecord).filter(
        ChallengeRecord.user_id == current_user.id
    ).order_by(ChallengeRecord.finished_at.desc()).offset(skip).limit(limit).all()
    return records

@router.get("/best-score", response_model=ChallengeBestScoreResponse)
def get_best_score(
    difficulty: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's best score for a difficulty"""
    best = db.query(ChallengeRecord).filter(
        ChallengeRecord.user_id == current_user.id,
        ChallengeRecord.difficulty == difficulty
    ).order_by(ChallengeRecord.score.desc()).first()
    
    if not best:
        return ChallengeBestScoreResponse(
            best_score=0,
            difficulty=difficulty,
            total_attempts=0
        )
    
    total = db.query(ChallengeRecord).filter(
        ChallengeRecord.user_id == current_user.id,
        ChallengeRecord.difficulty == difficulty
    ).count()
    
    return ChallengeBestScoreResponse(
        best_score=best.score,
        difficulty=difficulty,
        total_attempts=total
    )
