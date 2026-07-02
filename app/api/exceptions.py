"""Custom exception classes for API"""

from fastapi import HTTPException, status


class LoanApplicationException(HTTPException):
    """Base exception for loan application errors"""
    def __init__(self, detail: str, status_code: int = status.HTTP_400_BAD_REQUEST):
        super().__init__(status_code=status_code, detail=detail)


class ApplicationNotFound(HTTPException):
    """Application not found exception"""
    def __init__(self, application_id: str):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Application {application_id} not found"
        )


class AgentExecutionException(HTTPException):
    """Agent execution failed"""
    def __init__(self, detail: str):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Agent execution error: {detail}"
        )


class ComplianceViolationException(HTTPException):
    """Compliance violation detected"""
    def __init__(self, violations: list[str]):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Compliance violations: {', '.join(violations)}"
        )


class MCPServerException(HTTPException):
    """MCP server communication error"""
    def __init__(self, server_name: str, detail: str):
        super().__init__(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"MCP server '{server_name}' error: {detail}"
        )
