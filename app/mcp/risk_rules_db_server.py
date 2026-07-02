"""MCP Server: RiskRulesDB - Financial risk analysis rules and calculations"""

from app.mcp.base_mcp_server import BaseMCPServer
from typing import Dict, Any
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class RiskRulesDBServer(BaseMCPServer):
    """MCP Server for Risk Analysis Rules and Calculations"""

    def __init__(self):
        super().__init__(
            server_name="RiskRulesDB",
            description="Manages financial risk assessment rules, thresholds, and calculations"
        )
        self._register_tools()

    def _register_tools(self):
        """Register available tools"""
        self.register_tool(
            name="calculate_dti_ratio",
            description="Calculate Debt-to-Income ratio from financial data",
            input_schema={
                "type": "object",
                "properties": {
                    "monthly_income": {"type": "number"},
                    "monthly_obligations": {"type": "number"}
                },
                "required": ["monthly_income", "monthly_obligations"]
            }
        )

        self.register_tool(
            name="assess_credit_risk",
            description="Assess credit risk level based on credit score",
            input_schema={
                "type": "object",
                "properties": {
                    "credit_score": {"type": "integer", "description": "Credit score (300-850)"}
                },
                "required": ["credit_score"]
            }
        )

        self.register_tool(
            name="evaluate_loan_risk",
            description="Evaluate loan amount risk based on income and liabilities",
            input_schema={
                "type": "object",
                "properties": {
                    "loan_amount": {"type": "number"},
                    "annual_income": {"type": "number"},
                    "existing_liabilities": {"type": "number"}
                },
                "required": ["loan_amount", "annual_income", "existing_liabilities"]
            }
        )

        self.register_tool(
            name="detect_anomalies",
            description="Detect financial anomalies in the application",
            input_schema={
                "type": "object",
                "properties": {
                    "financial_data": {"type": "object", "description": "Applicant financial data"},
                    "loan_details": {"type": "object", "description": "Loan request details"}
                },
                "required": ["financial_data", "loan_details"]
            }
        )

        self.register_tool(
            name="calculate_risk_score",
            description="Calculate comprehensive financial risk score",
            input_schema={
                "type": "object",
                "properties": {
                    "dti_ratio": {"type": "number"},
                    "credit_score": {"type": "integer"},
                    "loan_to_income": {"type": "number"},
                    "anomaly_detected": {"type": "boolean"}
                },
                "required": ["dti_ratio", "credit_score", "loan_to_income"]
            }
        )

    async def process_request(self, tool_name: str, **kwargs) -> Dict[str, Any]:
        """Process MCP requests"""
        try:
            if tool_name == "calculate_dti_ratio":
                return await self._calculate_dti_ratio(
                    kwargs.get("monthly_income"),
                    kwargs.get("monthly_obligations")
                )
            elif tool_name == "assess_credit_risk":
                return await self._assess_credit_risk(kwargs.get("credit_score"))
            elif tool_name == "evaluate_loan_risk":
                return await self._evaluate_loan_risk(
                    kwargs.get("loan_amount"),
                    kwargs.get("annual_income"),
                    kwargs.get("existing_liabilities")
                )
            elif tool_name == "detect_anomalies":
                return await self._detect_anomalies(
                    kwargs.get("financial_data"),
                    kwargs.get("loan_details")
                )
            elif tool_name == "calculate_risk_score":
                return await self._calculate_risk_score(
                    kwargs.get("dti_ratio"),
                    kwargs.get("credit_score"),
                    kwargs.get("loan_to_income"),
                    kwargs.get("anomaly_detected", False)
                )
            else:
                return {"error": f"Unknown tool: {tool_name}"}
        except Exception as e:
            logger.error(f"Error processing request: {e}")
            self.set_health_status(False)
            return {"error": str(e)}

    async def _calculate_dti_ratio(self, monthly_income: float, monthly_obligations: float) -> Dict[str, Any]:
        """Calculate DTI ratio"""
        if monthly_income <= 0:
            return {"error": "Invalid monthly income"}

        dti_ratio = monthly_obligations / monthly_income
        return {
            "dti_ratio": dti_ratio,
            "monthly_income": monthly_income,
            "monthly_obligations": monthly_obligations,
            "dti_category": self._categorize_dti(dti_ratio),
            "timestamp": datetime.utcnow().isoformat()
        }

    async def _assess_credit_risk(self, credit_score: int) -> Dict[str, Any]:
        """Assess credit risk based on score"""
        risk_levels = {
            (300, 579): "poor",
            (580, 669): "fair",
            (670, 739): "good",
            (740, 850): "excellent"
        }

        risk_level = "unknown"
        for (min_score, max_score), level in risk_levels.items():
            if min_score <= credit_score <= max_score:
                risk_level = level
                break

        return {
            "credit_score": credit_score,
            "risk_level": risk_level,
            "risk_percentage": self._calculate_risk_percentage(credit_score),
            "timestamp": datetime.utcnow().isoformat()
        }

    async def _evaluate_loan_risk(self, loan_amount: float, annual_income: float, existing_liabilities: float) -> Dict[str, Any]:
        """Evaluate loan risk"""
        loan_to_income = loan_amount / annual_income if annual_income > 0 else 0
        total_obligations = loan_amount + existing_liabilities

        risk_level = "low" if loan_to_income < 5 else "medium" if loan_to_income < 7 else "high"

        return {
            "loan_amount": loan_amount,
            "annual_income": annual_income,
            "loan_to_income_ratio": loan_to_income,
            "total_future_obligations": total_obligations,
            "risk_level": risk_level,
            "timestamp": datetime.utcnow().isoformat()
        }

    async def _detect_anomalies(self, financial_data: Dict[str, Any], loan_details: Dict[str, Any]) -> Dict[str, Any]:
        """Detect financial anomalies"""
        anomalies = []

        income = financial_data.get("income", 0)
        loan_amount = loan_details.get("loan_amount", 0)

        if loan_amount > income * 10:
            anomalies.append("Loan amount exceeds 10x annual income")

        return {
            "anomaly_detected": len(anomalies) > 0,
            "anomalies": anomalies,
            "anomaly_count": len(anomalies),
            "timestamp": datetime.utcnow().isoformat()
        }

    async def _calculate_risk_score(self, dti_ratio: float, credit_score: int, loan_to_income: float, anomaly_detected: bool = False) -> Dict[str, Any]:
        """Calculate comprehensive risk score"""
        score = 0

        if dti_ratio < 0.36:
            score += 10
        elif dti_ratio < 0.50:
            score += 25
        else:
            score += 50

        if credit_score >= 740:
            score += 10
        elif credit_score >= 670:
            score += 20
        elif credit_score >= 580:
            score += 40
        else:
            score += 60

        if loan_to_income < 3:
            score += 5
        elif loan_to_income < 5:
            score += 15
        else:
            score += 30

        if anomaly_detected:
            score += 25

        return {
            "financial_risk_score": min(score, 100),
            "dti_contribution": self._get_dti_contribution(dti_ratio),
            "credit_contribution": self._get_credit_contribution(credit_score),
            "lti_contribution": self._get_lti_contribution(loan_to_income),
            "anomaly_contribution": 25 if anomaly_detected else 0,
            "timestamp": datetime.utcnow().isoformat()
        }

    @staticmethod
    def _categorize_dti(dti_ratio: float) -> str:
        """Categorize DTI ratio"""
        if dti_ratio < 0.36:
            return "excellent"
        elif dti_ratio < 0.50:
            return "acceptable"
        else:
            return "high"

    @staticmethod
    def _calculate_risk_percentage(credit_score: int) -> float:
        """Calculate risk percentage from credit score"""
        return max(0, (850 - credit_score) / 850 * 100)

    @staticmethod
    def _get_dti_contribution(dti_ratio: float) -> str:
        """Get DTI contribution description"""
        if dti_ratio < 0.36:
            return "low"
        elif dti_ratio < 0.50:
            return "moderate"
        else:
            return "high"

    @staticmethod
    def _get_credit_contribution(credit_score: int) -> str:
        """Get credit score contribution description"""
        if credit_score >= 740:
            return "positive"
        elif credit_score >= 670:
            return "neutral"
        else:
            return "negative"

    @staticmethod
    def _get_lti_contribution(loan_to_income: float) -> str:
        """Get loan-to-income contribution description"""
        if loan_to_income < 3:
            return "low"
        elif loan_to_income < 5:
            return "moderate"
        else:
            return "high"
