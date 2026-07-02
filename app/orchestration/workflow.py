"""LangGraph-based orchestration engine for multi-agent loan evaluation"""

from langgraph.graph import StateGraph, END
from typing import Dict, Any, TypedDict, Annotated
import logging
from app.core.models import (
    WorkflowState, LoanApplication, DecisionType
)
from app.agents.applicant_profile_agent import ApplicantProfileAgent
from app.agents.financial_risk_agent import FinancialRiskAgent
from app.agents.compliance_agent import ComplianceAgent
from app.agents.loan_decision_agent import LoanDecisionAgent
from datetime import datetime

logger = logging.getLogger(__name__)


class LoanEvaluationState(TypedDict):
    """State for loan evaluation workflow"""
    application_id: str
    application: LoanApplication
    applicant_profile_result: Dict[str, Any]
    risk_assessment_result: Dict[str, Any]
    compliance_check_result: Dict[str, Any]
    loan_decision_result: Dict[str, Any]
    workflow_started_at: datetime
    workflow_completed_at: datetime
    error_message: str


class LoanEvaluationOrchestrator:
    """Orchestrates the multi-agent loan evaluation workflow"""

    def __init__(self):
        self.applicant_profile_agent = ApplicantProfileAgent()
        self.financial_risk_agent = FinancialRiskAgent()
        self.compliance_agent = ComplianceAgent()
        self.loan_decision_agent = LoanDecisionAgent()
        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow graph"""
        workflow = StateGraph(LoanEvaluationState)

        # Add nodes
        workflow.add_node("applicant_profile", self._node_applicant_profile)
        workflow.add_node("financial_risk", self._node_financial_risk)
        workflow.add_node("compliance_check", self._node_compliance_check)
        workflow.add_node("loan_decision", self._node_loan_decision)
        workflow.add_node("end", self._node_end)

        # Add edges
        workflow.add_edge("applicant_profile", "financial_risk")
        workflow.add_edge("financial_risk", "compliance_check")
        workflow.add_edge("compliance_check", "loan_decision")
        workflow.add_edge("loan_decision", "end")

        # Set entry point
        workflow.set_entry_point("applicant_profile")

        return workflow.compile()

    async def _node_applicant_profile(self, state: LoanEvaluationState) -> LoanEvaluationState:
        """Execute applicant profile analysis node"""
        logger.info(f"Processing applicant profile for {state['application_id']}")

        try:
            result = await self.applicant_profile_agent.analyze(
                state["application"].profile.dict()
            )
            state["applicant_profile_result"] = result.dict()
            logger.debug(f"Applicant profile analysis completed: {result.employment_risk} risk")
        except Exception as e:
            logger.error(f"Error in applicant profile analysis: {e}")
            state["error_message"] = f"Applicant profile analysis failed: {str(e)}"
            raise

        return state

    async def _node_financial_risk(self, state: LoanEvaluationState) -> LoanEvaluationState:
        """Execute financial risk analysis node"""
        logger.info(f"Processing financial risk for {state['application_id']}")

        try:
            result = await self.financial_risk_agent.analyze(
                state["application"].profile.dict(),
                state["application"].financial_metrics.dict(),
                state["application"].loan_details.dict()
            )
            state["risk_assessment_result"] = result.dict()
            logger.debug(f"Financial risk analysis completed: {result.financial_risk_score:.0f}/100")
        except Exception as e:
            logger.error(f"Error in financial risk analysis: {e}")
            state["error_message"] = f"Financial risk analysis failed: {str(e)}"
            raise

        return state

    async def _node_compliance_check(self, state: LoanEvaluationState) -> LoanEvaluationState:
        """Execute compliance check node"""
        logger.info(f"Processing compliance check for {state['application_id']}")

        try:
            result = await self.compliance_agent.analyze(
                state["application"].profile.dict(),
                state["application"].loan_details.dict(),
                state["application"].location
            )
            state["compliance_check_result"] = result.dict()
            logger.debug(f"Compliance check completed: {'Compliant' if result.is_compliant else 'Non-compliant'}")
        except Exception as e:
            logger.error(f"Error in compliance check: {e}")
            state["error_message"] = f"Compliance check failed: {str(e)}"
            raise

        return state

    async def _node_loan_decision(self, state: LoanEvaluationState) -> LoanEvaluationState:
        """Execute loan decision synthesis node"""
        logger.info(f"Processing loan decision for {state['application_id']}")

        try:
            result = await self.loan_decision_agent.analyze(
                state["applicant_profile_result"],
                state["risk_assessment_result"],
                state["compliance_check_result"]
            )
            state["loan_decision_result"] = result.dict()
            logger.info(f"Loan decision completed: {result.decision.value} (Confidence: {result.confidence_score:.2%})")
        except Exception as e:
            logger.error(f"Error in loan decision: {e}")
            state["error_message"] = f"Loan decision failed: {str(e)}"
            raise

        return state

    async def _node_end(self, state: LoanEvaluationState) -> LoanEvaluationState:
        """End node to finalize workflow"""
        state["workflow_completed_at"] = datetime.utcnow()
        logger.info(f"Workflow completed for {state['application_id']}")
        return state

    async def execute(self, application_id: str, application: LoanApplication) -> Dict[str, Any]:
        """Execute the complete evaluation workflow"""
        logger.info(f"Starting loan evaluation workflow for {application_id}")

        initial_state: LoanEvaluationState = {
            "application_id": application_id,
            "application": application,
            "applicant_profile_result": {},
            "risk_assessment_result": {},
            "compliance_check_result": {},
            "loan_decision_result": {},
            "workflow_started_at": datetime.utcnow(),
            "workflow_completed_at": None,
            "error_message": ""
        }

        try:
            # Execute the graph
            final_state = await self._run_graph(initial_state)

            return {
                "success": True,
                "application_id": application_id,
                "state": final_state
            }
        except Exception as e:
            logger.error(f"Workflow execution failed: {e}")
            return {
                "success": False,
                "application_id": application_id,
                "error": str(e)
            }

    async def _run_graph(self, initial_state: LoanEvaluationState) -> LoanEvaluationState:
        """Run the compiled graph with the given state"""
        state = initial_state

        # Execute nodes sequentially
        state = await self._node_applicant_profile(state)
        state = await self._node_financial_risk(state)
        state = await self._node_compliance_check(state)
        state = await self._node_loan_decision(state)
        state = await self._node_end(state)

        return state
