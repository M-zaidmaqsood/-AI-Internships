import uuid
from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, EmailStr, ConfigDict

from app.models import UserRole, RiskLevel


# ---------- Auth / User ----------

class UserCreate(BaseModel):
    email: EmailStr
    full_name: str
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: EmailStr
    full_name: str
    role: UserRole
    created_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- Document ----------

class DocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    filename: str
    file_type: str
    status: str
    created_at: datetime


# ---------- Analysis ----------

class RiskFlagOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    clause_text: str
    risk_level: RiskLevel
    explanation: str
    category: Optional[str] = None


class AnalysisOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    summary: Optional[str] = None
    compliance_score: Optional[float] = None
    overall_risk_level: Optional[RiskLevel] = None
    risk_flags: List[RiskFlagOut] = []


class QARequest(BaseModel):
    question: str


class QAResponse(BaseModel):
    answer: str
    sources: List[str] = []
