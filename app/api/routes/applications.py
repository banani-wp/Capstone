"""Application evaluation endpoints"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional
from datetime import datetime
import uuid
import logging

from app.core.models import (
    LoanApplication, ApplicationSubmissionResponse, LoanDecisionResponse,
    ApplicationDetailResponse, ApplicationListResponse, ApplicationStatus,
    AuditTrailEntry
)
from app.db.database import get_db
from app.db.models import LoanApplicationORM, AuditLog
from app.orchestration.workflow import LoanEvaluationOrchestrator
from app.api.exceptions import ApplicationNotFound

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/applications", tags=["applications"])

orchestrator = LoanEvaluationOrchestrator()


@router.post("/submit", response_model=ApplicationSubmissionResponse)
async def submit_application(
    application: LoanApplication,
    db: AsyncSession = Depends(get_db)
) -> ApplicationSubmissionResponse:
    """Submit a new loan application"""
    application_id = f"APP-{uuid.uuid4().hex[:12].upper()}"

    try:
        # Create database record
        db_app = LoanApplicationORM(
            id=str(uuid.uuid4()),
            application_id=application_id,
            applicant_id=application.applicant_id,
            profile_data=application.profile.dict(),
            loan_details=application.loan_details.dict(),
            financial_metrics=application.financial_metrics.dict(),
            location=application.location,
            status=ApplicationStatus.SUBMITTED.value,
            workflow_log=[]
        )

        db.add(db_app)
        await db.commit()
        await db.refresh(db_app)

        logger.info(f"Application submitted: {application_id}")

        return ApplicationSubmissionResponse(
            application_id=application_id,
            status=ApplicationStatus.SUBMITTED,
            message="Application submitted successfully"
        )

    except Exception as e:
        await db.rollback()
        logger.error(f"Error submitting application: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to submit application: {str(e)}"
        )


@router.post("/{application_id}/evaluate", response_model=LoanDecisionResponse)
async def evaluate_application(
    application_id: str,
    db: AsyncSession = Depends(get_db)
) -> LoanDecisionResponse:
    """Evaluate a loan application"""
    try:
        # Retrieve application from database
        result = await db.execute(
            select(LoanApplicationORM).where(
                LoanApplicationORM.application_id == application_id
            )
        )
        db_app = result.scalars().first()

        if not db_app:
            raise ApplicationNotFound(application_id)

        # Update status
        db_app.status = ApplicationStatus.EVALUATING.value
        await db.commit()

        # Reconstruct LoanApplication object
        loan_app = LoanApplication(
            applicant_id=db_app.applicant_id,
            profile=db_app.profile_data,
            loan_details=db_app.loan_details,
            financial_metrics=db_app.financial_metrics,
            location=db_app.location
        )

        # Execute workflow
        workflow_result = await orchestrator.execute(application_id, loan_app)

        if not workflow_result["success"]:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=workflow_result.get("error", "Evaluation failed")
            )

        # Extract results
        state = workflow_result["state"]
        loan_decision = state["loan_decision_result"]

        # Update database with results
        db_app.applicant_profile_result = state.get("applicant_profile_result")
        db_app.risk_assessment_result = state.get("risk_assessment_result")
        db_app.compliance_check_result = state.get("compliance_check_result")
        db_app.loan_decision_result = loan_decision

        db_app.final_decision = loan_decision.get("decision")
        db_app.confidence_score = loan_decision.get("confidence_score")
        db_app.risk_score = loan_decision.get("risk_score")
        db_app.status = ApplicationStatus.COMPLETED.value
        db_app.completed_at = datetime.utcnow()

        await db.commit()
        await db.refresh(db_app)

        logger.info(f"Application evaluated: {application_id} - {loan_decision['decision']}")

        return LoanDecisionResponse(
            application_id=application_id,
            decision=loan_decision["decision"],
            confidence_score=loan_decision["confidence_score"],
            risk_score=loan_decision["risk_score"],
            explanation=loan_decision["explanation"],
            key_factors=loan_decision["key_decision_factors"]
        )

    except ApplicationNotFound:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Error evaluating application: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Evaluation failed: {str(e)}"
        )


@router.get("/{application_id}", response_model=ApplicationDetailResponse)
async def get_application(
    application_id: str,
    db: AsyncSession = Depends(get_db)
) -> ApplicationDetailResponse:
    """Retrieve application details"""
    try:
        result = await db.execute(
            select(LoanApplicationORM).where(
                LoanApplicationORM.application_id == application_id
            )
        )
        db_app = result.scalars().first()

        if not db_app:
            raise ApplicationNotFound(application_id)

        # Reconstruct application
        application = LoanApplication(
            applicant_id=db_app.applicant_id,
            profile=db_app.profile_data,
            loan_details=db_app.loan_details,
            financial_metrics=db_app.financial_metrics,
            location=db_app.location,
            application_timestamp=db_app.created_at
        )

        return ApplicationDetailResponse(
            application_id=application_id,
            application=application,
            decision=db_app.loan_decision_result,
            applicant_profile=db_app.applicant_profile_result,
            risk_assessment=db_app.risk_assessment_result,
            compliance_check=db_app.compliance_check_result,
            status=db_app.status,
            created_at=db_app.created_at,
            completed_at=db_app.completed_at
        )

    except ApplicationNotFound:
        raise
    except Exception as e:
        logger.error(f"Error retrieving application: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve application: {str(e)}"
        )


@router.get("/{application_id}/audit-trail")
async def get_audit_trail(
    application_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Get audit trail for application"""
    try:
        # Verify application exists
        result = await db.execute(
            select(LoanApplicationORM).where(
                LoanApplicationORM.application_id == application_id
            )
        )
        db_app = result.scalars().first()

        if not db_app:
            raise ApplicationNotFound(application_id)

        # Get audit logs
        audit_result = await db.execute(
            select(AuditLog).where(
                AuditLog.application_id == application_id
            ).order_by(AuditLog.timestamp)
        )
        audit_logs = audit_result.scalars().all()

        return {
            "application_id": application_id,
            "audit_trail": [
                {
                    "agent_name": log.agent_name,
                    "stage": log.stage,
                    "action": log.action,
                    "details": log.details,
                    "timestamp": log.timestamp
                }
                for log in audit_logs
            ]
        }

    except ApplicationNotFound:
        raise
    except Exception as e:
        logger.error(f"Error retrieving audit trail: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve audit trail: {str(e)}"
        )


@router.get("", response_model=ApplicationListResponse)
async def list_applications(
    status_filter: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
    db: AsyncSession = Depends(get_db)
) -> ApplicationListResponse:
    """List applications with filters"""
    try:
        query = select(LoanApplicationORM)

        if status_filter:
            query = query.where(LoanApplicationORM.status == status_filter)

        query = query.order_by(LoanApplicationORM.created_at.desc()).offset(skip).limit(limit)

        result = await db.execute(query)
        applications = result.scalars().all()

        # Count total
        count_result = await db.execute(select(LoanApplicationORM))
        total_count = len(count_result.scalars().all())

        return ApplicationListResponse(
            total_count=total_count,
            applications=[
                {
                    "application_id": app.application_id,
                    "applicant_id": app.applicant_id,
                    "status": app.status,
                    "final_decision": app.final_decision,
                    "risk_score": app.risk_score,
                    "created_at": app.created_at,
                    "completed_at": app.completed_at
                }
                for app in applications
            ],
            filters_applied={"status": status_filter} if status_filter else None
        )

    except Exception as e:
        logger.error(f"Error listing applications: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list applications: {str(e)}"
        )
