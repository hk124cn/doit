from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from typing import List
from ..core.database import get_db
from ..models.user import User
from ..models.problem import Problem
from ..models.submission import Submission
from ..schemas.submission import (
    SubmissionCreate, SubmissionResponse,
    SubmissionReviewResponse
)
from ..services.code_executor import DockerExecutor
from ..services.ai_review_service import AIReviewService

router = APIRouter(prefix="/submit", tags=["submissions"])

executor = DockerExecutor()

def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Not authenticated")
    token = auth_header.split(" ")[1]
    try:
        from jose import jwt
        from ..core.config import settings
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: int = int(payload.get("sub"))
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(status=404, detail="User not found")
    return user

@router.post("/", response_model=SubmissionReviewResponse)
async def submit_code(
    submission_data: SubmissionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Submit code for evaluation"""
    # Get problem
    problem = db.query(Problem).filter(Problem.id == submission_data.problem_id).first()
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")
    
    # Execute code
    try:
        execution_result = await executor.execute(
            code=submission_data.code,
            test_cases=problem.test_cases
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Execution failed: {str(e)}")
    
    # Determine status
    if execution_result["all_passed"]:
        status = "passed"
        score = 100
    elif execution_result["passed"] > 0:
        status = "partial"
        score = int((execution_result["passed"] / execution_result["total"]) * 100)
    else:
        status = "failed"
        score = 0
    
    # Save submission
    submission = Submission(
        user_id=current_user.id,
        problem_id=submission_data.problem_id,
        code=submission_data.code,
        language=submission_data.language,
        status=status,
        score=score,
        feedback={"execution": execution_result}
    )
    db.add(submission)
    db.commit()
    db.refresh(submission)
    
    # AI Review
    ai_service = AIReviewService(db)
    review = await ai_service.review_code(
        user_id=current_user.id,
        code=submission_data.code,
        language=submission_data.language,
        test_results=execution_result
    )
    
    # Update submission with AI feedback
    submission.feedback = review
    db.commit()
    
    return {
        "execution": execution_result,
        "review": review,
        "ai_available": review.get("ai_available", False)
    }

@router.get("/history", response_model=List[SubmissionResponse])
def get_submission_history(
    skip: int = 0,
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's submission history"""
    submissions = db.query(Submission).filter(
        Submission.user_id == current_user.id
    ).order_by(Submission.submitted_at.desc()).offset(skip).limit(limit).all()
    return submissions

@router.get("/{submission_id}", response_model=SubmissionResponse)
def get_submission(
    submission_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific submission"""
    submission = db.query(Submission).filter(
        Submission.id == submission_id,
        Submission.user_id == current_user.id
    ).first()
    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")
    return submission
