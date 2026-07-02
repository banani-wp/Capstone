"""Base MCP Server implementation"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, List
import json
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class BaseMCPServer(ABC):
    """Base class for all MCP servers"""

    def __init__(self, server_name: str, description: str):
        self.server_name = server_name
        self.description = description
        self.is_healthy = True
        self.last_check = datetime.utcnow()
        self.tools: List[Dict[str, Any]] = []

    def register_tool(self, name: str, description: str, input_schema: Dict[str, Any]):
        """Register a tool that the MCP server provides"""
        self.tools.append({
            "name": name,
            "description": description,
            "input_schema": input_schema
        })

    @abstractmethod
    async def process_request(self, tool_name: str, **kwargs) -> Dict[str, Any]:
        """Process a tool request - must be implemented by subclasses"""
        pass

    def health_check(self) -> Dict[str, Any]:
        """Check server health status"""
        return {
            "server_name": self.server_name,
            "is_healthy": self.is_healthy,
            "last_check": self.last_check.isoformat(),
            "tools_available": len(self.tools)
        }

    def get_tools(self) -> List[Dict[str, Any]]:
        """Get list of available tools"""
        return self.tools

    def set_health_status(self, is_healthy: bool):
        """Update health status"""
        self.is_healthy = is_healthy
        self.last_check = datetime.utcnow()
