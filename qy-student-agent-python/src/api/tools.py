"""
教学工具 API
对应 TypeScript 版本的 tools 路由
"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from src.database.connection import get_db
from src.database.repositories.cache_repo import CacheRepository
from src.tools.explain_concept import ExplainConceptTool
from src.config import settings
from langchain_openai import ChatOpenAI
import json

router = APIRouter()


@router.post("/tools/explain")
async def explain_concept(req: dict, db: Session = Depends(get_db)):
    """概念讲解工具"""
    try:
        topic = req.get("topic")
        level = req.get("level", "high")
        include_analogy = req.get("includeAnalogy", True)
        include_examples = req.get("includeExamples", True)
        force_refresh = req.get("forceRefresh", False)
        
        if not topic:
            raise HTTPException(status_code=400, detail="缺少必要参数: topic")
        
        # 缓存机制
        cache_repo = CacheRepository(db)
        params = {"level": level, "includeAnalogy": include_analogy, "includeExamples": include_examples}
        cache_key = cache_repo.generate_cache_key("explain", topic, params)
        
        # 尝试从缓存获取
        if not force_refresh:
            cached_content = cache_repo.get_cached_content(cache_key)
            if cached_content:
                return {
                    "success": True,
                    "data": {
                        "topic": topic,
                        "content": cached_content,
                        "level": level,
                        "cached": True
                    }
                }
        
        # 缓存未命中，调用 LLM 生成
        tool = ExplainConceptTool()
        result = tool._run(topic, level, include_analogy, include_examples)
        
        # 存储到缓存
        cache_repo.set_cached_content(cache_key, "explain", topic, params, result)
        
        return {
            "success": True,
            "data": {
                "topic": topic,
                "content": result,
                "level": level,
                "cached": False
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/tools/practice")
async def generate_practice(req: dict, db: Session = Depends(get_db)):
    """生成练习题"""
    try:
        topic = req.get("topic")
        difficulty = req.get("difficulty", 3)
        count = req.get("count", 5)
        question_type = req.get("questionType", "mixed")  # choice, fill, solve, mixed
        force_refresh = req.get("forceRefresh", False)
        
        if not topic:
            raise HTTPException(status_code=400, detail="缺少必要参数: topic")
        
        # 缓存机制
        cache_repo = CacheRepository(db)
        params = {"difficulty": difficulty, "count": count, "questionType": question_type}
        cache_key = cache_repo.generate_cache_key("practice", topic, params)
        
        # 尝试从缓存获取
        if not force_refresh:
            cached_content = cache_repo.get_cached_content(cache_key)
            if cached_content:
                return {
                    "success": True,
                    "data": {
                        "topic": topic,
                        "difficulty": difficulty,
                        "questions": cached_content.get("questions", []),
                        "cached": True
                    }
                }
        
        # 调用 LLM 生成练习题
        llm = ChatOpenAI(
            model=settings.llm_model,
            openai_api_key=settings.dashscope_api_key,
            openai_api_base=settings.openai_api_base
        )
        
        prompt = f"""
请为以下主题生成 {count} 道练习题：

主题：{topic}
难度等级：{difficulty}/5
题目类型：{question_type}

要求：
1. 题目清晰明确
2. 难度适中，符合指定等级
3. 包含答案和解析
4. 题目类型多样化

请按以下 JSON 格式返回：
{{
  "topic": "{topic}",
  "difficulty": {difficulty},
  "questions": [
    {{
      "type": "choice|fill|solve",
      "question": "题目内容",
      "options": ["A. 选项1", "B. 选项2", "C. 选项3", "D. 选项4"],
      "answer": "正确答案",
      "explanation": "详细解析"
    }}
  ]
}}
"""
        
        response = llm.invoke(prompt)
        content = response.content
        
        # 尝试解析 JSON
        try:
            # 找到 JSON 部分
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            
            result = json.loads(content)
        except:
            # 如果解析失败，返回原始内容
            result = {"content": content}
        
        return {
            "success": True,
            "data": {
                "topic": topic,
                "difficulty": difficulty,
                "questions": result.get("questions", []),
                "cached": False
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/tools/flashcards")
async def create_flashcards(req: dict, db: Session = Depends(get_db)):
    """创建抽认卡"""
    try:
        topic = req.get("topic")
        count = req.get("count", 10)
        force_refresh = req.get("forceRefresh", False)
        
        if not topic:
            raise HTTPException(status_code=400, detail="缺少必要参数: topic")
        
        # 缓存机制
        cache_repo = CacheRepository(db)
        params = {"count": count}
        cache_key = cache_repo.generate_cache_key("flashcards", topic, params)
        
        # 尝试从缓存获取
        if not force_refresh:
            cached_content = cache_repo.get_cached_content(cache_key)
            if cached_content:
                return {
                    "success": True,
                    "data": {
                        "topic": topic,
                        "cards": cached_content.get("cards", []),
                        "cached": True
                    }
                }
        
        # 调用 LLM 生成抽认卡
        llm = ChatOpenAI(
            model=settings.llm_model,
            openai_api_key=settings.dashscope_api_key,
            openai_api_base=settings.openai_api_base
        )
        
        prompt = f"""
请为主题 "{topic}" 生成 {count} 张抽认卡。

要求：
1. 正面是概念/问题
2. 背面是答案/解释
3. 简洁明了，便于记忆
4. 覆盖主题的核心知识点

请按以下 JSON 格式返回：
{{
  "topic": "{topic}",
  "cards": [
    {{
      "front": "问题或概念",
      "back": "答案或解释",
      "difficulty": 1-5
    }}
  ]
}}
"""
        
        response = llm.invoke(prompt)
        content = response.content
        
        # 尝试解析 JSON
        try:
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            
            result = json.loads(content)
        except:
            result = {"content": content}
        
        # 存储到缓存
        cache_repo.set_cached_content(cache_key, "flashcards", topic, params, result)
        
        return {
            "success": True,
            "data": {
                "topic": topic,
                "cards": result.get("cards", []),
                "cached": False
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/tools/mindmap")
async def create_mindmap(req: dict, db: Session = Depends(get_db)):
    """创建思维导图"""
    try:
        topic = req.get("topic")
        depth = req.get("depth", 3)
        force_refresh = req.get("forceRefresh", False)
        
        if not topic:
            raise HTTPException(status_code=400, detail="缺少必要参数: topic")
        
        # 缓存机制
        cache_repo = CacheRepository(db)
        params = {"depth": depth}
        cache_key = cache_repo.generate_cache_key("mindmap", topic, params)
        
        # 尝试从缓存获取
        if not force_refresh:
            cached_content = cache_repo.get_cached_content(cache_key)
            if cached_content:
                return {
                    "success": True,
                    "data": {
                        "topic": topic,
                        "mindmap": cached_content.get("mindmap", {}),
                        "cached": True
                    }
                }
        
        # 调用 LLM 生成思维导图
        llm = ChatOpenAI(
            model=settings.llm_model,
            openai_api_key=settings.dashscope_api_key,
            openai_api_base=settings.openai_api_base
        )
        
        prompt = f"""
请为主题 "{topic}" 生成思维导图结构。

要求：
1. 层级深度：{depth}
2. 结构清晰，逻辑合理
3. 覆盖主题的主要方面
4. 从中心概念逐步展开

请按以下 JSON 格式返回：
{{
  "topic": "{topic}",
  "mindmap": {{
    "label": "{topic}",
    "children": [
      {{
        "label": "主要分支1",
        "children": [
          {{
            "label": "子分支1.1",
            "children": []
          }}
        ]
      }}
    ]
  }}
}}
"""
        
        response = llm.invoke(prompt)
        content = response.content
        
        # 尝试解析 JSON
        try:
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            
            result = json.loads(content)
        except:
            result = {"content": content}
        
        # 存储到缓存
        cache_repo.set_cached_content(cache_key, "mindmap", topic, params, result)
        
        return {
            "success": True,
            "data": {
                "topic": topic,
                "mindmap": result.get("mindmap", {}),
                "cached": False
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/tools/recommend")
async def recommend_path(req: dict, db: Session = Depends(get_db)):
    """推荐学习路径"""
    try:
        student_id = req.get("studentId")
        goal = req.get("goal", "系统学习")
        time_frame = req.get("timeFrame", "month")  # week, month, quarter
        force_refresh = req.get("forceRefresh", False)
        
        if not student_id:
            raise HTTPException(status_code=400, detail="缺少必要参数: studentId")
        
        # 缓存机制
        cache_repo = CacheRepository(db)
        params = {"goal": goal, "timeFrame": time_frame}
        cache_key = cache_repo.generate_cache_key("recommend", student_id, params)
        
        # 尝试从缓存获取
        if not force_refresh:
            cached_content = cache_repo.get_cached_content(cache_key)
            if cached_content:
                return {
                    "success": True,
                    "data": {
                        "studentId": student_id,
                        "goal": goal,
                        "timeFrame": time_frame,
                        "phases": cached_content.get("phases", []),
                        "suggestions": cached_content.get("suggestions", []),
                        "cached": True
                    }
                }
        
        # 调用 LLM 生成学习路径推荐
        llm = ChatOpenAI(
            model=settings.llm_model,
            openai_api_key=settings.dashscope_api_key,
            openai_api_base=settings.openai_api_base
        )
        
        prompt = f"""
请为学生推荐个性化学习路径。

学生ID：{student_id}
学习目标：{goal}
时间框架：{time_frame}

要求：
1. 根据学习目标制定合理计划
2. 考虑时间框架，安排适当进度
3. 包含具体的学习阶段和里程碑
4. 提供可执行的建议

请按以下 JSON 格式返回：
{{
  "studentId": "{student_id}",
  "goal": "{goal}",
  "timeFrame": "{time_frame}",
  "phases": [
    {{
      "name": "阶段名称",
      "duration": "预计时长",
      "topics": ["主题1", "主题2"],
      "objectives": ["目标1", "目标2"],
      "milestones": ["里程碑1"]
    }}
  ],
  "suggestions": ["建议1", "建议2"]
}}
"""
        
        response = llm.invoke(prompt)
        content = response.content
        
        # 尝试解析 JSON
        try:
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            
            result = json.loads(content)
        except:
            result = {"content": content}
        
        # 存储到缓存
        cache_repo.set_cached_content(cache_key, "recommend", student_id, params, result)
        
        return {
            "success": True,
            "data": {
                "studentId": student_id,
                "goal": goal,
                "timeFrame": time_frame,
                "phases": result.get("phases", []),
                "suggestions": result.get("suggestions", []),
                "cached": False
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
