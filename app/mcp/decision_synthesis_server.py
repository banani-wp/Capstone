"""MCP Server: DecisionSynthesis - Synthesizes loan decision from multiple analyses"""

from app.mcp.base_mcp_server import BaseMCPServer
from typing import Dict, Any, List
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class DecisionSynthesisServer(BaseMCPServer):
    """MCP Server for Decision Synthesis and Analysis Aggregation"""

    def __init__(self):
        super().__init__(
            server_name="DecisionSynthesis",
            description="Synthesizes loan decisions from applicant profile, risk assessment, and compliance checks"
        )
        self._register_tools()

    def _register_tools(self):
        """Register available tools"""
        self.register_tool(
            name="synthesize_decision",
            description="Synthesize final decision from all agent analyses",
            input_schema={
                "type": "object",
                "properties": {
                    "applicant_profile": {"type": "object"},
                    "risk_assessment": {"type": "object"},
                    "compliance_check": {"type": "object"}
                },
                "required": ["applicant_profile", "risk_assessment", "compliance_check"]
            }
        )

        self.register_tool(
            name="calculate_confidence",
            description="Calculate confidence score for the decision",
            input_schema={
                "type": "object",
                "properties": {
                    "decision_factors": {"type": "array", "items": {"type": "object"}},
                    "anomaly_detected": {"type": "boolean"},
                    "compliance_violations": {"type": "array"}
                }
            }
        )

        self.register_tool(
            name="get_key_factors",
            description="Extract key decision factors from analyses",
            input_schema={
                "type": "object",
                "properties": {
                    "applicant_profile": {"type": "object"},
                    "risk_assessment": {"type": "object"},
                    "compliance_check": {"type": "object"}
                }
            }
        )

        self.register_tool(
            name="generate_explanation",
            description="Generate detailed explanation for the decision",
            input_schema={
                "type": "object",
                "properties": {
                    "decision": {"type": "string"},
                    "key_factors": {"type": "array"},
                    "risk_score": {"type": "number"},
                    "confidence": {"type": "number"}
                }
            }
        )

    async def process_request(self, tool_name: str, **kwargs) -> Dict[str, Any]:
        """Process MCP requests"""
        try:
            if tool_name == "synthesize_decision":
                return await self._synthesize_decision(
                    kwargs.get("applicant_profile"),
                    kwargs.get("risk_assessment"),
                    kwargs.get("compliance_check")
                )
            elif tool_name == "calculate_confidence":
                return await self._calculate_confidence(
                    kwargs.get("decision_factors", []),
                    kwargs.get("anomaly_detected", False),
                    kwargs.get("compliance_violations", [])
                )
            elif tool_name == "get_key_factors":
                return await self._get_key_factors(
                    kwargs.get("applicant_profile"),
                    kwargs.get("risk_assessment"),
                    kwargs.get("compliance_check")
                )
            elif tool_name == "generate_explanation":
                return await self._generate_explanation(
                    kwargs.get("decision"),
                    kwargs.get("key_factors", []),
                    kwargs.get("risk_score", 0),
                    kwargs.get("confidence", 0)
                )
            else:
                return {"error": f"Unknown tool: {tool_name}"}
        except Exception as e:
            logger.error(f"Error processing request: {e}")
            self.set_health_status(False)
            return {"error": str(e)}

    async def _synthesize_decision(self, applicant_profile: Dict[str, Any],
                                   risk_assessment: Dict[str, Any],
                                   compliance_check: Dict[str, Any]) -> Dict[str, Any]:
        """Synthesize decision from all analyses"""
        logger.info("Synthesizing loan decision from multiple analyses")

        violations = compliance_check.get("violations", [])
        risk_score = risk_assessment.get("financial_risk_score", 0)
        anomaly = risk_assessment.get("anomaly_detected", False)

        decision = self._make_decision(violations, risk_score, anomaly)
        confidence = await self._calculate_confidence([], anomaly, violations)

        return {
            "decision": decision,
            "risk_score": risk_score,
            "confidence_score": confidence.get("confidence_score", 0.5),
            "compliance_status": "compliant" if not violations else "non-compliant",
            "synthesis_timestamp": datetime.utcnow().isoformat()
        }

    async def _calculate_confidence(self, decision_factors: List[Dict],
                                   anomaly_detected: bool,
                                   compliance_violations: List[str]) -> Dict[str, Any]:
        """Calculate confidence score"""
        confidence = 1.0

        if compliance_violations:
            confidence -= 0.3 * len(compliance_violations)

        if anomaly_detected:
            confidence -= 0.2

        confidence = max(0.0, min(1.0, confidence))

        return {
            "confidence_score": confidence,
            "confidence_percentage": confidence * 100,
            "factors_considered": len(decision_factors),
            "violations_count": len(compliance_violations),
            "timestamp": datetime.utcnow().isoformat()
        }

    async def _get_key_factors(self, applicant_profile: Dict[str, Any],
                               risk_assessment: Dict[str, Any],
                               compliance_check: Dict[str, Any]) -> Dict[str, Any]:
        """Extract key decision factors"""
        factors = []

        if applicant_profile.get("employment_risk") == "low":
            factors.append("Stable employment")

        if risk_assessment.get("debt_to_income_ratio", 0) < 0.36:
            factors.append("Good debt-to-income ratio")

        if risk_assessment.get("credit_score_risk_level") in ["good", "excellent"]:
            factors.append("Strong credit profile")

        if compliance_check.get("is_compliant"):
            factors.append("Fully compliant with regulations")

        if not risk_assessment.get("anomaly_detected", False):
            factors.append("No financial anomalies")

        return {
            "key_factors": factors,
            "factor_count": len(factors),
            "timestamp": datetime.utcnow().isoformat()
        }

    async def _generate_explanation(self, decision: str, key_factors: List[str],
                                   risk_score: float, confidence: float) -> Dict[str, Any]:
        """Generate decision explanation"""
        explanation_parts = [f"Decision: {decision}"]

        if key_factors:
            explanation_parts.append(f"Key factors: {', '.join(key_factors)}")

        explanation_parts.append(f"Risk Score: {risk_score:.1f}/100")
        explanation_parts.append(f"Confidence: {confidence:.1%}")

        return {
            "explanation": " | ".join(explanation_parts),
            "decision": decision,
            "risk_score": risk_score,
            "confidence": confidence,
            "timestamp": datetime.utcnow().isoformat()
        }

    @staticmethod
    def _make_decision(violations: List[str], risk_score: float, anomaly_detected: bool) -> str:
        """Make decision based on analysis results"""
        if violations:
            return "Rejected"
        elif risk_score > 85:
            return "Rejected"
        elif risk_score > 60 or anomaly_detected:
            return "Requires Manual Review"
        else:
            return "Approved"
