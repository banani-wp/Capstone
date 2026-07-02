"""Pydantic models for loan application domain"""

from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional, List
from enum import Enum


class EmploymentType(str, Enum):
    """Employment status types"""
    FULL_TIME = "full_time"
    PART_TIME = "part_time"
    SELF_EMPLOYED = "self_employed"
    RETIRED = "retired"
    STUDENT = "student"
    UNEMPLOYED = "unemployed"


class DecisionType(str, Enum):
    """Loan approval decision types"""
    APPROVED = "Approved"
    REJECTED = "Rejected"
    MANUAL_REVIEW = "Requires Manual Review"


class ApplicationStatus(str, Enum):
    """Application processing status"""
    SUBMITTED = "submitted"
    EVALUATING = "evaluating"
    COMPLETED = "completed"
    MANUAL_REVIEW = "manual_review"


# ============================================================================
# Request/Response Models
# ============================================================================

class ApplicantProfile(BaseModel):
    """Applicant demographic and employment information"""
    age: int = Field(..., ge=18, le=85)
    income: float = Field(..., ge=20000, le=5000000, description="Annual income in USD")
    employment_type: EmploymentType
    employment_years: Optional[int] = Field(default=0, ge=0)

    class Config:
        json_schema_extra = {
            "example": {
                "age": 35,
                "income": 75000.0,
                "employment_type": "full_time",
                "employment_years": 5
            }
        }


class LoanDetails(BaseModel):
    """Loan request details"""
    loan_amount: float = Field(..., ge=5000, le=2000000, description="Requested loan amount in USD")
    tenure_months: int = Field(..., ge=6, le=360, description="Loan tenure in months")

    class Config:
        json_schema_extra = {
            "example": {
                "loan_amount": 200000.0,
                "tenure_months": 60
            }
        }


class FinancialMetrics(BaseModel):
    """Financial indicators"""
    credit_score: int = Field(..., ge=300, le=850, description="Credit score")
    existing_liabilities: float = Field(default=0, ge=0, description="Total existing liabilities in USD")

    class Config:
        json_schema_extra = {
            "example": {
                "credit_score": 720,
                "existing_liabilities": 50000.0
            }
        }


class LoanApplication(BaseModel):
    """Complete loan application data"""
    applicant_id: str = Field(..., min_length=1, description="Unique applicant identifier")
    profile: ApplicantProfile
    loan_details: LoanDetails
    financial_metrics: FinancialMetrics
    location: str = Field(default="US", description="Applicant location")
    application_timestamp: Optional[datetime] = Field(default_factory=datetime.utcnow)

    class Config:
        json_schema_extra = {
            "example": {
                "applicant_id": "APP-001",
                "profile": {
                    "age": 35,
                    "income": 75000.0,
                    "employment_type": "full_time",
                    "employment_years": 5
                },
                "loan_details": {
                    "loan_amount": 200000.0,
                    "tenure_months": 60
                },
                "financial_metrics": {
                    "credit_score": 720,
                    "existing_liabilities": 50000.0
                },
                "location": "US"
            }
        }


# ============================================================================
# Agent Output Models
# ============================================================================

class ApplicantProfileResult(BaseModel):
    """Applicant Profile Agent output"""
    income_stability_score: float = Field(..., ge=0, le=100, description="Income stability (0-100)")
    employment_risk: str = Field(..., description="Risk level: low, medium, high")
    credit_history_summary: str = Field(..., description="Summary of credit profile")
    completeness_flags: List[str] = Field(default_factory=list, description="Data validation flags")
    agent_reasoning: str = Field(..., description="Agent's reasoning process")


class RiskAssessmentResult(BaseModel):
    """Financial Risk Analysis Agent output"""
    debt_to_income_ratio: float = Field(..., ge=0, description="DTI ratio")
    credit_score_risk_level: str = Field(..., description="Risk level based on credit score")
    loan_amount_risk: str = Field(..., description="Risk level based on loan amount")
    anomaly_detected: bool = Field(default=False, description="Whether anomalies detected")
    financial_risk_score: float = Field(..., ge=0, le=100, description="Overall financial risk (0-100)")
    agent_reasoning: str = Field(..., description="Agent's reasoning process")


class ComplianceCheckResult(BaseModel):
    """Compliance & Regulatory Check output"""
    is_compliant: bool = Field(..., description="Whether application meets compliance requirements")
    violations: List[str] = Field(default_factory=list, description="List of any violations found")
    regulatory_flags: List[str] = Field(default_factory=list, description="Regulatory concerns")
    agent_reasoning: str = Field(..., description="Agent's reasoning process")


class LoanDecisionResult(BaseModel):
    """Loan Decision Agent final output"""
    decision: DecisionType = Field(..., description="Final decision: Approved, Rejected, or Manual Review")
    confidence_score: float = Field(..., ge=0, le=1, description="Confidence in decision (0-1)")
    risk_score: float = Field(..., ge=0, le=100, description="Overall risk score (0-100)")
    key_decision_factors: List[str] = Field(..., description="Main factors influencing decision")
    explanation: str = Field(..., description="Detailed explanation of decision")
    agent_reasoning: str = Field(..., description="Agent's reasoning process")


# ============================================================================
# Workflow State Models
# ============================================================================

class WorkflowState(BaseModel):
    """State maintained throughout the evaluation workflow"""
    application_id: str
    application: LoanApplication
    applicant_profile_result: Optional[ApplicantProfileResult] = None
    risk_assessment_result: Optional[RiskAssessmentResult] = None
    compliance_check_result: Optional[ComplianceCheckResult] = None
    loan_decision_result: Optional[LoanDecisionResult] = None
    workflow_started_at: datetime = Field(default_factory=datetime.utcnow)
    workflow_completed_at: Optional[datetime] = None
    error_message: Optional[str] = None


# ============================================================================
# API Response Models
# ============================================================================

class ApplicationSubmissionResponse(BaseModel):
    """Response to application submission"""
    application_id: str
    status: ApplicationStatus
    message: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_schema_extra = {
            "example": {
                "application_id": "APP-001",
                "status": "submitted",
                "message": "Application submitted successfully",
                "timestamp": "2024-01-15T10:30:00"
            }
        }


class LoanDecisionResponse(BaseModel):
    """Response containing loan decision"""
    application_id: str
    decision: DecisionType
    confidence_score: float
    risk_score: float
    explanation: str
    key_factors: List[str]
    processed_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_schema_extra = {
            "example": {
                "application_id": "APP-001",
                "decision": "Approved",
                "confidence_score": 0.85,
                "risk_score": 25,
                "explanation": "Applicant has strong credit profile with stable income",
                "key_factors": ["High credit score", "Low DTI ratio", "Stable employment"],
                "processed_at": "2024-01-15T10:35:00"
            }
        }


class AuditTrailEntry(BaseModel):
    """Entry in the decision audit trail"""
    agent_name: str
    stage: str
    output: dict
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ApplicationDetailResponse(BaseModel):
    """Detailed application information including all agent outputs"""
    application_id: str
    application: LoanApplication
    decision: Optional[LoanDecisionResult] = None
    applicant_profile: Optional[ApplicantProfileResult] = None
    risk_assessment: Optional[RiskAssessmentResult] = None
    compliance_check: Optional[ComplianceCheckResult] = None
    audit_trail: List[AuditTrailEntry] = Field(default_factory=list)
    status: ApplicationStatus
    created_at: datetime
    completed_at: Optional[datetime] = None


class ApplicationListResponse(BaseModel):
    """List of applications with summary info"""
    total_count: int
    applications: List[dict]
    filters_applied: Optional[dict] = None


class SystemHealthResponse(BaseModel):
    """System health check response"""
    status: str = Field(description="overall | healthy, degraded, unhealthy")
    mcp_servers: dict = Field(description="Status of each MCP server")
    database: str = Field(description="Database connection status")
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ErrorResponse(BaseModel):
    """Standard error response"""
    error: str
    detail: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    request_id: Optional[str] = None
