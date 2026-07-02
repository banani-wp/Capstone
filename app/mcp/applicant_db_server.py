"""MCP Server: ApplicantDB - Manages applicant profile data and validation"""

from app.mcp.base_mcp_server import BaseMCPServer
from typing import Dict, Any, Optional
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class ApplicantDBServer(BaseMCPServer):
    """MCP Server for Applicant Profile Database Operations"""

    def __init__(self):
        super().__init__(
            server_name="ApplicantDB",
            description="Manages applicant profile data, employment history, and credit information"
        )
        self._register_tools()
        self.applicant_cache = {}

    def _register_tools(self):
        """Register available tools"""
        self.register_tool(
            name="get_applicant_profile",
            description="Retrieve applicant profile and basic information",
            input_schema={
                "type": "object",
                "properties": {
                    "applicant_id": {"type": "string", "description": "Unique applicant identifier"}
                },
                "required": ["applicant_id"]
            }
        )

        self.register_tool(
            name="get_employment_history",
            description="Retrieve applicant employment history and stability",
            input_schema={
                "type": "object",
                "properties": {
                    "applicant_id": {"type": "string", "description": "Unique applicant identifier"}
                },
                "required": ["applicant_id"]
            }
        )

        self.register_tool(
            name="get_credit_history",
            description="Retrieve applicant credit history summary",
            input_schema={
                "type": "object",
                "properties": {
                    "applicant_id": {"type": "string", "description": "Unique applicant identifier"}
                },
                "required": ["applicant_id"]
            }
        )

        self.register_tool(
            name="validate_completeness",
            description="Validate applicant profile data completeness",
            input_schema={
                "type": "object",
                "properties": {
                    "profile": {"type": "object", "description": "Applicant profile data"}
                },
                "required": ["profile"]
            }
        )

    async def process_request(self, tool_name: str, **kwargs) -> Dict[str, Any]:
        """Process MCP requests"""
        try:
            if tool_name == "get_applicant_profile":
                return await self._get_applicant_profile(kwargs.get("applicant_id"))
            elif tool_name == "get_employment_history":
                return await self._get_employment_history(kwargs.get("applicant_id"))
            elif tool_name == "get_credit_history":
                return await self._get_credit_history(kwargs.get("applicant_id"))
            elif tool_name == "validate_completeness":
                return await self._validate_completeness(kwargs.get("profile"))
            else:
                return {"error": f"Unknown tool: {tool_name}"}
        except Exception as e:
            logger.error(f"Error processing request: {e}")
            self.set_health_status(False)
            return {"error": str(e)}

    async def _get_applicant_profile(self, applicant_id: str) -> Dict[str, Any]:
        """Retrieve applicant profile from database"""
        logger.info(f"Fetching profile for applicant: {applicant_id}")
        return {
            "applicant_id": applicant_id,
            "profile_retrieved": True,
            "data_source": "ApplicantDB",
            "timestamp": datetime.utcnow().isoformat()
        }

    async def _get_employment_history(self, applicant_id: str) -> Dict[str, Any]:
        """Retrieve employment history and calculate stability"""
        logger.info(f"Fetching employment history for: {applicant_id}")
        return {
            "applicant_id": applicant_id,
            "employment_history_retrieved": True,
            "employment_stability": "stable",
            "employment_years": 5,
            "data_source": "ApplicantDB",
            "timestamp": datetime.utcnow().isoformat()
        }

    async def _get_credit_history(self, applicant_id: str) -> Dict[str, Any]:
        """Retrieve credit history summary"""
        logger.info(f"Fetching credit history for: {applicant_id}")
        return {
            "applicant_id": applicant_id,
            "credit_history_retrieved": True,
            "credit_accounts": 3,
            "average_age_months": 60,
            "data_source": "ApplicantDB",
            "timestamp": datetime.utcnow().isoformat()
        }

    async def _validate_completeness(self, profile: Dict[str, Any]) -> Dict[str, Any]:
        """Validate profile data completeness"""
        logger.info("Validating profile completeness")

        required_fields = ["age", "income", "employment_type", "employment_years"]
        missing_fields = [f for f in required_fields if f not in profile or profile[f] is None]

        return {
            "is_complete": len(missing_fields) == 0,
            "missing_fields": missing_fields,
            "completeness_percentage": ((len(required_fields) - len(missing_fields)) / len(required_fields)) * 100,
            "validation_timestamp": datetime.utcnow().isoformat()
        }
