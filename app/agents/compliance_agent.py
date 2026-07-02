"""Compliance & Regulatory Checks Agent"""

from app.agents.base_agent import BaseAgent
from app.core.models import ComplianceCheckResult, ApplicantProfile, LoanDetails
from app.mcp.mcp_manager import get_mcp_manager
from typing import Dict, Any, List
import logging

logger = logging.getLogger(__name__)


class ComplianceAgent(BaseAgent):
    """Ensures regulatory compliance and checks for violations"""

    def __init__(self):
        super().__init__("ComplianceAgent")
        self.mcp_manager = get_mcp_manager()

    async def analyze(
        self,
        profile: Dict[str, Any],
        loan_details: Dict[str, Any],
        location: str
    ) -> ComplianceCheckResult:
        """Check regulatory and compliance requirements with MCP integration"""
        self.clear_history()

        profile_obj = ApplicantProfile(**profile)
        loan_obj = LoanDetails(**loan_details)

        violations = self._check_regulations(profile_obj, loan_obj, location)
        flags = self._check_regulatory_flags(profile_obj, loan_obj)

        # Log compliance action via MCP
        await self.mcp_manager.call_server(
            "NotificationSystem",
            "log_compliance_action",
            application_id="compliance_check",
            action_type="compliance_verification",
            details={
                "violations": violations,
                "flags": flags,
                "location": location
            }
        )

        is_compliant = len(violations) == 0

        system_prompt = """You are a compliance officer specializing in loan regulations.
        Review the applicant and loan details for regulatory compliance.
        Assess:
        1. Age and eligibility requirements
        2. Loan amount compliance
        3. Regulatory flags based on jurisdiction
        4. Documentation completeness
        5. Risk-based compliance requirements

        Provide analysis in JSON format with:
        - compliance_status (compliant/non_compliant/conditional)
        - critical_violations (list of serious violations)
        - recommendations (compliance recommendations)
        - reasoning (explanation)"""

        compliance_data = f"""
        Applicant Age: {profile_obj.age}
        Employment Type: {profile_obj.employment_type.value}
        Loan Amount: ${loan_obj.loan_amount:,.2f}
        Loan Tenure: {loan_obj.tenure_months} months
        Location: {location}
        Identified Violations: {', '.join(violations) if violations else 'None'}
        Regulatory Flags: {', '.join(flags) if flags else 'None'}
        """

        response = self.call_llm(system_prompt, compliance_data)
        result_dict = self.parse_json_response(response)

        reasoning = result_dict.get("reasoning", "")
        if isinstance(reasoning, dict):
            reasoning = str(reasoning)
        if not reasoning:
            reasoning = f"Compliance check: {'Pass' if is_compliant else 'Fail'}"

        result = ComplianceCheckResult(
            is_compliant=is_compliant,
            violations=violations,
            regulatory_flags=flags,
            agent_reasoning=reasoning
        )

        if not is_compliant:
            logger.warning(f"Compliance violations found: {violations}")
        else:
            logger.info("Compliance check passed")

        return result

    def _check_regulations(
        self,
        profile: ApplicantProfile,
        loan_details: LoanDetails,
        location: str
    ) -> List[str]:
        """Check for regulatory violations"""
        violations = []

        # Age-based regulations
        if profile.age < 18:
            violations.append("applicant_underage")
        if profile.age > 85:
            violations.append("applicant_too_old")

        # Loan amount regulations
        if loan_details.loan_amount < 5000:
            violations.append("loan_amount_too_low")
        if loan_details.loan_amount > 2000000:
            violations.append("loan_amount_exceeds_limit")

        # Tenure regulations
        if loan_details.tenure_months < 6:
            violations.append("tenure_too_short")
        if loan_details.tenure_months > 360:
            violations.append("tenure_too_long")

        # Location-specific checks (simplified)
        if location not in ["US", "Canada"]:
            violations.append(f"unsupported_location_{location}")

        return violations

    def _check_regulatory_flags(
        self,
        profile: ApplicantProfile,
        loan_details: LoanDetails
    ) -> List[str]:
        """Check for regulatory flags"""
        flags = []

        # High-risk employment
        if profile.employment_years < 1:
            flags.append("insufficient_employment_history")

        # Large loan amounts
        if loan_details.loan_amount > 1000000:
            flags.append("large_loan_amount_enhanced_diligence")

        # Long tenure
        if loan_details.tenure_months > 300:
            flags.append("extended_tenure_additional_review")

        # Fraud detection patterns
        if profile.age < 25:
            flags.append("young_applicant_verification")

        return flags
