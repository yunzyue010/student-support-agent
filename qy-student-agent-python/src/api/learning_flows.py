"""
学习流程 API
对应 TypeScript 版本的 server.ts 中的学习流程相关路由
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from src.database.connection import get_db
from src.database.models import LearningFlow
from src.models.learning_flow import LearningFlowCreate, FlowProgressUpdate
from datetime import datetime
import time

router = APIRouter()


@router.post("/learning-flows")
async def create_learning_flow(req: LearningFlowCreate, db: Session = Depends(get_db)):
    """创建学习流程"""
    try:
        flow_id = f"flow_{int(time.time())}_{hash(req.studentId + req.topic) % 10000:04d}"
        now = datetime.utcnow()
        
        flow = LearningFlow(
            flow_id=flow_id,
            student_id=req.studentId,
            topic=req.topic,
            subject=req.subject or "general",
            current_phase="learn",
            started_at=now,
            last_accessed_at=now
        )
        
        db.add(flow)
        db.commit()
        db.refresh(flow)
        
        return {
            "success": True,
            "data": {
                "flowId": flow.flow_id,
                "studentId": flow.student_id,
                "topic": flow.topic,
                "subject": flow.subject,
                "currentPhase": flow.current_phase,
                "phaseProgress": {
                    "learn": {"completed": False, "progress": 0, "lastAccessedAt": now.isoformat()},
                    "practice": {"completed": False, "progress": 0, "lastAccessedAt": now.isoformat()},
                    "test": {"completed": False, "progress": 0, "lastAccessedAt": now.isoformat()}
                },
                "startedAt": now.isoformat(),
                "lastAccessedAt": now.isoformat()
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/students/{student_id}/unfinished-flow")
async def get_unfinished_flow(student_id: str, topic: str = None, db: Session = Depends(get_db)):
    """获取未完成的学习流程"""
    try:
        query = db.query(LearningFlow).filter(
            LearningFlow.student_id == student_id,
            LearningFlow.current_phase.notin_(["completed", "abandoned"])
        )
        
        if topic:
            query = query.filter(LearningFlow.topic == topic)
        
        flow = query.order_by(LearningFlow.last_accessed_at.desc()).first()
        
        if not flow:
            return {"success": True, "data": None}
        
        return {
            "success": True,
            "data": format_learning_flow(flow)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/learning-flows/{flow_id}")
async def get_learning_flow(flow_id: str, db: Session = Depends(get_db)):
    """获取学习流程详情"""
    flow = db.query(LearningFlow).filter(LearningFlow.flow_id == flow_id).first()
    
    if not flow:
        raise HTTPException(status_code=404, detail="流程不存在")
    
    return {
        "success": True,
        "data": format_learning_flow(flow)
    }


@router.put("/learning-flows/{flow_id}/progress")
async def update_flow_progress(flow_id: str, req: FlowProgressUpdate, db: Session = Depends(get_db)):
    """更新流程阶段进度"""
    flow = db.query(LearningFlow).filter(LearningFlow.flow_id == flow_id).first()
    
    if not flow:
        raise HTTPException(status_code=404, detail="流程不存在")
    
    now = datetime.utcnow()
    
    # 更新对应阶段的进度
    if req.phase == "learn":
        flow.learn_progress = req.progress
        flow.learn_completed = req.progress >= 100
        flow.learn_last_accessed = now
        if req.data:
            flow.learn_data = str(req.data)
    elif req.phase == "practice":
        flow.practice_progress = req.progress
        flow.practice_completed = req.progress >= 100
        flow.practice_last_accessed = now
        if req.data:
            flow.practice_data = str(req.data)
    elif req.phase == "test":
        flow.test_progress = req.progress
        flow.test_completed = req.progress >= 100
        flow.test_last_accessed = now
        if req.data:
            flow.test_data = str(req.data)
    else:
        raise HTTPException(status_code=400, detail="无效的阶段")
    
    flow.last_accessed_at = now
    db.commit()
    
    return {"success": True, "message": "进度已更新"}


@router.put("/learning-flows/{flow_id}/phase")
async def update_flow_phase(flow_id: str, req: dict, db: Session = Depends(get_db)):
    """更新流程当前阶段"""
    flow = db.query(LearningFlow).filter(LearningFlow.flow_id == flow_id).first()
    
    if not flow:
        raise HTTPException(status_code=404, detail="流程不存在")
    
    current_phase = req.get("currentPhase")
    if not current_phase:
        raise HTTPException(status_code=400, detail="缺少必要参数: currentPhase")
    
    flow.current_phase = current_phase
    flow.last_accessed_at = datetime.utcnow()
    db.commit()
    
    return {"success": True, "message": "阶段已更新"}


@router.put("/learning-flows/{flow_id}/complete")
async def complete_flow(flow_id: str, db: Session = Depends(get_db)):
    """完成流程"""
    flow = db.query(LearningFlow).filter(LearningFlow.flow_id == flow_id).first()
    
    if not flow:
        raise HTTPException(status_code=404, detail="流程不存在")
    
    now = datetime.utcnow()
    flow.current_phase = "completed"
    flow.completed_at = now
    flow.last_accessed_at = now
    db.commit()
    
    return {"success": True, "message": "流程已完成"}


@router.put("/learning-flows/{flow_id}/abandon")
async def abandon_flow(flow_id: str, db: Session = Depends(get_db)):
    """放弃流程"""
    flow = db.query(LearningFlow).filter(LearningFlow.flow_id == flow_id).first()
    
    if not flow:
        raise HTTPException(status_code=404, detail="流程不存在")
    
    flow.current_phase = "abandoned"
    flow.last_accessed_at = datetime.utcnow()
    db.commit()
    
    return {"success": True, "message": "流程已放弃"}


@router.get("/students/{student_id}/active-flows")
async def get_active_flows(student_id: str, db: Session = Depends(get_db)):
    """获取学生的所有活跃流程"""
    flows = db.query(LearningFlow).filter(
        LearningFlow.student_id == student_id,
        LearningFlow.current_phase.notin_(["completed", "abandoned"])
    ).order_by(LearningFlow.last_accessed_at.desc()).all()
    
    return {
        "success": True,
        "data": [format_learning_flow(flow) for flow in flows]
    }


def format_learning_flow(flow: LearningFlow) -> dict:
    """格式化学习流程数据"""
    return {
        "flowId": flow.flow_id,
        "studentId": flow.student_id,
        "topic": flow.topic,
        "subject": flow.subject,
        "currentPhase": flow.current_phase,
        "phaseProgress": {
            "learn": {
                "completed": flow.learn_completed,
                "progress": flow.learn_progress or 0,
                "lastAccessedAt": flow.learn_last_accessed.isoformat() if flow.learn_last_accessed else None,
                "data": flow.learn_data
            },
            "practice": {
                "completed": flow.practice_completed,
                "progress": flow.practice_progress or 0,
                "lastAccessedAt": flow.practice_last_accessed.isoformat() if flow.practice_last_accessed else None,
                "data": flow.practice_data
            },
            "test": {
                "completed": flow.test_completed,
                "progress": flow.test_progress or 0,
                "lastAccessedAt": flow.test_last_accessed.isoformat() if flow.test_last_accessed else None,
                "data": flow.test_data
            }
        },
        "startedAt": flow.started_at.isoformat() if flow.started_at else None,
        "lastAccessedAt": flow.last_accessed_at.isoformat() if flow.last_accessed_at else None,
        "completedAt": flow.completed_at.isoformat() if flow.completed_at else None
    }
