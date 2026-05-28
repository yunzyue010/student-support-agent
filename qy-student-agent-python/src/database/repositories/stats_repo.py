"""
统计和报告数据仓库
"""
from sqlalchemy.orm import Session
from sqlalchemy import func
from src.database.models import Student, Concept, LearningHistory, TeachingSession
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta


class StatsRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_student_stats(self, student_id: Optional[str] = None, period: str = "week") -> Dict[str, Any]:
        """获取学生学习统计数据"""
        now = datetime.utcnow()
        
        # 计算周期
        if period == "week":
            days = 7
        elif period == "month":
            days = 30
        else:
            days = None
        
        if student_id:
            # 获取特定学生的统计
            student = self.db.query(Student).filter(Student.student_id == student_id).first()
            if not student:
                return {}
            
            # 基础统计
            stats = {
                "totalSessions": student.total_sessions,
                "totalMinutes": student.total_learning_minutes,
                "averageScore": student.average_score,
                "streakDays": student.streak_days,
                "lastActiveDate": student.last_active_date.isoformat() if student.last_active_date else None
            }
            
            # 获取近期活动
            query = self.db.query(LearningHistory).filter(
                LearningHistory.student_id == student_id
            ).order_by(LearningHistory.session_date.desc())
            
            if days:
                cutoff_date = now - timedelta(days=days)
                query = query.filter(LearningHistory.session_date >= cutoff_date)
            
            recent_history = query.limit(100).all()
            
            # 构建近期活动
            recent_activity = []
            for h in recent_history:
                recent_activity.append({
                    "date": h.session_date.isoformat(),
                    "topic": h.topic,
                    "duration": h.duration,
                    "phase": h.phase,
                    "success": h.success,
                    "score": h.score,
                    "conceptsMastered": len(h.concepts_mastered) if h.concepts_mastered else 0
                })
            
            stats["recentActivity"] = recent_activity
            
            # 按主题统计
            topic_stats = self.db.query(
                LearningHistory.topic,
                func.count(LearningHistory.id).label('count'),
                func.avg(LearningHistory.score).label('avg_score'),
                func.sum(LearningHistory.duration).label('total_duration')
            ).filter(
                LearningHistory.student_id == student_id
            ).group_by(LearningHistory.topic).all()
            
            stats["topicStats"] = [
                {
                    "topic": t.topic,
                    "sessions": t.count,
                    "avgScore": float(t.avg_score) if t.avg_score else 0,
                    "totalMinutes": int(t.total_duration) if t.total_duration else 0
                }
                for t in topic_stats
            ]
            
            return stats
        else:
            # 获取所有学生的全局统计
            total_students = self.db.query(func.count(Student.student_id)).scalar()
            total_sessions = self.db.query(func.count(TeachingSession.session_id)).scalar()
            
            if days:
                cutoff_date = now - timedelta(days=days)
                recent_sessions = self.db.query(func.count(TeachingSession.session_id)).filter(
                    TeachingSession.started_at >= cutoff_date
                ).scalar()
            else:
                recent_sessions = total_sessions
            
            return {
                "totalStudents": total_students,
                "totalSessions": total_sessions,
                "recentSessions": recent_sessions,
                "period": period
            }

    def generate_learning_report(self, student_id: str, period: str = "week") -> Dict[str, Any]:
        """生成学习报告"""
        student = self.db.query(Student).filter(Student.student_id == student_id).first()
        if not student:
            return None
        
        # 获取知识图谱
        concepts = self.db.query(Concept).filter(Concept.student_id == student_id).all()
        
        # 分析薄弱概念 (< 60分)
        weak_concepts = []
        strong_concepts = []
        all_concepts = []
        
        for concept in concepts:
            concept_data = {
                "name": concept.concept_name,
                "mastery": concept.mastery_level,
                "practiced": concept.times_practiced,
                "subject": concept.subject
            }
            all_concepts.append(concept_data)
            
            if concept.mastery_level < 60:
                weak_concepts.append(concept_data)
            elif concept.mastery_level >= 80:
                strong_concepts.append(concept_data)
        
        # 计算平均掌握度
        avg_mastery = sum(c.mastery_level for c in concepts) / len(concepts) if concepts else 0
        
        # 获取统计数据
        now = datetime.utcnow()
        if period == "week":
            days = 7
        elif period == "month":
            days = 30
        else:
            days = 9999
        
        cutoff_date = now - timedelta(days=days)
        
        recent_history = self.db.query(LearningHistory).filter(
            LearningHistory.student_id == student_id,
            LearningHistory.session_date >= cutoff_date
        ).order_by(LearningHistory.session_date.desc()).all()
        
        # 构建近期活动
        recent_activity = []
        for h in recent_history:
            recent_activity.append({
                "date": h.session_date.isoformat(),
                "topic": h.topic,
                "duration": h.duration,
                "phase": h.phase,
                "success": h.success,
                "score": h.score
            })
        
        # 生成学习建议
        suggestions = []
        
        if weak_concepts:
            weak_names = [c["name"] for c in weak_concepts[:3]]
            suggestions.append(f"重点复习薄弱概念：{'、'.join(weak_names)}")
        
        if strong_concepts:
            strong_names = [c["name"] for c in strong_concepts[:2]]
            suggestions.append(f"可以进行进阶学习：{'、'.join(strong_names)}")
        
        total_study_time = student.total_learning_minutes
        if total_study_time < 60:
            suggestions.append("建议增加学习时间，每天至少30分钟")
        elif total_study_time > 180:
            suggestions.append("学习时间充足，注意适当休息")
        
        if student.total_sessions == 0:
            suggestions.append("开始你的第一次学习吧！")
        
        suggestions.append("保持连续学习，建立学习习惯")
        
        # 计算测试通过率
        test_sessions = [h for h in recent_history if h.phase == "test" and h.score is not None]
        test_pass_rate = 0
        if test_sessions:
            passed = sum(1 for h in test_sessions if h.score >= 60)
            test_pass_rate = round((passed / len(test_sessions)) * 100)
        
        # 构建报告
        report = {
            "studentId": student.student_id,
            "studentName": student.name,
            "period": period,
            "generatedAt": now.isoformat(),
            
            "statistics": {
                "totalStudyTime": student.total_learning_minutes,
                "totalSessions": student.total_sessions,
                "totalConcepts": len(concepts),
                "masteredConcepts": len(strong_concepts),
                "weakConcepts": len(weak_concepts),
                "averageMastery": round(avg_mastery, 2)
            },
            
            "conceptAnalysis": {
                "weak": weak_concepts,
                "strong": strong_concepts,
                "all": all_concepts
            },
            
            "suggestions": suggestions,
            "recentActivity": recent_activity,
            
            "achievements": {
                "streakDays": student.streak_days,
                "totalHours": student.total_learning_minutes // 60,
                "masteredConcepts": len(strong_concepts),
                "testPassRate": test_pass_rate
            }
        }
        
        return report
