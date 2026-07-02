"""Applicant Profile Analysis Agent"""

from app.agents.base_agent import BaseAgent
from app.core.models import ApplicantProfile, ApplicantProfileResult, EmploymentType
from app.utils.calculations import calculate_income_stability_score
from app.mcp.mcp_manager import get_mcp_manager
from typing import Dict, Any, List
import logging

logger = logging.getLogger(__name__)


class ApplicantProfileAgent(BaseAgent):
    """Analyzes applicant demographics and employment profile"""

    def __init__(self):
        super().__init__("ApplicantProfileAgent")
        self.mcp_manager = get_mcp_manager()

    async def analyze(self, applicant_profile: Dict[str, Any]) -> ApplicantProfileResult:
        """Analyze applicant profile data with MCP integration"""
        self.clear_history()

        profile = ApplicantProfile(**applicant_profile)

        # Use MCP ApplicantDB server for validation
        completeness_result = await self.mcp_manager.call_server(
            "ApplicantDB",
            "validate_completeness",
            profile=applicant_profile
        )

        # Calculate metrics using established functions
        income_stability = calculate_income_stability_score(
            employment_years=profile.employment_years,
            income_trend="stable"
        )

        employment_risk = self._assess_employment_risk(profile)

        system_prompt = """You are an expert loan analyst specializing in evaluating applicant profiles.
        Analyze the provided applicant information and assess:
        1. Income stability based on employment type and years
        2. Employment-related risks
        3. Credit history implications from employment profile
        4. Any data completeness issues

        Provide your analysis in JSON format with these fields:
        - income_stability_score (0-100)
        - employment_risk (low/medium/high)
        - credit_history_summary (brief description)
        - completeness_flags (list of any missing or concerning data)
        - reasoning (explanation of your assessment)"""

        applicant_data = f"""
        Age: {profile.age}
        Employment Type: {profile.employment_type.value}
        Employment Years: {profile.employment_years}
        Annual Income: ${profile.income:,.2f}
        """

        response = self.call_llm(system_prompt, applicant_data)
        result_dict = self.parse_json_response(response)

        completeness_flags = result_dict.get("completeness_flags", [])
        if not completeness_result.get("is_complete", True):
            completeness_flags.extend(completeness_result.get("missing_fields", []))

        reasoning = result_dict.get("reasoning", "")
        if isinstance(reasoning, dict):
            reasoning = str(reasoning)
        if not reasoning:
            reasoning = "Analyzed applicant profile"

        result = ApplicantProfileResult(
            income_stability_score=result_dict.get("income_stability_score", income_stability),
            employment_risk=result_dict.get("employment_risk", employment_risk),
            credit_history_summary=result_dict.get("credit_history_summary",
                                                    f"{profile.employment_type.value} employment for {profile.employment_years} years"),
            completeness_flags=completeness_flags,
            agent_reasoning=reasoning
        )

        logger.info(f"Applicant profile analysis completed: {result.employment_risk} risk")
        return result

    def _assess_employment_risk(self, profile: ApplicantProfile) -> str:
        """Assess employment-based risk level"""
        risk_factors = {
            EmploymentType.FULL_TIME: 0,
            EmploymentType.PART_TIME: 2,
            EmploymentType.SELF_EMPLOYED: 3,
            EmploymentType.RETIRED: 2,
            EmploymentType.STUDENT: 5,
            EmploymentType.UNEMPLOYED: 5,
        }

        employment_score = risk_factors.get(profile.employment_type, 3)
        tenure_adjustment = -1 if profile.employment_years >= 2 else 0

        total_score = employment_score + tenure_adjustment

        if total_score <= 1:
            return "low"
        elif total_score <= 3:
            return "medium"
        else:
            return "high"

    def _check_completeness(self, profile: ApplicantProfile) -> List[str]:
        """Check for missing or incomplete data"""
        flags = []

        if profile.age < 25:
            flags.append("young_applicant")
        if profile.age > 75:
            flags.append("senior_applicant")
        if profile.employment_years == 0:
            flags.append("no_employment_history")
        if profile.employment_type in [EmploymentType.SELF_EMPLOYED, EmploymentType.UNEMPLOYED]:
            flags.append("non_traditional_employment")

        return flags
