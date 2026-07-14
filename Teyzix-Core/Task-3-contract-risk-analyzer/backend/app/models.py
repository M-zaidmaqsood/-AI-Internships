import uuid
import enum
from datetime import datetime

from sqlalchemy import Column, String, Integer, Float, DateTime, ForeignKey, Text, Enum
from sqlalchemy.orm import relationship

from app.database import Base, GUID


class UserRole(str, enum.Enum):
    admin = "admin"
    user = "user"


class RiskLevel(str, enum.Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class User(Base):
    __tablename__ = "users"

    id = Column(GUID, primary_key=True, default=uuid.uuid4)
    email = Column(String, unique=True, index=True, nullable=False)
    full_name = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(Enum(UserRole), default=UserRole.user, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    documents = relationship("Document", back_populates="owner", cascade="all, delete-orphan")


class Document(Base):
    __tablename__ = "documents"

    id = Column(GUID, primary_key=True, default=uuid.uuid4)
    owner_id = Column(GUID, ForeignKey("users.id"), nullable=False)
    filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_type = Column(String, nullable=False)  # pdf, docx, txt
    extracted_text = Column(Text, nullable=True)
    faiss_index_path = Column(String, nullable=True)
    status = Column(String, default="uploaded")  # uploaded, processing, analyzed, failed
    created_at = Column(DateTime, default=datetime.utcnow)

    owner = relationship("User", back_populates="documents")
    analysis = relationship("AnalysisResult", back_populates="document", uselist=False, cascade="all, delete-orphan")
    risk_flags = relationship("RiskFlag", back_populates="document", cascade="all, delete-orphan")


class AnalysisResult(Base):
    __tablename__ = "analysis_results"

    id = Column(GUID, primary_key=True, default=uuid.uuid4)
    document_id = Column(GUID, ForeignKey("documents.id"), nullable=False, unique=True)
    summary = Column(Text, nullable=True)
    compliance_score = Column(Float, nullable=True)  # 0-100
    overall_risk_level = Column(Enum(RiskLevel), nullable=True)
    key_clauses = Column(Text, nullable=True)  # JSON string
    created_at = Column(DateTime, default=datetime.utcnow)

    document = relationship("Document", back_populates="analysis")


class RiskFlag(Base):
    __tablename__ = "risk_flags"

    id = Column(GUID, primary_key=True, default=uuid.uuid4)
    document_id = Column(GUID, ForeignKey("documents.id"), nullable=False)
    clause_text = Column(Text, nullable=False)
    risk_level = Column(Enum(RiskLevel), nullable=False)
    explanation = Column(Text, nullable=False)
    category = Column(String, nullable=True)  # e.g. "termination", "liability", "payment"
    created_at = Column(DateTime, default=datetime.utcnow)

    document = relationship("Document", back_populates="risk_flags")
