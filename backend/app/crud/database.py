from sqlalchemy.orm import Session
from ..models import User, Problem, AIConfig, Submission, ChallengeRecord
from ..core.database import engine, Base
from ...app.schemas import UserCreate, ProblemCreate
from ...core.security import get_password_hash

def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)

def create_initial_data(db: Session):
    """Create initial sample problems if table is empty"""
    if db.query(Problem).count() == 0:
        sample_problems = [
            ProblemCreate(
                id="py-basics-001",
                title="两数之和",
                description="编写一个函数，接收两个数字a和b，返回它们的和。",
                language="python",
                category="basics",
                difficulty="easy",
                tags=["arithmetic", "function"],
                test_cases=[
                    {"input": [1, 2], "output": 3},
                    {"input": [10, 20], "output": 30},
                    {"input": [-5, 5], "output": 0}
                ],
                starter_code="def add(a, b):\n    pass",
                example_solution="def add(a, b):\n    return a + b"
            ),
            ProblemCreate(
                id="py-basics-002",
                title="判断奇数",
                description="编写一个函数，接收一个整数，如果是奇数返回True，否则返回False。",
                language="python",
                category="basics",
                difficulty="easy",
                tags=["condition", "modulo"],
                test_cases=[
                    {"input": 3, "output": True},
                    {"input": 4, "output": False},
                    {"input": 0, "output": False},
                    {"input": -1, "output": True}
                ],
                starter_code="def is_odd(n):\n    pass",
                example_solution="def is_odd(n):\n    return n % 2 != 0"
            ),
            ProblemCreate(
                id="py-basics-003",
                title="反转字符串",
                description="编写一个函数，接收一个字符串，返回它的反转版本。",
                language="python",
                category="basics",
                difficulty="easy",
                tags=["string", "slicing"],
                test_cases=[
                    {"input": "hello", "output": "olleh"},
                    {"input": "Python", "output": "nohtyP"},
                    {"input": "", "output": ""}
                ],
                starter_code="def reverse_string(s):\n    pass",
                example_solution="def reverse_string(s):\n    return s[::-1]"
            ),
            ProblemCreate(
                id="py-data-001",
                title="列表最大值",
                description="编写一个函数，接收一个数字列表，返回最大值。不要使用内置max()函数。",
                language="python",
                category="data_structures",
                difficulty="medium",
                tags=["list", "loop"],
                test_cases=[
                    {"input": [1, 2, 3, 4, 5], "output": 5},
                    {"input": [-10, -5, 0, 5], "output": 5},
                    {"input": [42], "output": 42}
                ],
                starter_code="def find_max(nums):\n    pass",
                example_solution="def find_max(nums):\n    if not nums:\n        return None\n    max_val = nums[0]\n    for num in nums[1:]:\n        if num > max_val:\n            max_val = num\n    return max_val"
            ),
            ProblemCreate(
                id="py-data-002",
                title="统计词频",
                description="编写一个函数，接收一个字符串，返回一个字典，统计每个字符出现的次数。",
                language="python",
                category="data_structures",
                difficulty="medium",
                tags=["dictionary", "string", "counting"],
                test_cases=[
                    {"input": "hello", "output": {'h': 1, 'e': 1, 'l': 2, 'o': 1}},
                    {"input": "programming", "output": {'p': 1, 'r': 2, 'o': 1, 'g': 2, 'a': 1, 'm': 2, 'i': 1, 'n': 1}}
                ],
                starter_code="def char_frequency(s):\n    pass",
                example_solution="def char_frequency(s):\n    freq = {}\n    for char in s:\n        freq[char] = freq.get(char, 0) + 1\n    return freq"
            ),
            ProblemCreate(
                id="py-oop-001",
                title="矩形面积",
                description="创建一个Rectangle类，包含长和宽属性，以及计算面积的方法。",
                language="python",
                category="oop",
                difficulty="medium",
                tags=["class", "method"],
                test_cases=[
                    {"input": {"class": "Rectangle", "args": [3, 4], "method": "area"}, "output": 12},
                    {"input": {"class": "Rectangle", "args": [5, 5], "method": "area"}, "output": 25}
                ],
                starter_code="class Rectangle:\n    def __init__(self, width, height):\n        pass\n    \n    def area(self):\n        pass",
                example_solution="class Rectangle:\n    def __init__(self, width, height):\n        self.width = width\n        self.height = height\n    \n    def area(self):\n        return self.width * self.height"
            ),
            ProblemCreate(
                id="py-algo-001",
                title="二分查找",
                description="实现二分查找算法。给定一个已排序的列表和一个目标值，返回目标值的索引，如果不存在返回-1。",
                language="python",
                category="algorithms",
                difficulty="hard",
                tags=["binary-search", "recursion", "algorithm"],
                test_cases=[
                    {"input": {"nums": [1, 3, 5, 7, 9], "target": 5}, "output": 2},
                    {"input": {"nums": [1, 3, 5, 7, 9], "target": 6}, "output": -1},
                    {"input": {"nums": [], "target": 1}, "output": -1},
                    {"input": {"nums": [2], "target": 2}, "output": 0}
                ],
                starter_code="def binary_search(nums, target):\n    left, right = 0, len(nums) - 1\n    while left <= right:\n        pass",
                example_solution="def binary_search(nums, target):\n    left, right = 0, len(nums) - 1\n    if not nums:\n        return -1\n    while left <= right:\n        mid = (left + right) // 2\n        if nums[mid] == target:\n            return mid\n        elif nums[mid] < target:\n            left = mid + 1\n        else:\n            right = mid - 1\n    return -1"
            )
        ]
        
        for problem in sample_problems:
            db.add(problem)
        db.commit()
