"""
LangGraph 教学引擎
对应 TypeScript 版本的 tutor-engine.ts
"""
from typing import TypedDict, Optional, Dict, Any
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from datetime import datetime
from src.config import settings
from src.database.connection import SessionLocal
from src.database.repositories.student_repo import StudentRepository
from src.tools.explain_concept import ExplainConceptTool


class TeachingState(TypedDict):
    """教学状态"""
    student_id: str
    request: str
    knowledge_graph: Dict[str, Any]
    current_phase: str
    teaching_plan: Dict[str, Any]
    agent_results: Dict[str, Any]
    response: str
    emotion_state: Dict[str, Any]
    session_id: str
    safety_approved: bool
    safety_reason: Optional[str]


def analyze_needs(state: TeachingState) -> TeachingState:
    """分析学习需求(对应 tutor-engine.ts 的 analyzeLearningNeeds)"""
    print(f"📊 分析学习需求: {state['student_id']}")
    
    request = state['request'].lower()
    
    # 简单分类请求类型
    if '什么是' in request or '解释' in request:
        request_type = 'concept'
    elif '练习' in request or '做题' in request:
        request_type = 'practice'
    elif '测试' in request or '考试' in request:
        request_type = 'test'
    elif '复习' in request or '总结' in request:
        request_type = 'review'
    else:
        request_type = 'general'
    
    # 提取主题(简化版)
    topic = state['request']
    
    return {
        **state,
        "current_phase": "introduction",
        "teaching_plan": {
            "topic": topic,
            "request_type": request_type,
            "objective": f"帮助学生理解{topic}"
        }
    }


def create_teaching_plan(state: TeachingState) -> TeachingState:
    """创建教学计划(对应 coordinator.createTeachingPlan)"""
    print("📝 创建教学计划...")
    
    plan = state['teaching_plan']
    
    # 根据请求类型制定计划
    if plan['request_type'] == 'concept':
        plan['phases'] = ['introduction', 'explanation', 'example', 'practice']
        plan['estimated_duration'] = 15
    elif plan['request_type'] == 'practice':
        plan['phases'] = ['practice', 'feedback', 'review']
        plan['estimated_duration'] = 20
    elif plan['request_type'] == 'test':
        plan['phases'] = ['test', 'grading', 'feedback']
        plan['estimated_duration'] = 30
    else:
        plan['phases'] = ['introduction', 'explanation']
        plan['estimated_duration'] = 10
    
    return {
        **state,
        "teaching_plan": plan
    }


def execute_teaching_plan(state: TeachingState) -> TeachingState:
    """执行教学计划(调用LLM生成真实内容)"""
    print("🔧 执行教学计划...")
    
    plan = state['teaching_plan']
    topic = plan.get('topic', '')
    request_type = plan.get('request_type', 'general')
    
    try:
        # 获取学生知识图谱
        db = SessionLocal()
        try:
            repo = StudentRepository(db)
            student_graph = repo.get_with_knowledge_graph(state['student_id'])
        finally:
            db.close()
        
        # 初始化 LLM
        llm = ChatOpenAI(
            model=settings.llm_model,
            openai_api_key=settings.dashscope_api_key,
            openai_api_base=settings.openai_api_base,
            temperature=0.7,
            max_tokens=2000
        )
        
        # 根据请求类型生成不同的提示词
        if request_type == 'concept':
            # 概念讲解
            prompt = f"""
你是一个专业的AI教师，正在帮助学生理解概念。

学生请求：{state['request']}
主题：{topic}
学生水平：{student_graph.get('level', 'high') if student_graph else 'high'}

要求：
1. 使用简单易懂的语言
2. 包含类比和实际例子
3. 结构清晰，重点突出
4. 控制长度在800字以内
5. 鼓励性语言，增强学习信心

请按以下格式回复：
- 概念定义：简要定义
- 核心要点：3-5个关键点
- 类比举例：生活化的类比
- 实际应用：实际应用场景
- 常见误区：容易混淆的点
- 鼓励话语：鼓励继续学习
"""
        elif request_type == 'practice':
            # 练习题
            prompt = f"""
你是一个专业的AI教师，正在为学生提供练习题。

主题：{topic}
学生水平：{student_graph.get('level', 'high') if student_graph else 'high'}

要求：
1. 提供3-5道练习题
2. 难度适中
3. 包含答案和解析
4. 从简单到困难递进

请生成练习题并给出详细解析。
"""
        elif request_type == 'review':
            # 复习总结
            prompt = f"""
你是一个专业的AI教师，正在帮助学生复习。

主题：{topic}
学生已掌握的知识点：{student_graph.get('concepts', {}) if student_graph else {}}

要求：
1. 总结核心知识点
2. 指出薄弱环节
3. 提供复习建议
4. 强调重点和难点

请生成复习内容和个性化建议。
"""
        else:
            # 通用回答
            prompt = f"""
你是一个专业的AI教师。

学生请求：{state['request']}

请提供专业、清晰、有帮助的回答，鼓励学生继续学习。
"""
        
        # 调用 LLM
        response = llm.invoke(prompt)
        response_text = response.content
        
        print(f"✅ LLM 生成回复成功")
        
    except Exception as e:
        print(f"⚠️  LLM 调用失败，使用默认回复: {e}")
        # 降级到默认回复
        response_text = f"好的，我来帮你学习 {topic}。\n\n"
        response_text += "这个概念非常重要，让我们一步步来理解...\n\n"
        response_text += "（LLM调用失败，这是默认回复）"
    
    return {
        **state,
        "response": response_text,
        "agent_results": {
            "success": True,
            "content": response_text
        }
    }


def synthesize_results(state: TeachingState) -> TeachingState:
    """综合结果生成回复"""
    print("📤 生成最终回复...")
    
    # 添加后续建议
    response = state['response']
    response += "\n\n💡 建议: 继续练习以巩固理解"
    
    return {
        **state,
        "response": response
    }


def save_session_record(state: TeachingState) -> TeachingState:
    """保存学习记录到数据库"""
    print("💾 保存学习记录...")

    session_id = f"session_{int(datetime.utcnow().timestamp())}"

    try:
        db = SessionLocal()
        try:
            from src.database.models import LearningHistory
            plan = state.get("teaching_plan", {})
            history = LearningHistory(
                student_id=state["student_id"],
                topic=plan.get("topic", state["request"]),
                subject="general",
                duration=plan.get("estimated_duration", 10),
                phase=state.get("current_phase", "introduction"),
                success=True,
                notes=state.get("response", "")[:500] if state.get("response") else None,
            )
            db.add(history)
            db.commit()
            print("✅ 学习记录已保存")
        except Exception as e:
            db.rollback()
            print(f"⚠️  保存学习记录失败: {e}")
        finally:
            db.close()
    except Exception as e:
        print(f"⚠️  数据库连接失败: {e}")

    return {
        **state,
        "session_id": session_id
    }


# 构建 LangGraph 工作流
teaching_graph = StateGraph(TeachingState)

# 添加节点
teaching_graph.add_node("analyze_needs", analyze_needs)
teaching_graph.add_node("create_plan", create_teaching_plan)
teaching_graph.add_node("execute_plan", execute_teaching_plan)
teaching_graph.add_node("synthesize", synthesize_results)
teaching_graph.add_node("save_record", save_session_record)

# 添加边
teaching_graph.set_entry_point("analyze_needs")
teaching_graph.add_edge("analyze_needs", "create_plan")
teaching_graph.add_edge("create_plan", "execute_plan")
teaching_graph.add_edge("execute_plan", "synthesize")
teaching_graph.add_edge("synthesize", "save_record")
teaching_graph.add_edge("save_record", END)

# 编译图
teaching_app = teaching_graph.compile()
