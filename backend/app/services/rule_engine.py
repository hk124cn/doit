import re
from typing import Dict, List, Any

class RuleEngine:
    """Rule-based code analysis engine (no AI API required)"""
    
    def __init__(self):
        self.dangerous_patterns = {
            "python": [
                (r'eval\(', "使用了eval()，存在安全风险"),
                (r'exec\(', "使用了exec()，存在安全风险"),
                (r'os\.system\(', "使用了os.system()，存在安全风险"),
                (r'__import__\(', "使用了__import__()，存在安全风险"),
                (r'pickle\.loads?\(', "反序列化可能存在安全风险"),
                (r'subprocess\.(call|run|Popen)\(', "使用了subprocess，可能存在命令注入"),
            ],
            "javascript": [
                (r'eval\(', "使用了eval()，存在安全风险"),
                (r'Function\(', "使用了Function构造器"),
                (r'document\.write\(', "使用了document.write"),
                (r'setTimeout\("', "setTimeout字符串参数建议使用函数"),
                (r'setInterval\("', "setInterval字符串参数建议使用函数"),
            ]
        }
    
    def analyze(self, code: str, language: str, test_results: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze code using rule-based checks"""
        issues = []
        suggestions = []
        score = 100
        
        # 1. Security checks
        lang_patterns = self.dangerous_patterns.get(language, [])
        for pattern, message in lang_patterns:
            if re.search(pattern, code):
                issues.append({
                    "type": "security",
                    "message": message,
                    "severity": "high"
                })
                score -= 20
        
        # 2. Code length check
        lines = len([l for l in code.strip().split('\n') if l.strip()])
        if lines > 50:
            issues.append({
                "type": "style",
                "message": f"代码过长（{lines}行），建议拆分函数",
                "severity": "medium"
            })
            score -= 10
        
        # 3. PEP8 style check (Python only)
        if language == "python":
            if '\t' in code:
                issues.append({
                    "type": "style",
                    "message": "使用制表符缩进，建议使用空格",
                    "severity": "low"
                })
                score -= 5
            
            if 'import *' in code:
                issues.append({
                    "type": "style",
                    "message": "避免使用 'from module import *'",
                    "severity": "medium"
                })
                score -= 10
        
        # 4. Test results analysis
        if test_results:
            passed = test_results.get("passed", 0)
            total = test_results.get("total", 0)
            if passed < total:
                failed_cases = [d for d in test_results.get("details", []) if not d["passed"]]
                for case in failed_cases[:3]:  # Show up to 3 failures
                    issues.append({
                        "type": "test_failure",
                        "message": f"测试用例失败: 输入={case['input']}, 期望={case['expected']}, 实际={case['actual']}",
                        "severity": "high"
                    })
                score = min(score, int((passed / total) * 100) if total > 0 else 0)
        
        score = max(0, min(100, score))
        
        return {
            "passed": len(issues) == 0,
            "score": score,
            "issues": issues,
            "suggestions": suggestions,
            "summary": f"规则引擎分析完成，发现{len(issues)}个问题"
        }
