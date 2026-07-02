"""MCP Manager - Orchestrates all MCP servers"""

from typing import Dict, Any, List, Optional
import logging
from app.mcp.applicant_db_server import ApplicantDBServer
from app.mcp.risk_rules_db_server import RiskRulesDBServer
from app.mcp.decision_synthesis_server import DecisionSynthesisServer
from app.mcp.notification_system_server import NotificationSystemServer

logger = logging.getLogger(__name__)


class MCPManager:
    """Manages all MCP servers and their communication"""

    def __init__(self):
        self.servers: Dict[str, Any] = {}
        self._initialize_servers()

    def _initialize_servers(self):
        """Initialize all MCP servers"""
        logger.info("Initializing MCP servers...")

        self.servers["ApplicantDB"] = ApplicantDBServer()
        self.servers["RiskRulesDB"] = RiskRulesDBServer()
        self.servers["DecisionSynthesis"] = DecisionSynthesisServer()
        self.servers["NotificationSystem"] = NotificationSystemServer()

        logger.info(f"Initialized {len(self.servers)} MCP servers")

    async def call_server(self, server_name: str, tool_name: str, **kwargs) -> Dict[str, Any]:
        """Call a specific server's tool"""
        if server_name not in self.servers:
            return {"error": f"Unknown server: {server_name}"}

        server = self.servers[server_name]
        logger.debug(f"Calling {server_name}.{tool_name}")

        return await server.process_request(tool_name, **kwargs)

    def get_server(self, server_name: str) -> Optional[Any]:
        """Get a specific server instance"""
        return self.servers.get(server_name)

    def get_all_servers(self) -> Dict[str, Any]:
        """Get all server instances"""
        return self.servers

    def get_available_tools(self, server_name: str) -> List[Dict[str, Any]]:
        """Get available tools for a server"""
        if server_name not in self.servers:
            return []
        return self.servers[server_name].get_tools()

    def health_check(self) -> Dict[str, Any]:
        """Check health of all servers"""
        health_status = {
            "timestamp": str(__import__("datetime").datetime.utcnow().isoformat()),
            "servers": {}
        }

        for server_name, server in self.servers.items():
            health_status["servers"][server_name] = server.health_check()

        all_healthy = all(s["is_healthy"] for s in health_status["servers"].values())
        health_status["overall_status"] = "healthy" if all_healthy else "degraded"

        return health_status


# Global MCP Manager instance
_mcp_manager: Optional[MCPManager] = None


def get_mcp_manager() -> MCPManager:
    """Get or create the global MCP Manager instance"""
    global _mcp_manager
    if _mcp_manager is None:
        _mcp_manager = MCPManager()
    return _mcp_manager
