"""
会话管理 API
对应 TypeScript 版本的 sessions 路由
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from src.database.connection import get_db
from src.database.repositories.session_repo import SessionRepository
import time

router = APIRouter()


@router.get("/sessions/{session_id}")
async def get_session(session_id: str, db: Session = Depends(get_db)):
    """获取会话详情"""
    try:
        repo = SessionRepository(db)
        session = repo.get_by_id(session_id)
        
        if not session:
            raise HTTPException(status_code=404, detail="会话不存在")
        
        return {
            "success": True,
            "data": {
                "sessionId": session.session_id,
                "studentId": session.student_id,
                "topic": session.topic,
                "currentPhase": session.current_phase,
                "progress": session.progress,
                "affectiveState": session.affective_state,
                "messages": session.messages,
                "startedAt": session.started_at.isoformat() if session.started_at else None,
                "lastActivityAt": session.last_activity_at.isoformat() if session.last_activity_at else None,
                "completedAt": session.completed_at.isoformat() if session.completed_at else None
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/sessions/{session_id}/close")
async def close_session(session_id: str, db: Session = Depends(get_db)):
    """关闭会话"""
    try:
        repo = SessionRepository(db)
        session = repo.close_session(session_id)
        
        if not session:
            raise HTTPException(status_code=404, detail="会话不存在")
        
        return {
            "success": True,
            "message": "会话已关闭",
            "data": {
                "sessionId": session.session_id,
                "completedAt": session.completed_at.isoformat() if session.completed_at else None
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/students/{student_id}/sessions")
async def get_student_sessions(
    student_id: str,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """获取学生的会话列表"""
    try:
        repo = SessionRepository(db)
        sessions = repo.get_student_sessions(student_id, limit)
        
        return {
            "success": True,
            "data": sessions
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
