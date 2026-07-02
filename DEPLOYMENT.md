# 🚀 Deployment Guide - Loan AI

## Local Development Setup

### Prerequisites
- Python 3.9+
- pip package manager
- Virtual environment tool (venv)
- Text editor or IDE

### Step 1: Clone and Setup Virtual Environment

```bash
cd /home/ubuntu/Desktop/Loan.AI
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Step 2: Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 3: Configure Environment

```bash
cp .env.example .env
```

Edit `.env` and add your credentials:
```env
ANTHROPIC_API_KEY=sk-ant-xxxxx...  # Get from https://console.anthropic.com
ANTHROPIC_MODEL=claude-3-5-sonnet-20241022
FASTAPI_ENV=development
```

### Step 4: Initialize Database

```bash
python -c "import asyncio; from app.db.database import init_db; asyncio.run(init_db())"
```

## Running the Application

### Option A: FastAPI Only (Backend API)

```bash
python -m uvicorn app.main_api:app --reload --host 0.0.0.0 --port 8000
```

**Access:**
- API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Option B: Full Stack (API + UI)

**Terminal 1 - Start API:**
```bash
python -m uvicorn app.main_api:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Start Streamlit UI:**
```bash
streamlit run app/ui/streamlit_app.py
```

**Access:**
- Streamlit UI: http://localhost:8501
- API Docs: http://localhost:8000/docs

### Option C: Run with Main Script

```bash
python main.py
```

## Production Deployment

### Using Gunicorn (Production ASGI Server)

```bash
# Install Gunicorn
pip install gunicorn

# Run with multiple workers
gunicorn app.main_api:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Using Docker

**Dockerfile:**
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV PYTHONUNBUFFERED=1

CMD ["python", "-m", "uvicorn", "app.main_api:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Build and Run:**
```bash
docker build -t loan-ai:latest .
docker run -p 8000:8000 -e ANTHROPIC_API_KEY=your_key loan-ai:latest
```

### Using Docker Compose

**docker-compose.yml:**
```yaml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      ANTHROPIC_API_KEY: ${ANTHROPIC_API_KEY}
      FASTAPI_ENV: production
      DATABASE_URL: sqlite:///./loan_ai.db
    volumes:
      - ./data:/app/data

  ui:
    image: python:3.11-slim
    working_dir: /app
    command: streamlit run app/ui/streamlit_app.py
    ports:
      - "8501:8501"
    volumes:
      - .:/app
    environment:
      STREAMLIT_SERVER_PORT: 8501
    depends_on:
      - api
```

**Run:**
```bash
docker-compose up -d
```

## Database Configuration

### SQLite (Default - Development)

```env
DATABASE_URL=sqlite:///./loan_ai.db
```

**Pros:** No setup, good for dev
**Cons:** Not suitable for production, limited concurrency

### PostgreSQL (Production)

**Install PostgreSQL:**
```bash
# macOS
brew install postgresql

# Ubuntu
sudo apt-get install postgresql postgresql-contrib
```

**Configure:**
```env
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/loan_ai
```

**Connection String Format:**
```
postgresql+asyncpg://[user[:password]@][netloc][:port][/dbname]
```

**Create Database:**
```bash
createdb loan_ai
```

## Performance Tuning

### Database Optimization

1. **Enable Connection Pooling:**
```python
# In app/db/database.py
from sqlalchemy.pool import QueuePool

engine = create_async_engine(
    database_url,
    poolclass=QueuePool,
    pool_size=20,
    max_overflow=40
)
```

2. **Increase Indexes:**
```python
# Already configured in app/db/models.py
__table_args__ = (
    Index('idx_applicant_created', 'applicant_id', 'created_at'),
    Index('idx_status_created', 'status', 'created_at'),
    Index('idx_decision_created', 'final_decision', 'created_at'),
)
```

### API Optimization

1. **Enable Caching:**
```bash
pip install aioredis
```

2. **Add Rate Limiting:**
```bash
pip install slowapi
```

3. **Compression:**
```python
from fastapi.middleware.gzip import GZIPMiddleware
app.add_middleware(GZIPMiddleware, minimum_size=1000)
```

## Monitoring & Logging

### Structured Logging

Configure in `.env`:
```env
LOG_LEVEL=INFO
LOG_FILE=logs/loan_ai.log
```

### Log Aggregation

With ELK Stack:
```bash
pip install python-json-logger
```

### Metrics & Observability

**Prometheus integration:**
```bash
pip install prometheus-client
```

## Security Checklist

- [ ] Set strong database credentials
- [ ] Enable HTTPS in production
- [ ] Use environment variables for secrets (never hardcode)
- [ ] Enable CORS only for trusted origins
- [ ] Implement rate limiting
- [ ] Add authentication to API endpoints
- [ ] Enable API key validation
- [ ] Use connection pooling for databases
- [ ] Regular backups of database
- [ ] Monitor logs for suspicious activity

## Scaling Strategies

### Horizontal Scaling

**Load Balancer Configuration:**
```nginx
upstream loan_ai {
    server 127.0.0.1:8000;
    server 127.0.0.1:8001;
    server 127.0.0.1:8002;
}

server {
    listen 80;
    server_name api.loanai.com;

    location / {
        proxy_pass http://loan_ai;
        proxy_set_header Host $host;
    }
}
```

**Run Multiple Instances:**
```bash
# Terminal 1
python -m uvicorn app.main_api:app --port 8000
# Terminal 2
python -m uvicorn app.main_api:app --port 8001
# Terminal 3
python -m uvicorn app.main_api:app --port 8002
```

### Vertical Scaling

- Increase number of Gunicorn workers
- Use async database drivers
- Implement caching layers
- Optimize LLM prompt caching

## CI/CD Pipeline

### GitHub Actions Example

**.github/workflows/deploy.yml:**
```yaml
name: Deploy to Production

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: pip install -r requirements.txt
      
      - name: Run tests
        run: pytest tests/
      
      - name: Deploy to production
        run: |
          # Add your deployment commands here
          echo "Deploying to production..."
```

## Troubleshooting

### Port Already in Use

```bash
# Find process using port 8000
lsof -i :8000

# Kill process
kill -9 <PID>
```

### Database Connection Issues

```bash
# Check database connection
python -c "from app.db.database import engine; print('Connected!' if engine else 'Failed')"
```

### Memory Issues

```bash
# Monitor memory usage
ps aux | grep python

# Increase system limits if needed
ulimit -n 65536
```

### Anthropic API Errors

```bash
# Verify API key
echo $ANTHROPIC_API_KEY

# Test API connection
python -c "from anthropic import Anthropic; print('API OK')"
```

## Backup & Recovery

### Database Backup (SQLite)

```bash
cp loan_ai.db loan_ai.db.backup
```

### Database Backup (PostgreSQL)

```bash
pg_dump loan_ai > backup.sql
```

### Restore

```bash
psql loan_ai < backup.sql
```

## Health Checks

```bash
# Check API health
curl http://localhost:8000/health

# Check system status
curl http://localhost:8000/status

# Verify database
curl http://localhost:8000/api/v1/applications?limit=1
```

## Performance Benchmarks

### Expected Performance (Development)

- **API Response Time:** 200-500ms
- **Agent Execution Time:** 2-5 seconds (includes LLM calls)
- **Throughput:** 2-5 applications/minute (single instance)
- **Database:** SQLite suitable for ~100K records

### Production Targets

- **API Response Time:** <200ms
- **Agent Execution Time:** 3-8 seconds
- **Throughput:** 10-50 applications/minute (with 4 workers)
- **Database:** PostgreSQL for >1M records

## Maintenance

### Regular Tasks

1. **Weekly:** Check logs for errors
2. **Monthly:** Review database size and cleanup old records
3. **Quarterly:** Update dependencies
4. **Annually:** Security audit

### Backup Schedule

```bash
# Daily backup at 2 AM
0 2 * * * pg_dump loan_ai | gzip > /backups/loan_ai-$(date +%Y%m%d).sql.gz
```

---

For questions or issues during deployment, refer to the main README.md or ARCHITECTURE.md files.
