"""Base agent class for all domain-specific agents"""

from abc import ABC, abstractmethod
from anthropic import Anthropic
from app.core.config import settings
from typing import Any, Dict
import logging
import json

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """Base class for all specialized agents"""

    def __init__(self, agent_name: str):
        self.agent_name = agent_name
        self.client = Anthropic(api_key=settings.anthropic_api_key)
        self.model = settings.anthropic_model
        self.conversation_history = []

    def add_message(self, role: str, content: str):
        """Add message to conversation history"""
        self.conversation_history.append({
            "role": role,
            "content": content
        })

    def call_llm(self, system_prompt: str, user_message: str, tools: list = None) -> str:
        """Call Claude API with conversation context"""
        self.add_message("user", user_message)

        kwargs = {
            "model": self.model,
            "max_tokens": 2048,
            "system": system_prompt,
            "messages": self.conversation_history,
        }

        if tools:
            kwargs["tools"] = tools

        response = self.client.messages.create(**kwargs)

        assistant_message = response.content[0].text
        self.add_message("assistant", assistant_message)

        return assistant_message

    def parse_json_response(self, response: str) -> Dict[str, Any]:
        """Extract and parse JSON from LLM response"""
        try:
            # Try to find JSON in the response
            start = response.find('{')
            end = response.rfind('}') + 1

            if start != -1 and end > start:
                json_str = response[start:end]
                return json.loads(json_str)
            else:
                return {"raw_response": response}
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON: {e}")
            return {"raw_response": response, "parse_error": str(e)}

    def clear_history(self):
        """Clear conversation history for new context"""
        self.conversation_history = []

    @abstractmethod
    async def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze data and return results - must be implemented by subclasses"""
        pass
