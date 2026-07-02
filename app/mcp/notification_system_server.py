"""MCP Server: NotificationSystem - Handles notifications and compliance actions"""

from app.mcp.base_mcp_server import BaseMCPServer
from typing import Dict, Any
import logging
from datetime import datetime
import uuid

logger = logging.getLogger(__name__)


class NotificationSystemServer(BaseMCPServer):
    """MCP Server for Compliance Actions and Notifications"""

    def __init__(self):
        super().__init__(
            server_name="NotificationSystem",
            description="Manages notifications, compliance actions, and decision documentation"
        )
        self._register_tools()
        self.notification_log = []

    def _register_tools(self):
        """Register available tools"""
        self.register_tool(
            name="send_notification",
            description="Send notification to applicant",
            input_schema={
                "type": "object",
                "properties": {
                    "applicant_id": {"type": "string"},
                    "notification_type": {"type": "string"},
                    "message": {"type": "string"}
                },
                "required": ["applicant_id", "notification_type", "message"]
            }
        )

        self.register_tool(
            name="log_compliance_action",
            description="Log compliance-related action",
            input_schema={
                "type": "object",
                "properties": {
                    "application_id": {"type": "string"},
                    "action_type": {"type": "string"},
                    "details": {"type": "object"}
                },
                "required": ["application_id", "action_type"]
            }
        )

        self.register_tool(
            name="generate_case_id",
            description="Generate unique case ID for decision tracking",
            input_schema={
                "type": "object",
                "properties": {
                    "application_id": {"type": "string"},
                    "decision": {"type": "string"}
                },
                "required": ["application_id", "decision"]
            }
        )

        self.register_tool(
            name="archive_decision_record",
            description="Archive final decision record for audit trail",
            input_schema={
                "type": "object",
                "properties": {
                    "application_id": {"type": "string"},
                    "decision_record": {"type": "object"}
                },
                "required": ["application_id", "decision_record"]
            }
        )

        self.register_tool(
            name="send_approval_notification",
            description="Send approval notification to applicant",
            input_schema={
                "type": "object",
                "properties": {
                    "applicant_id": {"type": "string"},
                    "loan_amount": {"type": "number"},
                    "tenure_months": {"type": "integer"}
                },
                "required": ["applicant_id", "loan_amount", "tenure_months"]
            }
        )

        self.register_tool(
            name="send_rejection_notification",
            description="Send rejection notification with reason",
            input_schema={
                "type": "object",
                "properties": {
                    "applicant_id": {"type": "string"},
                    "reason": {"type": "string"}
                },
                "required": ["applicant_id", "reason"]
            }
        )

    async def process_request(self, tool_name: str, **kwargs) -> Dict[str, Any]:
        """Process MCP requests"""
        try:
            if tool_name == "send_notification":
                return await self._send_notification(
                    kwargs.get("applicant_id"),
                    kwargs.get("notification_type"),
                    kwargs.get("message")
                )
            elif tool_name == "log_compliance_action":
                return await self._log_compliance_action(
                    kwargs.get("application_id"),
                    kwargs.get("action_type"),
                    kwargs.get("details", {})
                )
            elif tool_name == "generate_case_id":
                return await self._generate_case_id(
                    kwargs.get("application_id"),
                    kwargs.get("decision")
                )
            elif tool_name == "archive_decision_record":
                return await self._archive_decision_record(
                    kwargs.get("application_id"),
                    kwargs.get("decision_record")
                )
            elif tool_name == "send_approval_notification":
                return await self._send_approval_notification(
                    kwargs.get("applicant_id"),
                    kwargs.get("loan_amount"),
                    kwargs.get("tenure_months")
                )
            elif tool_name == "send_rejection_notification":
                return await self._send_rejection_notification(
                    kwargs.get("applicant_id"),
                    kwargs.get("reason")
                )
            else:
                return {"error": f"Unknown tool: {tool_name}"}
        except Exception as e:
            logger.error(f"Error processing request: {e}")
            self.set_health_status(False)
            return {"error": str(e)}

    async def _send_notification(self, applicant_id: str, notification_type: str,
                                 message: str) -> Dict[str, Any]:
        """Send notification to applicant"""
        logger.info(f"Sending {notification_type} notification to {applicant_id}")

        notification = {
            "applicant_id": applicant_id,
            "type": notification_type,
            "message": message,
            "timestamp": datetime.utcnow().isoformat()
        }
        self.notification_log.append(notification)

        return {
            "notification_sent": True,
            "applicant_id": applicant_id,
            "notification_type": notification_type,
            "timestamp": notification["timestamp"]
        }

    async def _log_compliance_action(self, application_id: str, action_type: str,
                                     details: Dict[str, Any]) -> Dict[str, Any]:
        """Log compliance action"""
        logger.info(f"Logging compliance action: {action_type} for {application_id}")

        return {
            "application_id": application_id,
            "action_type": action_type,
            "action_logged": True,
            "log_timestamp": datetime.utcnow().isoformat(),
            "details_logged": len(details) > 0
        }

    async def _generate_case_id(self, application_id: str, decision: str) -> Dict[str, Any]:
        """Generate unique case ID"""
        case_id = f"CASE-{uuid.uuid4().hex[:8].upper()}-{application_id}"

        logger.info(f"Generated case ID: {case_id} for decision: {decision}")

        return {
            "case_id": case_id,
            "application_id": application_id,
            "decision": decision,
            "generated_at": datetime.utcnow().isoformat()
        }

    async def _archive_decision_record(self, application_id: str,
                                       decision_record: Dict[str, Any]) -> Dict[str, Any]:
        """Archive decision record"""
        logger.info(f"Archiving decision record for {application_id}")

        return {
            "application_id": application_id,
            "archived": True,
            "archive_timestamp": datetime.utcnow().isoformat(),
            "record_keys": list(decision_record.keys())
        }

    async def _send_approval_notification(self, applicant_id: str,
                                         loan_amount: float,
                                         tenure_months: int) -> Dict[str, Any]:
        """Send approval notification"""
        message = f"Congratulations! Your loan application has been approved. Loan Amount: ${loan_amount:,.2f}, Tenure: {tenure_months} months"

        logger.info(f"Sending approval notification to {applicant_id}")

        return {
            "applicant_id": applicant_id,
            "notification_type": "approval",
            "message": message,
            "loan_amount": loan_amount,
            "tenure_months": tenure_months,
            "sent_at": datetime.utcnow().isoformat()
        }

    async def _send_rejection_notification(self, applicant_id: str,
                                          reason: str) -> Dict[str, Any]:
        """Send rejection notification"""
        message = f"Your loan application has been declined. Reason: {reason}"

        logger.info(f"Sending rejection notification to {applicant_id}")

        return {
            "applicant_id": applicant_id,
            "notification_type": "rejection",
            "message": message,
            "reason": reason,
            "sent_at": datetime.utcnow().isoformat()
        }
