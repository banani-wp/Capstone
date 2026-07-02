"""Application configuration using Pydantic Settings"""

from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # Anthropic API Configuration
    anthropic_api_key: str = Field(..., alias="ANTHROPIC_API_KEY")
    anthropic_model: str = Field(
        default="claude-3-5-sonnet-20241022",
        alias="ANTHROPIC_MODEL"
    )

    # FastAPI Configuration
    fastapi_host: str = Field(default="0.0.0.0", alias="FASTAPI_HOST")
    fastapi_port: int = Field(default=8000, alias="FASTAPI_PORT")
    fastapi_env: str = Field(default="development", alias="FASTAPI_ENV")

    # Database Configuration
    database_url: str = Field(default="sqlite:///./loan_ai.db", alias="DATABASE_URL")

    # Streamlit Configuration
    streamlit_server_port: int = Field(default=8501, alias="STREAMLIT_SERVER_PORT")
    streamlit_server_headless: bool = Field(default=False, alias="STREAMLIT_SERVER_HEADLESS")

    # MCP Server Configuration
    mcp_applicant_db_port: int = Field(default=8001, alias="MCP_APPLICANT_DB_PORT")
    mcp_risk_rules_db_port: int = Field(default=8002, alias="MCP_RISK_RULES_DB_PORT")
    mcp_decision_synthesis_port: int = Field(default=8003, alias="MCP_DECISION_SYNTHESIS_PORT")
    mcp_notification_system_port: int = Field(default=8004, alias="MCP_NOTIFICATION_SYSTEM_PORT")

    # Logging Configuration
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    log_file: Optional[str] = Field(default="logs/loan_ai.log", alias="LOG_FILE")

    # Feature Flags
    enable_compliance_checks: bool = Field(default=True, alias="ENABLE_COMPLIANCE_CHECKS")
    enable_fraud_detection: bool = Field(default=True, alias="ENABLE_FRAUD_DETECTION")
    manual_review_threshold: float = Field(default=0.60, alias="MANUAL_REVIEW_THRESHOLD")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings()
