from random import sample
from typing import Optional
from sqlalchemy.orm import Session
from ..models.problem import Problem
from ..schemas.problem import ProblemCreate, ProblemResponse
import sqlalchemy

class ProblemCRUD:
    """CRUD operations for problems"""
    
    @staticmethod
    def create(db: Session, problem_data: ProblemCreate) -> Problem:
        """Create a new problem"""
        problem = Problem(**problem_data.model_dump())
        db.add(problem)
        db.commit()
        db.refresh(problem)
        return problem
    
    @staticmethod
    def get_by_id(db: Session, problem_id: str) -> Optional[Problem]:
        """Get problem by ID"""
        return db.query(Problem).filter(Problem.id == problem_id).first()
    
    @staticmethod
    def get_all(
        db: Session,
        language: Optional[str] = None,
        category: Optional[str] = None,
        difficulty: Optional[str] = None,
        tags: Optional[list] = None,
        skip: int = 0,
        limit: int = 100
    ) -> tuple[list[Problem], int]:
        """Get problems with optional filters"""
        query = db.query(Problem)
        
        if language:
            query = query.filter(Problem.language == language)
        if category:
            query = query.filter(Problem.category == category)
        if difficulty:
            query = query.filter(Problem.difficulty == difficulty)
        if tags:
            for tag in tags:
                query = query.filter(Problem.tags.contains(tag))
        
        total = query.count()
        problems = query.offset(skip).limit(limit).all()
        
        return problems, total
    
    @staticmethod
    def update(db: Session, problem_id: str, update_data: dict) -> Optional[Problem]:
        """Update a problem"""
        problem = db.query(Problem).filter(Problem.id == problem_id).first()
        if not problem:
            return None
        
        for key, value in update_data.items():
            if hasattr(problem, key):
                setattr(problem, key, value)
        
        db.commit()
        db.refresh(problem)
        return problem
    
    @staticmethod
    def delete(db: Session, problem_id: str) -> bool:
        """Delete a problem"""
        problem = db.query(Problem).filter(Problem.id == problem_id).first()
        if not problem:
            return False
        
        db.delete(problem)
        db.commit()
        return True
    
    @staticmethod
    def get_random(
        db: Session,
        difficulty: str,
        category: Optional[str] = None,
        count: int = 10,
        user_id: Optional[int] = None
    ) -> list[Problem]:
        """Get random problems for challenge mode"""
        query = db.query(Problem).filter(Problem.difficulty == difficulty)
        
        if category:
            query = query.filter(Problem.category == category)
        
        # Get all matching problems
        all_problems = query.all()
        if len(all_problems) <= count:
            return all_problems
        return sample(all_problems, count)
