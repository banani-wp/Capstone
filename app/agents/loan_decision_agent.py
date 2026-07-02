"""Loan Decision Synthesis Agent"""

from app.agents.base_agent import BaseAgent
from app.core.models import (
    LoanDecisionResult, DecisionType, ApplicantProfileResult,
    RiskAssessmentResult, ComplianceCheckResult
)
from app.core.config import settings
from app.mcp.mcp_manager import get_mcp_manager
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)


class LoanDecisionAgent(BaseAgent):
    """Synthesizes all agent outputs into final loan decision"""

    def __init__(self):
        super().__init__("LoanDecisionAgent")
        self.mcp_manager = get_mcp_manager()

    async def analyze(
        self,
        applicant_profile_result: Dict[str, Any],
        risk_assessment_result: Dict[str, Any],
        compliance_check_result: Dict[str, Any]
    ) -> LoanDecisionResult:
        """Synthesize all agent outputs into final decision with MCP integration"""
        self.clear_history()

        profile = ApplicantProfileResult(**applicant_profile_result)
        risk = RiskAssessmentResult(**risk_assessment_result)
        compliance = ComplianceCheckResult(**compliance_check_result)

        # Use MCP DecisionSynthesis server to synthesize
        synthesis_result = await self.mcp_manager.call_server(
            "DecisionSynthesis",
            "synthesize_decision",
            applicant_profile=applicant_profile_result,
            risk_assessment=risk_assessment_result,
            compliance_check=compliance_check_result
        )

        # Extract key factors via MCP
        factors_result = await self.mcp_manager.call_server(
            "DecisionSynthesis",
            "get_key_factors",
            applicant_profile=applicant_profile_result,
            risk_assessment=risk_assessment_result,
            compliance_check=compliance_check_result
        )

        # Check for immediate rejection criteria
        if not compliance.is_compliant:
            return self._create_rejection(
                "Regulatory compliance violations detected",
                compliance.violations,
                0.95
            )

        if risk.financial_risk_score > 85:
            return self._create_rejection(
                "Extremely high financial risk",
                ["Financial risk score exceeds maximum threshold"],
                0.85
            )

        system_prompt = """You are a senior loan decision maker. You have access to:
        1. Applicant profile analysis
        2. Financial risk assessment
        3. Compliance check results

        Make a final decision to APPROVE, REJECT, or RECOMMEND FOR MANUAL REVIEW.
        Consider all factors holistically. The applicant should generally be approved if:
        - Compliance violations: None
        - Financial risk score: < 70
        - Income stability: Strong (score > 60)
        - Employment risk: Low or medium
        - DTI ratio: < 0.50

        Provide decision in JSON with:
        - decision (Approved/Rejected/Requires Manual Review)
        - confidence (0-1)
        - key_factors (list of 3-5 main factors)
        - explanation (1-2 sentences)
        - reasoning (detailed reasoning)"""

        decision_data = f"""
        APPLICANT PROFILE:
        - Income Stability: {profile.income_stability_score:.0f}/100
        - Employment Risk: {profile.employment_risk}
        - Completeness Flags: {', '.join(profile.completeness_flags) if profile.completeness_flags else 'None'}

        FINANCIAL RISK:
        - Risk Score: {risk.financial_risk_score:.0f}/100
        - DTI Ratio: {risk.debt_to_income_ratio:.2%}
        - Credit Risk Level: {risk.credit_score_risk_level}
        - Loan Amount Risk: {risk.loan_amount_risk}
        - Anomalies Detected: {'Yes' if risk.anomaly_detected else 'No'}

        COMPLIANCE:
        - Compliant: {'Yes' if compliance.is_compliant else 'No'}
        - Violations: {', '.join(compliance.violations) if compliance.violations else 'None'}
        - Regulatory Flags: {', '.join(compliance.regulatory_flags) if compliance.regulatory_flags else 'None'}
        """

        response = self.call_llm(system_prompt, decision_data)
        result_dict = self.parse_json_response(response)

        decision = self._parse_decision(result_dict.get("decision", "Requires Manual Review"))
        confidence = synthesis_result.get("confidence_score", result_dict.get("confidence", 0.6))

        # Calculate final risk score
        final_risk_score = self._calculate_final_risk_score(profile, risk, compliance)

        # Determine if manual review is needed
        if confidence < settings.manual_review_threshold and decision != DecisionType.REJECTED:
            decision = DecisionType.MANUAL_REVIEW

        key_factors = factors_result.get("key_factors", result_dict.get("key_factors", self._extract_key_factors(profile, risk, compliance)))

        reasoning = result_dict.get("reasoning", "")
        if isinstance(reasoning, dict):
            reasoning = str(reasoning)
        if not reasoning:
            reasoning = "Loan decision synthesized from all agents"

        result = LoanDecisionResult(
            decision=decision,
            confidence_score=min(1.0, max(0.0, confidence)),
            risk_score=final_risk_score,
            key_decision_factors=key_factors,
            explanation=result_dict.get("explanation", f"Decision: {decision.value}"),
            agent_reasoning=reasoning
        )

        logger.info(f"Loan decision: {decision.value} (Confidence: {confidence:.2%}, Risk: {final_risk_score:.0f})")
        return result

    def _create_rejection(
        self,
        explanation: str,
        factors: list[str],
        confidence: float
    ) -> LoanDecisionResult:
        """Create a rejection decision"""
        return LoanDecisionResult(
            decision=DecisionType.REJECTED,
            confidence_score=confidence,
            risk_score=90,
            key_decision_factors=factors,
            explanation=explanation,
            agent_reasoning=f"Automatic rejection: {explanation}"
        )

    def _parse_decision(self, decision_text: str) -> DecisionType:
        """Parse decision from LLM response"""
        decision_lower = decision_text.lower()

        if "approved" in decision_lower or "approve" in decision_lower:
            return DecisionType.APPROVED
        elif "rejected" in decision_lower or "reject" in decision_lower:
            return DecisionType.REJECTED
        elif "manual" in decision_lower or "review" in decision_lower:
            return DecisionType.MANUAL_REVIEW
        else:
            return DecisionType.MANUAL_REVIEW

    def _calculate_final_risk_score(
        self,
        profile: ApplicantProfileResult,
        risk: RiskAssessmentResult,
        compliance: ComplianceCheckResult
    ) -> float:
        """Calculate final risk score combining all factors"""
        weights = {
            'financial_risk': 0.50,
            'employment_risk': 0.25,
            'compliance': 0.25
        }

        employment_risk_score = {
            'low': 10,
            'medium': 40,
            'high': 75
        }

        compliance_risk_score = 0 if compliance.is_compliant else 90

        final_score = (
            weights['financial_risk'] * risk.financial_risk_score +
            weights['employment_risk'] * employment_risk_score.get(profile.employment_risk, 50) +
            weights['compliance'] * compliance_risk_score
        )

        return min(100, max(0, final_score))

    def _extract_key_factors(
        self,
        profile: ApplicantProfileResult,
        risk: RiskAssessmentResult,
        compliance: ComplianceCheckResult
    ) -> list[str]:
        """Extract key decision factors"""
        factors = []

        # Profile factors
        if profile.income_stability_score > 70:
            factors.append("Strong income stability")
        elif profile.income_stability_score < 30:
            factors.append("Weak income stability")

        if profile.employment_risk == "low":
            factors.append("Low employment risk")
        elif profile.employment_risk == "high":
            factors.append("High employment risk")

        # Risk factors
        if risk.credit_score_risk_level == "excellent":
            factors.append("Excellent credit profile")
        elif risk.credit_score_risk_level == "poor":
            factors.append("Poor credit history")

        if risk.debt_to_income_ratio < 0.35:
            factors.append("Healthy debt-to-income ratio")
        elif risk.debt_to_income_ratio > 0.60:
            factors.append("High debt-to-income ratio")

        # Compliance factors
        if not compliance.is_compliant:
            factors.append(f"Compliance concerns: {', '.join(compliance.violations)}")

        return factors[:5]  # Return top 5 factors
