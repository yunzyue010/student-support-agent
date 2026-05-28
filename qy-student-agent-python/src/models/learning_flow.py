from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime


class LearningFlowCreate(BaseModel):
    studentId: str
    topic: str
    subject: Optional[str] = "general"


class LearningFlowResponse(BaseModel):
    flowId: str
    studentId: str
    topic: str
    subject: str
    currentPhase: str = "learn"
    phaseProgress: Dict[str, Any] = {}
    startedAt: Optional[datetime] = None
    lastAccessedAt: Optional[datetime] = None
    completedAt: Optional[datetime] = None


class FlowProgressUpdate(BaseModel):
    phase: str  # learn, practice, test
    progress: int  # 0-100
    data: Optional[Dict[str, Any]] = None
