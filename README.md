# 🏦 Loan AI - Agentic Intelligent Loan Approval System

A multi-agent AI system leveraging Claude API and LangGraph orchestration to automate loan application analysis and approval decisions.

## 🎯 System Overview

This project implements a distributed, microservices-based Agentic AI architecture with:

- **Presentation Layer**: Streamlit chatbot UI
- **Microservice Layer**: FastAPI REST endpoints
- **Orchestration Layer**: LangGraph-based workflow engine
- **Agent Layer**: 4 domain-specific agents
- **Communication Layer**: Multi-agent collaboration

## 🏗️ Architecture

### Multi-Agent System

1. **Applicant Profile Agent** - Analyzes demographics and employment
2. **Financial Risk Agent** - Evaluates financial metrics and risk
3. **Compliance Agent** - Ensures regulatory compliance
4. **Loan Decision Agent** - Synthesizes all outputs into final decision

### Workflow

```
Application Submission 
    ↓
FastAPI Validation
    ↓
LangGraph Orchestration
    ↓
Applicant Profile Analysis
    ↓
Financial Risk Analysis
    ↓
Compliance Check
    ↓
Loan Decision Synthesis
    ↓
Decision + Explanation
```

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Anthropic API key

### Installation

1. **Clone and setup environment:**
```bash
cd /home/ubuntu/Desktop/Loan.AI
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Configure environment:**
```bash
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

4. **Initialize database:**
```bash
python -c "import asyncio; from app.db.database import init_db; asyncio.run(init_db())"
```

### Running the System

#### Option 1: FastAPI Only (Backend Testing)
```bash
python -m uvicorn app.main_api:app --reload --host 0.0.0.0 --port 8000
```

Visit: http://localhost:8000/docs (Swagger UI)

#### Option 2: Full Stack (FastAPI + Streamlit)

Terminal 1 - Start API Server:
```bash
python -m uvicorn app.main_api:app --reload --host 0.0.0.0 --port 8000
```

Terminal 2 - Start Streamlit UI:
```bash
streamlit run app/ui/streamlit_app.py
```

Visit: http://localhost:8501

## 📊 API Endpoints

### Application Management

**Submit Application:**
```bash
POST /api/v1/applications/submit
Content-Type: application/json

{
  "applicant_id": "APP-001",
  "profile": {
    "age": 35,
    "income": 75000,
    "employment_type": "full_time",
    "employment_years": 5
  },
  "loan_details": {
    "loan_amount": 200000,
    "tenure_months": 60
  },
  "financial_metrics": {
    "credit_score": 720,
    "existing_liabilities": 50000
  },
  "location": "US"
}
```

**Evaluate Application:**
```bash
POST /api/v1/applications/{application_id}/evaluate
```

**Get Application Details:**
```bash
GET /api/v1/applications/{application_id}
```

**List Applications:**
```bash
GET /api/v1/applications?status=completed&skip=0&limit=20
```

**Get Audit Trail:**
```bash
GET /api/v1/applications/{application_id}/audit-trail
```

## 🤖 Agent Responsibilities

### Applicant Profile Agent
- Validates applicant demographics
- Assesses income stability (0-100)
- Evaluates employment risk (low/medium/high)
- Identifies profile completeness issues
- Returns: `ApplicantProfileResult`

### Financial Risk Agent
- Calculates debt-to-income ratio
- Categorizes credit score risk
- Assesses loan amount feasibility
- Detects financial anomalies
- Provides comprehensive risk score (0-100)
- Returns: `RiskAssessmentResult`

### Compliance Agent
- Checks age and eligibility requirements
- Validates loan amount compliance
- Flags regulatory concerns
- Performs fraud detection
- Returns: `ComplianceCheckResult`

### Loan Decision Agent
- Synthesizes all agent outputs
- Determines: Approved / Rejected / Manual Review
- Provides confidence score (0-1)
- Generates explainable reasoning
- Returns: `LoanDecisionResult`

## 📝 Decision Criteria

### Approval Factors
- ✅ No compliance violations
- ✅ Financial risk score < 70
- ✅ Income stability > 60
- ✅ Employment risk: Low or Medium
- ✅ DTI ratio < 0.50
- ✅ Credit score ≥ 670

### Manual Review Triggers
- ⚠️ Confidence score < 60%
- ⚠️ Anomalies detected
- ⚠️ Edge case combinations

### Automatic Rejection
- 🔴 Compliance violations
- 🔴 Financial risk score > 85
- 🔴 DTI ratio > 1.0

## 💾 Database Models

### LoanApplicationORM
- Stores complete application data
- Tracks decision results
- Maintains workflow logs
- Records timestamps and statuses

### AuditLog
- Records all agent decisions
- Tracks workflow stages
- Provides audit trail for compliance

### MCPServerStatus
- Monitors MCP server health
- Tracks availability and errors

## 🔧 Configuration

Edit `.env` to customize:

```env
ANTHROPIC_API_KEY=your_key_here
ANTHROPIC_MODEL=claude-3-5-sonnet-20241022

# Thresholds
MANUAL_REVIEW_THRESHOLD=0.60
ENABLE_COMPLIANCE_CHECKS=true
ENABLE_FRAUD_DETECTION=true

# Server ports
FASTAPI_PORT=8000
STREAMLIT_SERVER_PORT=8501
```

## 📊 Example Workflow

1. **User submits application** via Streamlit UI
2. **FastAPI validates** and stores application
3. **Orchestrator triggers** LangGraph workflow
4. **Applicant Profile Agent**:
   - Analyzes age, employment, income
   - Returns income stability score
5. **Financial Risk Agent**:
   - Calculates DTI, credit risk, loan feasibility
   - Detects anomalies
   - Returns risk score
6. **Compliance Agent**:
   - Checks regulatory requirements
   - Flags violations
   - Returns compliance status
7. **Loan Decision Agent**:
   - Synthesizes all outputs
   - Determines final decision
   - Generates explanation
8. **Decision returned** to user with:
   - ✅ Decision (Approved/Rejected/Manual Review)
   - 📊 Confidence score
   - ⚠️ Risk factors
   - 📝 Detailed explanation

## 🧪 Testing

Run tests:
```bash
pytest tests/ -v
```

Test a full workflow:
```bash
python scripts/test_workflow.py
```

## 🔒 Security Features

- Input validation using Pydantic models
- SQL injection prevention via SQLAlchemy
- XSS protection in Streamlit
- Audit trail for all decisions
- Compliance checking for regulations

## 📈 Performance Considerations

- **Async/Await**: Non-blocking API calls
- **Database Indexing**: Fast queries on applicant_id, timestamp
- **Caching**: Compliance check results
- **Scalability**: Stateless agents for horizontal scaling

## 🛠️ Troubleshooting

**Database locked error:**
```bash
rm -f loan_ai.db  # Start fresh
```

**API connection errors:**
```bash
# Ensure FastAPI is running
python -m uvicorn app.main_api:app --reload
```

**Streamlit connection refused:**
```bash
# Ensure API_BASE_URL in streamlit_app.py matches your FastAPI host
# Default: http://localhost:8000
```

**Anthropic API errors:**
- Verify `ANTHROPIC_API_KEY` is set correctly
- Check API key permissions
- Verify model name is correct

## 📚 Project Structure

```
Loan.AI/
├── app/
│   ├── core/              # Config, models, constants
│   ├── db/                # Database models and session
│   ├── agents/            # Domain-specific agents
│   ├── orchestration/     # LangGraph workflow
│   ├── api/               # FastAPI routes
│   ├── ui/                # Streamlit frontend
│   ├── utils/             # Helper functions
│   └── main_api.py        # FastAPI app entry
├── tests/                 # Unit and integration tests
├── requirements.txt       # Dependencies
├── .env.example          # Environment template
└── README.md             # This file
```

## 🎓 Educational Value

This implementation demonstrates:
- ✅ Multi-agent orchestration patterns
- ✅ LangGraph workflow management
- ✅ Claude API integration
- ✅ FastAPI microservices
- ✅ Async Python development
- ✅ Database design for AI systems
- ✅ Explainable AI principles
- ✅ Agentic AI architecture

## 📄 License

Project created for educational and evaluation purposes.

## 🤝 Support

For issues or questions, refer to:
- API Documentation: http://localhost:8000/docs
- Streamlit Logs: Check terminal output
- Database Logs: Check `logs/` directory

---

**Created with Claude Code** 🚀
