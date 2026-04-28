from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from ..core.database import get_db
from ..models.problem import Problem
from ..schemas.problem import (
    ProblemCreate, ProblemResponse,
    ProblemListResponse
)
from ..crud.problem import ProblemCRUD
from ..services.auth_service import AuthService
from ..models.user import User
from fastapi import Request

router = APIRouter(prefix="/problems", tags=["problems"])

@router.get("/", response_model=ProblemListResponse)
def get_problems(
    skip: int = 0,
    limit: int = 100,
    language: Optional[str] = None,
    category: Optional[str] = None,
    difficulty: Optional[str] = None,
    tags: Optional[List[str]] = Query(None),
    db: Session = Depends(get_db)
):
    """Get list of problems with optional filters"""
    problems, total = ProblemCRUD.get_all(
        db=db,
        language=language,
        category=category,
        difficulty=difficulty,
        tags=tags,
        skip=skip,
        limit=limit
    )
    return {
        "problems": problems,
        "total": total
    }

@router.get("/{problem_id}", response_model=ProblemResponse)
def get_problem(problem_id: str, db: Session = Depends(get_db)):
    """Get a specific problem by ID"""
    problem = ProblemCRUD.get_by_id(db, problem_id)
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")
    return problem

@router.post("/", response_model=ProblemResponse, status_code=status.HTTP_201_CREATED)
def create_problem(
    problem_data: ProblemCreate,
    request: Request,
    db: Session = Depends(get_db)
):
    """Create a new problem (admin only - simplified for now)"""
    # Check if problem with same ID already exists
    existing = ProblemCRUD.get_by_id(db, problem_data.id)
    if existing:
        raise HTTPException(status_code=400, detail="Problem ID already exists")
    
    problem = ProblemCRUD.create(db, problem_data)
    return problem

@router.put("/{problem_id}", response_model=ProblemResponse)
def update_problem(
    problem_id: str,
    update_data: dict,
    db: Session = Depends(get_db)
):
    """Update a problem"""
    problem = ProblemCRUD.update(db, problem_id, update_data)
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")
    return problem

@router.delete("/{problem_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_problem(problem_id: str, db: Session = Depends(get_db)):
    """Delete a problem"""
    success = ProblemCRUD.delete(db, problem_id)
    if not success:
        raise HTTPException(status_code=404, detail="Problem not found")
    return None
