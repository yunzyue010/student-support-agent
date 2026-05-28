"""
概念讲解工具
对应 TypeScript 版本的 tools.ts 中的 explain_concept
"""
from langchain_core.tools import BaseTool
from langchain_openai import ChatOpenAI
from src.config import settings
from typing import Optional


class ExplainConceptTool(BaseTool):
    name: str = "explain_concept"
    description: str = "讲解一个概念,适合学生水平"
    
    def _run(self, concept: str, level: str = "high", include_analogy: bool = True, include_examples: bool = True) -> str:
        """讲解概念"""
        llm = ChatOpenAI(
            model=settings.llm_model,
            openai_api_key=settings.dashscope_api_key,
            openai_api_base=settings.openai_api_base
        )
        
        prompt = f"""
请用适合{level}水平学生的方式讲解概念: {concept}

要求:
1. 使用简单易懂的语言
2. {'包含类比举例' if include_analogy else ''}
3. {'包含实际例子' if include_examples else ''}
4. 控制长度在500字以内
5. 结构清晰,重点突出

请按以下格式回复:
- 概念定义: ...
- 核心要点: ...
- 类比举例: ...
- 实际应用: ...
- 常见误区: ...
"""
        
        response = llm.invoke(prompt)
        return response.content
