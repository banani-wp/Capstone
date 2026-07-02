# MCP Integration Guide - Loan AI System

This guide explains how the MCP (Model Context Protocol) servers are integrated into the Loan AI system.

## What is MCP?

The Model Context Protocol enables standardized communication between agents through a set of well-defined tools and interfaces. Each MCP server provides specialized functionality that agents can invoke to accomplish their tasks.

## MCP Servers Architecture

### 1. ApplicantDB Server
**Location:** `app/mcp/applicant_db_server.py`

**Purpose:** Manages applicant profile data and validation.

**Tools Provided:**

| Tool | Input | Output | Used By |
|------|-------|--------|---------|
| `get_applicant_profile` | `applicant_id: str` | Profile data with metadata | Applicant Profile Agent |
| `get_employment_history` | `applicant_id: str` | Employment history and stability | Applicant Profile Agent |
| `get_credit_history` | `applicant_id: str` | Credit account information | Applicant Profile Agent |
| `validate_completeness` | `profile: dict` | Completeness score and missing fields | Applicant Profile Agent |

**Integration Point:**
```python
# In applicant_profile_agent.py
completeness_result = await self.mcp_manager.call_server(
    "ApplicantDB",
    "validate_completeness",
    profile=applicant_profile
)
```

---

### 2. RiskRulesDB Server
**Location:** `app/mcp/risk_rules_db_server.py`

**Purpose:** Provides financial risk analysis rules and calculations.

**Tools Provided:**

| Tool | Input | Output | Used By |
|------|-------|--------|---------|
| `calculate_dti_ratio` | `monthly_income`, `monthly_obligations` | DTI ratio with category | Financial Risk Agent |
| `assess_credit_risk` | `credit_score: int` | Risk level and percentage | Financial Risk Agent |
| `evaluate_loan_risk` | `loan_amount`, `annual_income`, `existing_liabilities` | Loan-to-income ratio and risk | Financial Risk Agent |
| `detect_anomalies` | `financial_data`, `loan_details` | Anomalies list | Financial Risk Agent |
| `calculate_risk_score` | `dti_ratio`, `credit_score`, `loan_to_income`, `anomaly_detected` | Overall risk score 0-100 | Financial Risk Agent |

**Integration Points:**
```python
# In financial_risk_agent.py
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

# ... and more
```

---

### 3. DecisionSynthesis Server
**Location:** `app/mcp/decision_synthesis_server.py`

**Purpose:** Synthesizes loan decisions from multiple agent analyses.

**Tools Provided:**

| Tool | Input | Output | Used By |
|------|-------|--------|---------|
| `synthesize_decision` | All agent results | Decision with confidence and risk | Loan Decision Agent |
| `calculate_confidence` | Decision factors, anomalies, violations | Confidence score 0-1 | Loan Decision Agent |
| `get_key_factors` | All agent results | List of key decision factors | Loan Decision Agent |
| `generate_explanation` | Decision, factors, scores | Human-readable explanation | Loan Decision Agent |

**Integration Points:**
```python
# In loan_decision_agent.py
synthesis_result = await self.mcp_manager.call_server(
    "DecisionSynthesis",
    "synthesize_decision",
    applicant_profile=applicant_profile_result,
    risk_assessment=risk_assessment_result,
    compliance_check=compliance_check_result
)

factors_result = await self.mcp_manager.call_server(
    "DecisionSynthesis",
    "get_key_factors",
    applicant_profile=applicant_profile_result,
    risk_assessment=risk_assessment_result,
    compliance_check=compliance_check_result
)
```

---

### 4. NotificationSystem Server
**Location:** `app/mcp/notification_system_server.py`

**Purpose:** Handles notifications, compliance actions, and decision documentation.

**Tools Provided:**

| Tool | Input | Output | Used By |
|------|-------|--------|---------|
| `send_notification` | `applicant_id`, `notification_type`, `message` | Notification sent confirmation | Any agent |
| `log_compliance_action` | `application_id`, `action_type`, `details` | Action logged confirmation | Compliance Agent |
| `generate_case_id` | `application_id`, `decision` | Unique case ID | Loan Decision Agent |
| `archive_decision_record` | `application_id`, `decision_record` | Archive confirmation | Loan Decision Agent |
| `send_approval_notification` | `applicant_id`, `loan_amount`, `tenure_months` | Approval sent | Loan Decision Agent |
| `send_rejection_notification` | `applicant_id`, `reason` | Rejection sent | Loan Decision Agent |

**Integration Points:**
```python
# In compliance_agent.py
await self.mcp_manager.call_server(
    "NotificationSystem",
    "log_compliance_action",
    application_id="compliance_check",
    action_type="compliance_verification",
    details={...}
)
```

---

## MCP Manager

**Location:** `app/mcp/mcp_manager.py`

The MCPManager is the central orchestration point for all MCP servers.

**Key Features:**

1. **Server Registration:** Automatically initializes all MCP servers
2. **Tool Invocation:** Routes tool calls to appropriate servers
3. **Health Monitoring:** Checks server health status
4. **Tool Discovery:** Lists available tools per server

**Usage:**
```python
# Get the MCP Manager instance
mcp_manager = get_mcp_manager()

# Call a server tool
result = await mcp_manager.call_server(
    server_name="ApplicantDB",
    tool_name="validate_completeness",
    profile=applicant_profile
)

# Check health
health = mcp_manager.health_check()

# Get available tools
tools = mcp_manager.get_available_tools("RiskRulesDB")
```

---

## Base MCP Server Class

**Location:** `app/mcp/base_mcp_server.py`

All MCP servers inherit from `BaseMCPServer` which provides:

- **Tool Registration:** `register_tool(name, description, input_schema)`
- **Request Processing:** `async process_request(tool_name, **kwargs)`
- **Health Tracking:** `health_check()`, `set_health_status()`
- **Tool Listing:** `get_tools()`

**Example Custom Server:**
```python
from app.mcp.base_mcp_server import BaseMCPServer

class CustomServer(BaseMCPServer):
    def __init__(self):
        super().__init__(
            server_name="CustomServer",
            description="Custom MCP server"
        )
        self._register_tools()
    
    def _register_tools(self):
        self.register_tool(
            name="my_tool",
            description="Does something useful",
            input_schema={
                "type": "object",
                "properties": {
                    "input_param": {"type": "string"}
                },
                "required": ["input_param"]
            }
        )
    
    async def process_request(self, tool_name: str, **kwargs):
        if tool_name == "my_tool":
            return await self._my_tool(kwargs.get("input_param"))
        return {"error": f"Unknown tool: {tool_name}"}
    
    async def _my_tool(self, param: str) -> dict:
        return {"result": f"Processed: {param}"}
```

---

## Agent Integration Pattern

Every agent follows this integration pattern:

```python
from app.mcp.mcp_manager import get_mcp_manager

class MyAgent(BaseAgent):
    def __init__(self):
        super().__init__("MyAgent")
        self.mcp_manager = get_mcp_manager()
    
    async def analyze(self, data: Dict[str, Any]) -> Result:
        # Call MCP server for specialized operations
        mcp_result = await self.mcp_manager.call_server(
            "ServerName",
            "tool_name",
            param1=value1,
            param2=value2
        )
        
        # Use result in analysis
        # ... agent logic ...
        
        return result
```

---

## Data Flow with MCP

```
User Input
    │
    ▼
FastAPI Endpoint
    │
    ▼
Workflow Orchestration (LangGraph)
    │
    ├─────────► Applicant Profile Agent
    │              │
    │              ▼
    │         Call ApplicantDB MCP Server
    │              ├─► get_applicant_profile
    │              ├─► validate_completeness
    │              └─► get_employment_history
    │
    ├─────────► Financial Risk Agent
    │              │
    │              ▼
    │         Call RiskRulesDB MCP Server
    │              ├─► calculate_dti_ratio
    │              ├─► assess_credit_risk
    │              ├─► detect_anomalies
    │              └─► calculate_risk_score
    │
    ├─────────► Compliance Agent
    │              │
    │              ▼
    │         Call NotificationSystem MCP Server
    │              └─► log_compliance_action
    │
    └─────────► Loan Decision Agent
                   │
                   ▼
              Call DecisionSynthesis MCP Server
                   ├─► synthesize_decision
                   ├─► get_key_factors
                   └─► generate_explanation
                   │
                   ▼
              Call NotificationSystem MCP Server
                   ├─► generate_case_id
                   └─► send_notification
    │
    ▼
Database Storage
    │
    ▼
API Response
    │
    ▼
Streamlit UI Display
```

---

## Benefits of MCP Integration

1. **Standardization:** All agent-server communication follows consistent interface
2. **Modularity:** MCP servers can be independently tested and modified
3. **Scalability:** New agents can easily use existing MCP servers
4. **Auditability:** All MCP calls are tracked and logged
5. **Extensibility:** New MCP servers can be added without modifying agents
6. **Reusability:** MCP tools can be shared across multiple agents

---

## Testing MCP Servers

```python
# Direct server testing
from app.mcp.applicant_db_server import ApplicantDBServer

async def test_mcp_server():
    server = ApplicantDBServer()
    result = await server.process_request(
        "validate_completeness",
        profile={"age": 35, "income": 75000}
    )
    print(result)

# Via MCP Manager
from app.mcp.mcp_manager import get_mcp_manager

async def test_via_manager():
    manager = get_mcp_manager()
    result = await manager.call_server(
        "ApplicantDB",
        "validate_completeness",
        profile={"age": 35, "income": 75000}
    )
    print(result)
```

---

## Configuration and Monitoring

**Health Check Endpoint:**
```python
# GET /status
# Returns health status of all MCP servers
```

**Available Tools Discovery:**
```python
manager = get_mcp_manager()
tools = manager.get_available_tools("RiskRulesDB")
# Returns list of all tools with descriptions and schemas
```

---

## Future Enhancements

1. **Remote MCP Servers:** Deploy MCP servers as separate microservices
2. **Tool Caching:** Cache results of expensive MCP operations
3. **Async Execution:** Parallelize MCP calls where possible
4. **Tool Versioning:** Support multiple versions of MCP tools
5. **Custom Metrics:** Track performance metrics per MCP server
6. **Error Recovery:** Implement retry logic for failed MCP calls

---

This architecture ensures that the Loan AI system maintains clear separation of concerns while providing standardized communication through MCP servers.
