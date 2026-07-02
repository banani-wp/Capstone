# 🏗️ System Architecture - Loan AI

## High-Level Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                            │
│              Streamlit Web UI (Port 8501)                        │
│   - Application Form    - Status Checker    - Dashboard          │
└─────────────────────────────────┬───────────────────────────────┘
                                  │
                                  ▼ HTTP
┌─────────────────────────────────────────────────────────────────┐
│                    MICROSERVICE LAYER                            │
│           FastAPI REST API (Port 8000)                          │
│  - /applications/submit         - /applications/{id}             │
│  - /applications/{id}/evaluate  - /applications/{id}/audit-trail │
│  - /applications (list)          - /health, /status              │
└─────────────────────────────────┬───────────────────────────────┘
                                  │
                                  ▼ Python Direct Call
┌─────────────────────────────────────────────────────────────────┐
│                   ORCHESTRATION LAYER                            │
│              LangGraph Workflow Engine                           │
│  - StateGraph execution    - Node management    - Decision logic │
└──────────┬──────────┬──────────┬──────────┬─────────────────────┘
           │          │          │          │
           ▼          ▼          ▼          ▼
┌──────────────────────────────────────────────────────────────────┐
│                       AGENT LAYER                                │
│  ┌─────────────────┐  ┌──────────────────┐  ┌──────────────────┐ │
│  │ Applicant       │  │ Financial Risk   │  │ Compliance       │ │
│  │ Profile Agent   │  │ Agent            │  │ Agent            │ │
│  └─────────────────┘  └──────────────────┘  └──────────────────┘ │
│                                                                    │
│  ┌──────────────────────────────────────┐                        │
│  │ Loan Decision Agent                  │                        │
│  │ (Synthesizes all outputs)            │                        │
│  └──────────────────────────────────────┘                        │
└──────────┬──────────┬──────────┬──────────┬─────────────────────┘
           │          │          │          │
           ▼          ▼          ▼          ▼
┌─────────────────────────────────────────────────────────────────┐
│                    LLM LAYER                                     │
│            Claude 3.5 Sonnet via Anthropic API                 │
└──────────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. Presentation Layer (UI)
**File:** `app/ui/streamlit_app.py`

**Components:**
- **Application Form**: Collects applicant and loan data
- **Status Checker**: Real-time application status
- **Dashboard**: Analytics and application listing

**Technologies:**
- Streamlit (interactive web framework)
- HTTP client (requests library)
- Session state management

### 2. Microservice Layer (API)
**File:** `app/main_api.py` + `app/api/routes/applications.py`

**Endpoints:**
```
POST   /api/v1/applications/submit           → Submit new application
POST   /api/v1/applications/{id}/evaluate    → Trigger evaluation
GET    /api/v1/applications/{id}             → Get application details
GET    /api/v1/applications/{id}/audit-trail → Get decision history
GET    /api/v1/applications                  → List applications
GET    /health                               → Health check
```

**Features:**
- Async request handling
- CORS middleware
- Exception handling
- Request validation
- Database persistence

### 3. Orchestration Layer
**File:** `app/orchestration/workflow.py`

**Architecture Pattern:**
```
LangGraph StateGraph

START → Applicant Profile Agent → Financial Risk Agent → 
        Compliance Agent → Loan Decision Agent → END
```

**State Management:**
```python
LoanEvaluationState {
  - application_id: str
  - application: LoanApplication
  - applicant_profile_result: ApplicantProfileResult
  - risk_assessment_result: RiskAssessmentResult
  - compliance_check_result: ComplianceCheckResult
  - loan_decision_result: LoanDecisionResult
  - workflow_started_at: datetime
  - workflow_completed_at: datetime
  - error_message: str
}
```

**Node Execution:**
1. **applicant_profile** - Analyzes applicant data
2. **financial_risk** - Evaluates financial metrics
3. **compliance_check** - Verifies regulatory compliance
4. **loan_decision** - Synthesizes final decision
5. **end** - Finalizes workflow

### 4. Agent Layer

#### 4.1 Applicant Profile Agent
**File:** `app/agents/applicant_profile_agent.py`

**Input:**
```python
{
  "age": 35,
  "income": 75000,
  "employment_type": "full_time",
  "employment_years": 5
}
```

**Processing:**
- Age validation and risk assessment
- Employment stability calculation
- Income stability scoring (0-100)
- Completeness flag detection

**Output:**
```python
ApplicantProfileResult {
  "income_stability_score": 75,
  "employment_risk": "low",
  "credit_history_summary": "...",
  "completeness_flags": [...],
  "agent_reasoning": "..."
}
```

#### 4.2 Financial Risk Agent
**File:** `app/agents/financial_risk_agent.py`

**Input:**
```python
{
  "profile": {...},
  "financial_metrics": {
    "credit_score": 720,
    "existing_liabilities": 50000
  },
  "loan_details": {
    "loan_amount": 200000,
    "tenure_months": 60
  }
}
```

**Calculations:**
- DTI Ratio = Total Monthly Obligations / Monthly Income
- Credit Risk Categorization (poor/fair/good/excellent)
- Loan-to-Income Ratio = Loan Amount / Annual Income
- Monthly Payment Calculation (standard amortization)
- Anomaly Detection

**Output:**
```python
RiskAssessmentResult {
  "debt_to_income_ratio": 0.35,
  "credit_score_risk_level": "good",
  "loan_amount_risk": "low",
  "anomaly_detected": false,
  "financial_risk_score": 25,
  "agent_reasoning": "..."
}
```

#### 4.3 Compliance Agent
**File:** `app/agents/compliance_agent.py`

**Checks:**
- Age requirements (18-85)
- Loan amount constraints (5K-2M)
- Tenure limits (6-360 months)
- Location validation
- Employment history adequacy
- Large loan enhanced diligence

**Output:**
```python
ComplianceCheckResult {
  "is_compliant": true,
  "violations": [],
  "regulatory_flags": [],
  "agent_reasoning": "..."
}
```

#### 4.4 Loan Decision Agent
**File:** `app/agents/loan_decision_agent.py`

**Decision Logic:**
```
IF compliance_violations > 0
  → REJECT (confidence: high)
ELSE IF financial_risk_score > 85
  → REJECT (confidence: high)
ELSE IF confidence < 60% OR anomalies_detected
  → MANUAL_REVIEW
ELSE
  → APPROVE or REJECT based on synthesized score
```

**Output:**
```python
LoanDecisionResult {
  "decision": "Approved",
  "confidence_score": 0.85,
  "risk_score": 25,
  "key_decision_factors": [...],
  "explanation": "...",
  "agent_reasoning": "..."
}
```

### 5. LLM Layer
**Service:** Anthropic Claude API

**Model:** claude-3-5-sonnet-20241022

**Agent Integration:**
Each agent class inherits from `BaseAgent`:

```python
class BaseAgent:
  - call_llm(system_prompt, user_message) → str
  - parse_json_response(response) → Dict
  - add_message(role, content)
  - clear_history()
```

**Prompt Engineering:**
- System prompts define agent role and analysis criteria
- Structured JSON outputs for reliable parsing
- Conversation history for multi-turn reasoning

### 6. Database Layer
**File:** `app/db/models.py` + `app/db/database.py`

**Tables:**
1. **loan_applications**
   - id (UUID)
   - application_id (unique index)
   - applicant_id (index)
   - profile_data (JSON)
   - loan_details (JSON)
   - financial_metrics (JSON)
   - decision_results (JSON)
   - status (index)
   - created_at, updated_at, completed_at
   - workflow_log (JSON)

2. **audit_logs**
   - id (UUID)
   - application_id (index)
   - agent_name
   - stage
   - action
   - details (JSON)
   - timestamp

3. **mcp_server_status**
   - id (UUID)
   - server_name (unique)
   - is_healthy (boolean)
   - last_check (timestamp)

**Indexes:**
- `idx_applicant_created` - Queries by applicant + date
- `idx_status_created` - Filtering by status
- `idx_decision_created` - Analytics queries
- `idx_app_timestamp` - Audit trail queries

### 7. Data Flow

#### A. Application Submission Flow
```
User Input (Streamlit)
    ↓
FastAPI Validation (Pydantic)
    ↓
Database Storage (SQLAlchemy)
    ↓
Return Application ID
```

#### B. Application Evaluation Flow
```
Fetch from Database
    ↓
LangGraph Orchestration
    ├→ Agent 1: Applicant Profile
    ├→ Agent 2: Financial Risk
    ├→ Agent 3: Compliance Check
    └→ Agent 4: Loan Decision (synthesizes)
    ↓
Update Database with Results
    ↓
Return Decision to User
```

#### C. Status Check Flow
```
User Query (Application ID)
    ↓
Database Lookup
    ↓
Format Response with All Agent Results
    ↓
Display in Streamlit UI
```

## Design Patterns

### 1. Agent Pattern
Each agent:
- Inherits from `BaseAgent`
- Communicates with Claude API
- Returns structured `Result` model
- Focuses on single responsibility

### 2. Orchestration Pattern
LangGraph manages:
- Node execution order
- State passing between nodes
- Error handling
- Workflow completion

### 3. State Management Pattern
Immutable state transitions:
- Each node reads complete state
- Each node returns modified state
- LangGraph manages state merge

### 4. Database Pattern
- ORM for type safety (SQLAlchemy)
- Async operations (AsyncSession)
- JSON columns for flexibility
- Audit trail via separate table

## Scalability Considerations

### Horizontal Scaling
- **Stateless Agents**: Deploy agent instances independently
- **Load Balancer**: Frontend with multiple FastAPI instances
- **Database Connection Pooling**: Share DB connections efficiently

### Vertical Scaling
- **Async Operations**: Non-blocking I/O with asyncio
- **Caching**: Redis for frequently accessed data
- **Query Optimization**: Indexed columns for fast lookups

### Performance Optimization
1. **Prompt Caching**: Cache agent system prompts
2. **Batch Processing**: Evaluate multiple apps in parallel
3. **Result Caching**: Cache compliance checks (TTL: 24h)
4. **Database Indexing**: Already configured

## Error Handling

### Levels
1. **Validation**: Pydantic models catch invalid input
2. **Agent**: Try-catch blocks with detailed logging
3. **Orchestration**: Workflow error tracking
4. **API**: HTTPException responses with status codes
5. **Database**: Transaction rollback on errors

### Recovery
- Retry logic for transient failures
- Graceful degradation for service timeouts
- Audit trail for debugging failures

## Security Architecture

### Input Validation
- Pydantic models for all inputs
- Type checking and range validation
- SQL injection prevention (SQLAlchemy ORM)

### Data Protection
- SQLite encryption option available
- API authentication hooks (ready to implement)
- CORS configuration for frontend

### Audit & Compliance
- Complete audit trail in database
- Timestamped decision records
- Explainable reasoning for all decisions

## Monitoring & Observability

### Logging
- Structured logging at each layer
- Application logs in `logs/` directory
- Log levels: DEBUG, INFO, WARNING, ERROR

### Metrics
- Decision distribution (Approve/Reject/Review)
- Agent execution times
- API response times
- Database query performance

### Health Checks
- `/health` endpoint
- `/status` endpoint with component details
- MCP server availability tracking

---

This architecture supports automated loan approval decisions with explainability, scalability, and maintainability at its core.
