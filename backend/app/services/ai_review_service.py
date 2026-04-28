import asyncio
from typing import Dict, Any, Optional
from .ai_providers import get_provider
from .rule_engine import RuleEngine
from ..core.security import encryption_service
from ..models import AIConfig
import json

class AIReviewService:
    """AI code review service with multi-provider support"""
    
    def __init__(self, db):
        self.db = db
        self.rule_engine = RuleEngine()
    
    async def review_code(self, user_id: int, code: str, language: str, 
                         test_results: Dict[str, Any]) -> Dict[str, Any]:
        """Review user code with AI (if configured)"""
        review = {}
        
        # 1. Always run rule engine
        rule_review = self.rule_engine.analyze(code, language, test_results)
        review["rule_engine"] = rule_review
        
        # 2. Check for active AI config
        active_config = self.db.query(AIConfig).filter(
            AIConfig.user_id == user_id,
            AIConfig.is_active == True
        ).first()
        
        if not active_config:
            review["ai_available"] = False
            review["ai_feedback"] = "未配置AI，仅提供基础规则分析。添加AI配置可获得深度点评。"
            return review
        
        # 3. Get provider instance
        try:
            api_key = encryption_service.decrypt(active_config.api_key)
            provider = get_provider(
                active_config.provider,
                active_config.base_url,
                api_key
            )
        except Exception as e:
            review["ai_available"] = False
            review["ai_feedback"] = f"AI配置无效: {str(e)}"
            return review
        
        # 4. AI deep analysis
        try:
            prompt = self._build_analysis_prompt(code, language, test_results)
            
            loop = asyncio.get_event_loop()
            ai_response = await provider.chat(
                messages=[
                    {"role": "system", "content": "你是一个专业的编程导师，提供详细的代码审查和改进建议。"},
                    {"role": "user", "content": prompt}
                ],
                model=active_config.model_name,
                temperature=active_config.temperature,
                max_tokens=active_config.max_tokens
            )
            
            review["ai_available"] = True
            review["ai_feedback"] = ai_response
            review["ai_config_used"] = {
                "name": active_config.name,
                "provider": active_config.provider,
                "model": active_config.model_name
            }
        except Exception as e:
            review["ai_available"] = False
            review["ai_feedback"] = f"AI分析失败: {str(e)}"
        
        return review
    
    def _build_analysis_prompt(self, code: str, language: str, test_results: Dict[str, Any]) -> str:
        passed = test_results.get("passed", 0)
        total = test_results.get("total", 0)
        passed_all = passed == total
        
        prompt = f"""请分析以下{language}代码并提供详细改进建议：

【代码】
```{language}
{code}
```

【测试结果】
- 通过: {passed}/{total}
- 状态: {'✅ 全部通过' if passed_all else '❌ 部分失败'}

请从以下维度评价（使用Markdown格式）：

## 1. 时间复杂度与空间复杂度
- 分析算法效率
- 是否有优化空间

## 2. 代码可读性与维护性
- 变量命名是否清晰
- 函数结构是否合理
- 是否有重复代码

## 3. 边界情况处理
- 是否处理了空输入、异常值
- 是否考虑了边缘情况

## 4. 最佳实践
- 针对{language}语言的编码规范
- 是否有更Pythonic/idiomatic的写法

## 5. 安全性问题
- 是否存在安全漏洞
- 输入验证是否充分

## 6. 优化建议
请提供至少2个具体的优化方案，并给出优化后的代码示例。

请确保回答简洁、实用、针对性强。"""

        return prompt
