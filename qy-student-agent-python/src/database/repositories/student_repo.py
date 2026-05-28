from sqlalchemy.orm import Session
from src.database.models import Student, Concept, LearningHistory
from typing import Optional, List, Dict, Any
import json
from datetime import datetime


class StudentRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, student_id: str, name: str, level: str, learning_style: str = "visual") -> Student:
        """创建学生"""
        student = Student(
            student_id=student_id,
            name=name,
            level=level,
            learning_style=learning_style
        )
        self.db.add(student)
        self.db.commit()
        self.db.refresh(student)
        return student

    def get_by_id(self, student_id: str) -> Optional[Student]:
        """根据ID获取学生"""
        return self.db.query(Student).filter(Student.student_id == student_id).first()

    def list_all(self) -> List[Student]:
        """获取所有学生"""
        return self.db.query(Student).order_by(Student.updated_at.desc()).all()

    def get_with_knowledge_graph(self, student_id: str) -> Optional[Dict[str, Any]]:
        """获取学生及其知识图谱"""
        student = self.get_by_id(student_id)
        if not student:
            return None

        # 获取概念
        concepts = self.db.query(Concept).filter(Concept.student_id == student_id).all()
        concepts_dict = {}
        for concept in concepts:
            concepts_dict[concept.concept_name] = {
                "conceptName": concept.concept_name,
                "subject": concept.subject,
                "masteryLevel": concept.mastery_level,
                "timesPracticed": concept.times_practiced,
                "timesCorrect": concept.times_correct,
                "lastReviewed": concept.last_reviewed.isoformat() if concept.last_reviewed else None,
                "nextReview": concept.next_review.isoformat() if concept.next_review else None
            }

        # 获取学习历史
        history = self.db.query(LearningHistory).filter(
            LearningHistory.student_id == student_id
        ).order_by(LearningHistory.session_date.desc()).limit(100).all()

        return {
            "studentId": student.student_id,
            "name": student.name,
            "level": student.level,
            "concepts": concepts_dict,
            "learningHistory": [
                {
                    "date": h.session_date.isoformat(),
                    "topic": h.topic,
                    "duration": h.duration,
                    "phase": h.phase,
                    "score": h.score
                }
                for h in history
            ],
            "preferences": {
                "preferredLearningStyle": student.learning_style,
                "attentionSpanMinutes": student.attention_span,
                "preferredDifficulty": student.preferred_difficulty
            },
            "statistics": {
                "totalSessions": student.total_sessions,
                "totalLearningMinutes": student.total_learning_minutes,
                "averageScore": student.average_score,
                "streakDays": student.streak_days,
                "lastActiveDate": student.last_active_date.isoformat() if student.last_active_date else None
            }
        }

    def update_session_stats(self, student_id: str, duration: int, score: Optional[float] = None):
        """更新学生学习统计"""
        student = self.get_by_id(student_id)
        if not student:
            return

        student.total_sessions += 1
        student.total_learning_minutes += duration
        if score is not None:
            # 计算新的平均分
            total_score = student.average_score * (student.total_sessions - 1) + score
            student.average_score = total_score / student.total_sessions

        student.last_active_date = datetime.utcnow()
        self.db.commit()

    def get_today_learning_minutes(self, student_id: str) -> int:
        """获取今日学习时长(分钟)"""
        today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        
        from sqlalchemy import func
        result = self.db.query(
            func.coalesce(func.sum(LearningHistory.duration), 0)
        ).filter(
            LearningHistory.student_id == student_id,
            LearningHistory.session_date >= today_start
        ).scalar()
        
        return result or 0
