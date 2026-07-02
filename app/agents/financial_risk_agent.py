"""Financial Risk Analysis Agent"""

from app.agents.base_agent import BaseAgent
from app.core.models import RiskAssessmentResult, FinancialMetrics, LoanDetails, ApplicantProfile
from app.utils.calculations import (
    calculate_debt_to_income_ratio,
    calculate_monthly_loan_payment,
    categorize_credit_risk,
    calculate_risk_score
)
from app.mcp.mcp_manager import get_mcp_manager
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)


class FinancialRiskAgent(BaseAgent):
    """Analyzes financial metrics and risk indicators"""

    def __init__(self):
        super().__init__("FinancialRiskAgent")
        self.mcp_manager = get_mcp_manager()

    async def analyze(
        self,
        profile: Dict[str, Any],
        financial_metrics: Dict[str, Any],
        loan_details: Dict[str, Any]
    ) -> RiskAssessmentResult:
        """Analyze financial risk based on metrics and loan details with MCP integration"""
        self.clear_history()

        profile_obj = ApplicantProfile(**profile)
        financial_obj = FinancialMetrics(**financial_metrics)
        loan_obj = LoanDetails(**loan_details)

        # Calculate key metrics
        monthly_income = profile_obj.income / 12
        monthly_liabilities = financial_obj.existing_liabilities / 12
        monthly_loan_payment = calculate_monthly_loan_payment(
            loan_obj.loan_amount,
            tenure_months=loan_obj.tenure_months
        )

        total_monthly_obligations = monthly_liabilities + monthly_loan_payment
        dti_ratio = calculate_debt_to_income_ratio(monthly_income, total_monthly_obligations)

        credit_risk_category, credit_risk_score = categorize_credit_risk(financial_obj.credit_score)

        loan_to_income = loan_obj.loan_amount / profile_obj.income

        # Use MCP RiskRulesDB for advanced risk calculations
        dti_result = await self.mcp_manager.call_server(
            "RiskRulesDB",
            "calculate_dti_ratio",
            monthly_income=monthly_income,
            monthly_obligations=total_monthly_obligations
        )

        credit_risk_result = await self.mcp_manager.call_server(
            "RiskRulesDB",
            "assess_credit_risk",
            credit_score=financial_obj.credit_score
        )

        loan_risk_result = await self.mcp_manager.call_server(
            "RiskRulesDB",
            "evaluate_loan_risk",
            loan_amount=loan_obj.loan_amount,
            annual_income=profile_obj.income,
            existing_liabilities=financial_obj.existing_liabilities
        )

        loan_risk = loan_risk_result.get("risk_level", "medium")

        # Assess loan amount risk scoring
        if loan_to_income < 2:
            loan_risk_score = 15
        elif loan_to_income < 4:
            loan_risk_score = 40
        else:
            loan_risk_score = 75

        # Detect anomalies via MCP
        anomaly_result = await self.mcp_manager.call_server(
            "RiskRulesDB",
            "detect_anomalies",
            financial_data=financial_metrics,
            loan_details=loan_details
        )
        anomalies_detected = anomaly_result.get("anomaly_detected", False)

        # Calculate overall risk via MCP
        risk_score_result = await self.mcp_manager.call_server(
            "RiskRulesDB",
            "calculate_risk_score",
            dti_ratio=dti_ratio,
            credit_score=financial_obj.credit_score,
            loan_to_income=loan_to_income,
            anomaly_detected=anomalies_detected
        )
        overall_risk_score = risk_score_result.get("financial_risk_score", 50)

        system_prompt = """You are a financial risk analyst specializing in loan evaluation.
        Analyze the financial metrics provided and assess:
        1. Debt-to-income ratio implications
        2. Credit score risk level
        3. Loan amount feasibility
        4. Any anomalies or red flags
        5. Overall financial health

        Provide your analysis in JSON format with these fields:
        - assessment (brief risk assessment)
        - key_concerns (list of concerns, if any)
        - reasoning (detailed explanation)"""

        financial_data = f"""
        Credit Score: {financial_obj.credit_score} (Category: {credit_risk_result.get('risk_level', credit_risk_category)})
        Monthly Income: ${monthly_income:,.2f}
        Existing Monthly Liabilities: ${monthly_liabilities:,.2f}
        Requested Loan Amount: ${loan_obj.loan_amount:,.2f}
        Loan Tenure: {loan_obj.tenure_months} months
        Estimated Monthly Payment: ${monthly_loan_payment:,.2f}
        Debt-to-Income Ratio: {dti_ratio:.2%}
        Loan-to-Income Ratio: {loan_to_income:.2f}x
        Detected Anomalies: {anomaly_result.get('anomalies', [])}
        """

        response = self.call_llm(system_prompt, financial_data)
        result_dict = self.parse_json_response(response)

        reasoning = result_dict.get("reasoning", "")
        if isinstance(reasoning, dict):
            reasoning = str(reasoning)
        if not reasoning:
            reasoning = f"DTI: {dti_ratio:.2%}, Credit: {credit_risk_category}, Risk Score: {overall_risk_score:.0f}/100"

        result = RiskAssessmentResult(
            debt_to_income_ratio=dti_ratio,
            credit_score_risk_level=credit_risk_result.get("risk_level", credit_risk_category),
            loan_amount_risk=loan_risk,
            anomaly_detected=anomalies_detected,
            financial_risk_score=overall_risk_score,
            agent_reasoning=reasoning
        )

        logger.info(f"Financial risk analysis completed: Risk Score {overall_risk_score:.0f}/100")
        return result

    def _detect_anomalies(
        self,
        dti_ratio: float,
        credit_category: str,
        loan_to_income: float,
        credit_score: int
    ) -> list[str]:
        """Detect financial anomalies"""
        anomalies = []

        # DTI anomalies
        if dti_ratio > 1.0:
            anomalies.append("extremely_high_dti")
        elif dti_ratio > 0.60:
            anomalies.append("high_dti")

        # Credit anomalies
        if credit_category == "poor":
            anomalies.append("poor_credit")
        elif credit_score < 580 and credit_score > 300:
            anomalies.append("very_low_credit")

        # Loan amount anomalies
        if loan_to_income > 5:
            anomalies.append("extremely_high_loan_to_income")

        return anomalies
