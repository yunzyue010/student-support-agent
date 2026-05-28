from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, Text, ForeignKey, Index
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime

Base = declarative_base()


class Student(Base):
    """学生知识图谱表"""
    __tablename__ = 'students'

    student_id = Column(String(100), primary_key=True)
    name = Column(String(200), nullable=False)
    level = Column(String(50), nullable=False)  # elementary, middle, high, college, professional
    learning_style = Column(String(50), default='visual')
    attention_span = Column(Integer, default=25)
    preferred_difficulty = Column(Integer, default=3)
    total_sessions = Column(Integer, default=0)
    total_learning_minutes = Column(Integer, default=0)
    average_score = Column(Float, default=0.0)
    streak_days = Column(Integer, default=0)
    last_active_date = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    concepts = relationship("Concept", back_populates="student", cascade="all, delete-orphan")
    learning_history = relationship("LearningHistory", back_populates="student", cascade="all, delete-orphan")


class Concept(Base):
    """概念掌握度表"""
    __tablename__ = 'concepts'
    __table_args__ = (
        Index('idx_student', 'student_id'),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(String(100), ForeignKey('students.student_id', ondelete='CASCADE'), nullable=False)
    concept_name = Column(String(200), nullable=False)
    subject = Column(String(50), default='general')
    mastery_level = Column(Integer, default=0)
    last_reviewed = Column(DateTime)
    next_review = Column(DateTime)
    common_mistakes = Column(Text, default='[]')  # JSON string
    related_concepts = Column(Text, default='[]')  # JSON string
    times_practiced = Column(Integer, default=0)
    times_correct = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    student = relationship("Student", back_populates="concepts")


class LearningHistory(Base):
    """学习历史表"""
    __tablename__ = 'learning_history'
    __table_args__ = (
        Index('idx_student_date', 'student_id', 'session_date'),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(String(100), ForeignKey('students.student_id', ondelete='CASCADE'), nullable=False)
    topic = Column(String(200), nullable=False)
    subject = Column(String(50), default='general')
    duration = Column(Integer, nullable=False)
    phase = Column(String(50))
    success = Column(Boolean, default=False)
    score = Column(Float)
    concepts_mastered = Column(Text, default='[]')  # JSON string
    concepts_need_review = Column(Text, default='[]')  # JSON string
    problems_attempted = Column(Integer, default=0)
    problems_correct = Column(Integer, default=0)
    notes = Column(Text)
    emotion_state = Column(Text)  # JSON string
    session_date = Column(DateTime, default=datetime.utcnow)

    student = relationship("Student", back_populates="learning_history")


class TeachingSession(Base):
    """教学会话表"""
    __tablename__ = 'teaching_sessions'

    session_id = Column(String(100), primary_key=True)
    student_id = Column(String(100), ForeignKey('students.student_id', ondelete='CASCADE'), nullable=False)
    topic = Column(String(200), nullable=False)
    current_phase = Column(String(50))
    progress = Column(Text)  # JSON string
    affective_state = Column(Text)  # JSON string
    messages = Column(Text, default='[]')  # JSON string
    started_at = Column(DateTime, default=datetime.utcnow)
    last_activity_at = Column(DateTime)
    completed_at = Column(DateTime)


class LearningFlow(Base):
    """学习流程表"""
    __tablename__ = 'learning_flows'
    __table_args__ = (
        Index('idx_student_phase', 'student_id', 'current_phase'),
    )

    flow_id = Column(String(100), primary_key=True)
    student_id = Column(String(100), ForeignKey('students.student_id', ondelete='CASCADE'), nullable=False)
    topic = Column(String(200), nullable=False)
    subject = Column(String(50), default='general')
    current_phase = Column(String(50), default='learn')  # learn, practice, test, completed, abandoned
    
    # Learn 阶段
    learn_progress = Column(Integer, default=0)
    learn_completed = Column(Boolean, default=False)
    learn_data = Column(Text)  # JSON string
    learn_last_accessed = Column(DateTime)
    
    # Practice 阶段
    practice_progress = Column(Integer, default=0)
    practice_completed = Column(Boolean, default=False)
    practice_data = Column(Text)  # JSON string
    practice_last_accessed = Column(DateTime)
    
    # Test 阶段
    test_progress = Column(Integer, default=0)
    test_completed = Column(Boolean, default=False)
    test_data = Column(Text)  # JSON string
    test_last_accessed = Column(DateTime)
    
    started_at = Column(DateTime)
    last_accessed_at = Column(DateTime)
    completed_at = Column(DateTime)


class ContentCache(Base):
    """AI 内容缓存表"""
    __tablename__ = 'content_cache'
    __table_args__ = (
        Index('idx_cache_key', 'cache_key'),
        Index('idx_cache_type', 'content_type'),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    cache_key = Column(String(500), unique=True, nullable=False)
    content_type = Column(String(50), nullable=False)  # explain, practice, flashcard, mindmap, recommend
    topic = Column(String(200), nullable=False)
    params = Column(Text, default='{}')  # JSON string
    content = Column(Text, nullable=False)  # JSON string
    hit_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
