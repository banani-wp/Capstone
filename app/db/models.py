"""SQLAlchemy ORM models for database tables"""

from sqlalchemy import (
    Column, String, Float, Integer, DateTime, Boolean, Text,
    JSON, Enum, Index
)
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
from app.core.models import DecisionType, ApplicationStatus
import uuid

Base = declarative_base()


class LoanApplicationORM(Base):
    """Loan application record"""
    __tablename__ = "loan_applications"

    # Primary key
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    application_id = Column(String, unique=True, nullable=False, index=True)

    # Application data (stored as JSON for flexibility)
    applicant_id = Column(String, nullable=False, index=True)
    profile_data = Column(JSON, nullable=False)
    loan_details = Column(JSON, nullable=False)
    financial_metrics = Column(JSON, nullable=False)
    location = Column(String, nullable=False)

    # Status tracking
    status = Column(String, default=ApplicationStatus.SUBMITTED.value, nullable=False)

    # Results storage
    applicant_profile_result = Column(JSON, nullable=True)
    risk_assessment_result = Column(JSON, nullable=True)
    compliance_check_result = Column(JSON, nullable=True)
    loan_decision_result = Column(JSON, nullable=True)

    # Decision outcomes
    final_decision = Column(String, nullable=True, index=True)
    confidence_score = Column(Float, nullable=True)
    risk_score = Column(Float, nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

    # Audit trail
    workflow_log = Column(JSON, default=list)
    error_message = Column(Text, nullable=True)

    # Indexes for common queries
    __table_args__ = (
        Index('idx_applicant_created', 'applicant_id', 'created_at'),
        Index('idx_status_created', 'status', 'created_at'),
        Index('idx_decision_created', 'final_decision', 'created_at'),
    )


class AuditLog(Base):
    """Audit trail for all decisions"""
    __tablename__ = "audit_logs"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    application_id = Column(String, nullable=False, index=True)
    agent_name = Column(String, nullable=False)
    stage = Column(String, nullable=False)
    action = Column(String, nullable=False)
    details = Column(JSON, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    __table_args__ = (
        Index('idx_app_timestamp', 'application_id', 'timestamp'),
    )


class MCPServerStatus(Base):
    """Track MCP server availability and health"""
    __tablename__ = "mcp_server_status"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    server_name = Column(String, unique=True, nullable=False, index=True)
    is_healthy = Column(Boolean, default=True, nullable=False)
    last_check = Column(DateTime, default=datetime.utcnow, nullable=False)
    error_message = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
