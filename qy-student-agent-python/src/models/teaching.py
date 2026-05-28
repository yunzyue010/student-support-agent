from pydantic import BaseModel, Field
from typing import Optional, Dict, Any


class TeachRequest(BaseModel):
    studentId: str
    request: str


class TeachResponse(BaseModel):
    success: bool
    data: Dict[str, Any]


class SafetyCheckResult(BaseModel):
    approved: bool
    reason: Optional[str] = None
    suggestion: Optional[str] = None
