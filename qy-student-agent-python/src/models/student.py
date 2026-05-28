from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class RegisterStudentRequest(BaseModel):
    studentId: str
    name: str
    level: str  # elementary, middle, high, college, professional
    learningStyle: str = "visual"  # visual, auditory, kinesthetic, reading


class StudentResponse(BaseModel):
    student_id: str
    name: str
    level: str
    learning_style: str
    total_sessions: int = 0
    total_learning_minutes: int = 0
    average_score: float = 0.0
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class ConceptData(BaseModel):
    conceptName: str
    subject: str = "general"
    masteryLevel: int = 0
    timesPracticed: int = 0
    timesCorrect: int = 0
    lastReviewed: Optional[datetime] = None
    nextReview: Optional[datetime] = None


class KnowledgeGraphResponse(BaseModel):
    studentId: str
    name: str
    level: str
    concepts: Dict[str, ConceptData] = {}
    learningHistory: List[Dict[str, Any]] = []
    preferences: Dict[str, Any] = {}
    statistics: Dict[str, Any] = {}
