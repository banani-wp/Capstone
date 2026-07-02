# ⚡ Quick Start - Loan AI (5 minutes)

## Step 1: Setup Python Environment (1 min)a3w

```bash
cd /home/ubuntu/Desktop/Loan.AI

# Create virtual environment
python -m venv venv

# Activate it
source venv/bin/activate
# On Windows: venv\Scripts\activate
```

## Step 2: Install Dependencies (2 min)

```bash
pip install -r requirements.txt
```

## Step 3: Configure API Key (1 min)

```bash
# Copy template
cp .env.example .env

# Edit .env file and add your Anthropic API key
# Replace: ANTHROPIC_API_KEY=your_api_key_here
```

Get API key: https://console.anthropic.com

## Step 4: Choose Your Path

### Option A: Run API Only (Testing)

```bash
python -m uvicorn app.main_api:app --reload --port 8000
```

Then visit:
- **API Docs:** http://localhost:8000/docs
- **Swagger UI:** http://localhost:8000/redoc

### Option B: Run Full Stack (Recommended)

**Terminal 1 - Start API:**
```bash
python -m uvicorn app.main_api:app --reload --port 8000
```

**Terminal 2 - Start UI:**
```bash
streamlit run app/ui/streamlit_app.py
```

Then visit:
- **Streamlit UI:** http://localhost:8501
- **API Docs:** http://localhost:8000/docs

---

## 🚀 What's Running?

| Component | Port | Purpose |
|-----------|------|---------|
| FastAPI | 8000 | REST API |
| Streamlit | 8501 | Web UI |

---

## 📝 Test the System

### Via Streamlit UI (Easiest)

1. Go to http://localhost:8501
2. Click "📝 Submit Application"
3. Fill in the form:
   - Age: 35
   - Income: $75,000
   - Employment: full_time
   - Credit Score: 720
   - Loan Amount: $200,000
4. Click "Submit Application"
5. Save the Application ID
6. Go to "📊 Check Status"
7. Paste the Application ID
8. Click "🔍 Check Status"
9. Click "🚀 Evaluate Application"
10. Wait for decision (5-10 seconds)

### Via Python Script

```bash
python test_workflow.py
```

This runs 3 test scenarios and prints results.

### Via API (curl)

```bash
# Submit application
curl -X POST "http://localhost:8000/api/v1/applications/submit" \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_id": "TEST-001",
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
  }'

# Note the application_id from response
# Then evaluate it
curl -X POST "http://localhost:8000/api/v1/applications/{application_id}/evaluate"

# Get results
curl -X GET "http://localhost:8000/api/v1/applications/{application_id}"
```

---

## 📊 Expected Output

After evaluation, you'll see:

```
Decision: Approved
Confidence: 85%
Risk Score: 25/100

Key Factors:
- Strong income stability
- Excellent credit profile
- Healthy debt-to-income ratio
```

---

## 🔍 Troubleshooting

### API won't start
```bash
# Check if port 8000 is in use
lsof -i :8000

# Use different port
python -m uvicorn app.main_api:app --port 8001
```

### Streamlit won't start
```bash
# Make sure API is running first
# Try running with specific host
streamlit run app/ui/streamlit_app.py --server.address 0.0.0.0
```

### "API Key error"
```bash
# Verify API key is set
echo $ANTHROPIC_API_KEY

# Make sure .env file is in project root
ls -la .env

# Restart the servers after updating .env
```

### Database error
```bash
# Delete old database and start fresh
rm -f loan_ai.db

# Restart API server
```

---

## 📚 Documentation

- **README.md** - Full documentation
- **ARCHITECTURE.md** - System design details
- **DEPLOYMENT.md** - Production deployment guide
- **API Docs** - At http://localhost:8000/docs

---

## 🎯 Next Steps

1. **Try different scenarios:**
   - High income, perfect credit (easy approval)
   - Low income, low credit (likely rejection)
   - Edge cases (manual review)

2. **Check dashboard:**
   - Go to "💼 Dashboard" tab in Streamlit
   - See application statistics

3. **Review API:**
   - Go to http://localhost:8000/docs
   - Try different endpoints
   - See full API documentation

4. **Deploy:**
   - Follow DEPLOYMENT.md for production setup
   - Configure PostgreSQL for scale
   - Set up Docker if needed

---

## 💡 Pro Tips

1. **Keep API running** - Open dedicated terminal for API
2. **Check logs** - Terminal output shows detailed logs
3. **Use test script** - `python test_workflow.py` for quick testing
4. **Clear history** - UI has browser cache, try incognito mode if stuck
5. **Multiple instances** - Can run multiple API instances on different ports

---

## ✨ That's It!

You now have a fully functional **Agentic AI Loan Approval System** running locally.

Happy testing! 🚀

