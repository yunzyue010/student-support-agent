"""
教学 API
对应 TypeScript 版本的 server.ts 中的教学相关路由
"""
from fastapi import APIRouter, HTTPException
from sse_starlette.sse import EventSourceResponse
from src.graphs.teaching_graph import teaching_app
from src.database.connection import SessionLocal
from src.database.repositories.student_repo import StudentRepository
from src.tools.safety_checker import SafetyChecker
from src.tools.memory_manager import UnifiedMemoryManager
import json
import asyncio

router = APIRouter()

# 全局内存管理器
memory_manager = UnifiedMemoryManager()


@router.post("/teach")
async def teach(req: dict):
    """处理教学请求(非流式)"""
    try:
        student_id = req.get("studentId")
        request = req.get("request")
        
        if not student_id or not request:
            raise HTTPException(status_code=400, detail="缺少必要参数: studentId, request")
        
        # 安全检查
        safety_result = SafetyChecker.check_student_request(request)
        if not safety_result["approved"]:
            raise HTTPException(
                status_code=400, 
                detail=f"请求未通过安全检查: {safety_result['reason']}"
            )
        
        # 检查学生是否存在
        db = SessionLocal()
        try:
            repo = StudentRepository(db)
            student = repo.get_by_id(student_id)
            if not student:
                raise HTTPException(status_code=404, detail=f"学生 {student_id} 不存在")
        finally:
            db.close()
        
        print(f"📝 学生 {student_id} 请求: {request}")
        
        # 记录到内存
        session_id = f"session_{int(asyncio.get_event_loop().time())}"
        memory_manager.update_student_profile(student_id, {"lastRequest": request})
        
        # 调用 LangGraph 教学流程
        initial_state = {
            "student_id": student_id,
            "request": request,
            "knowledge_graph": {},
            "current_phase": "introduction",
            "teaching_plan": {},
            "agent_results": {},
            "response": "",
            "emotion_state": {},
            "session_id": "",
            "safety_approved": True,
            "safety_reason": None
        }
        
        result = await teaching_app.ainvoke(initial_state)
        
        return {
            "success": True,
            "data": {
                "success": True,
                "content": result["response"],
                "sessionId": result["session_id"],
                "memoryContext": memory_manager.get_student_profile(student_id)
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        print(f"处理教学请求失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/teach/stream")
async def teach_stream(req: dict):
    """处理教学请求(流式输出 - SSE)"""
    async def event_generator():
        try:
            student_id = req.get("studentId")
            request = req.get("request")
            
            # 安全检查
            safety_result = SafetyChecker.check_student_request(request)
            if not safety_result["approved"]:
                yield {"event": "message", "data": json.dumps({"type": "error", "message": f"请求未通过安全检查: {safety_result['reason']}"})}
                return
            
            # 发送开始事件
            yield {"event": "message", "data": json.dumps({"type": "start", "message": "开始生成回复..."})}
            
            # 调用 LangGraph 流式 API
            initial_state = {
                "student_id": student_id,
                "request": request,
                "knowledge_graph": {},
                "current_phase": "introduction",
                "teaching_plan": {},
                "agent_results": {},
                "response": "",
                "emotion_state": {},
                "session_id": "",
                "safety_approved": True,
                "safety_reason": None
            }
            
            # 流式执行
            chunk_index = 0
            async for chunk in teaching_app.astream(initial_state):
                chunk_index += 1
                yield {
                    "event": "message",
                    "data": json.dumps({
                        "type": "chunk",
                        "index": chunk_index,
                        "content": str(chunk)
                    })
                }
                await asyncio.sleep(0.1)  # 模拟打字效果
            
            # 发送完成事件
            yield {"event": "message", "data": json.dumps({"type": "done"})}
            
        except Exception as e:
            yield {
                "event": "message",
                "data": json.dumps({"type": "error", "message": str(e)})
            }
    
    return EventSourceResponse(event_generator())
