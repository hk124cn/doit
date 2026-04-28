#!/usr/bin/env python3
"""
Initialize database with sample problems
"""
import os
import sys

backend_dir = os.path.join(os.path.dirname(__file__), 'backend')
sys.path.insert(0, backend_dir)

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.database import Base
from app.models import Problem

def init_db():
    """Initialize database with sample data"""
    db_path = os.path.join(backend_dir, 'app.db')
    engine = create_engine(f'sqlite:///{db_path}')
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables created")
    
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        if db.query(Problem).count() > 0:
            print("✅ Problems already exist")
            return
        
        # Sample problems (keep it simple, 3 problems only for testing)
        sample_problems = [
            Problem(
                id="py-basics-001",
                title="两数之和",
                description="编写一个函数 add(a, b)，返回两个数字的和。",
                language="python",
                category="basics",
                difficulty="easy",
                tags=["function", "arithmetic"],
                test_cases=[{"input": [1, 2], "output": 3}, {"input": [10, 20], "output": 30}],
                starter_code="def add(a, b):\n    return 0",
                example_solution="def add(a, b):\n    return a + b"
            ),
            Problem(
                id="py-basics-002",
                title="判断奇数",
                description="编写函数 is_odd(n)，n为奇数返回True，否则False。",
                language="python",
                category="basics",
                difficulty="easy",
                tags=["condition"],
                test_cases=[{"input": 3, "output": True}, {"input": 4, "output": False}],
                starter_code="def is_odd(n):\n    pass",
                example_solution="def is_odd(n):\n    return n % 2 != 0"
            ),
            Problem(
                id="py-data-001",
                title="列表最大值",
                description="编写函数 find_max(nums)，返回列表最大值，不使用内置max()。",
                language="python",
                category="data_structures",
                difficulty="medium",
                tags=["list", "loop"],
                test_cases=[{"input": [1, 5, 3], "output": 5}, {"input": [-2, -1], "output": -1}],
                starter_code="def find_max(nums):\n    pass",
                example_solution="def find_max(nums):\n    if not nums:\n        return None\n    m = nums[0]\n    for x in nums[1:]:\n        if x > m: m = x\n    return m"
            )
        ]
        
        for p in sample_problems:
            db.add(p)
        db.commit()
        print(f"✅ Loaded {len(sample_problems)} sample problems")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    init_db()
