"""
会话管理数据仓库
"""
from sqlalchemy.orm import Session
from src.database.models import TeachingSession
from typing import Optional, Dict, Any
from datetime import datetime


class SessionRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_session(self, session_id: str, student_id: str, topic: str) -> TeachingSession:
        """创建教学会话"""
        session = TeachingSession(
            session_id=session_id,
            student_id=student_id,
            topic=topic,
            current_phase="introduction",
            messages="[]",
            started_at=datetime.utcnow()
        )
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        return session

    def get_by_id(self, session_id: str) -> Optional[TeachingSession]:
        """根据ID获取会话"""
        return self.db.query(TeachingSession).filter(
            TeachingSession.session_id == session_id
        ).first()

    def update_session(self, session_id: str, updates: Dict[str, Any]) -> Optional[TeachingSession]:
        """更新会话信息"""
        session = self.get_by_id(session_id)
        if not session:
            return None
        
        for key, value in updates.items():
            if hasattr(session, key):
                setattr(session, key, value)
        
        session.last_activity_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(session)
        return session

    def close_session(self, session_id: str) -> Optional[TeachingSession]:
        """关闭会话"""
        session = self.get_by_id(session_id)
        if not session:
            return None
        
        session.current_phase = "completed"
        session.completed_at = datetime.utcnow()
        session.last_activity_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(session)
        return session

    def get_student_sessions(self, student_id: str, limit: int = 20) -> list:
        """获取学生的会话列表"""
        sessions = self.db.query(TeachingSession).filter(
            TeachingSession.student_id == student_id
        ).order_by(TeachingSession.started_at.desc()).limit(limit).all()
        
        return [
            {
                "sessionId": s.session_id,
                "topic": s.topic,
                "currentPhase": s.current_phase,
                "startedAt": s.started_at.isoformat() if s.started_at else None,
                "lastActivityAt": s.last_activity_at.isoformat() if s.last_activity_at else None,
                "completedAt": s.completed_at.isoformat() if s.completed_at else None
            }
            for s in sessions
        ]
