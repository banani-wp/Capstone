"""Main FastAPI application entry point"""

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
from datetime import datetime

from app.core.config import settings
from app.db.database import init_db, close_db
from app.api.routes import applications

# Configure logging
logging.basicConfig(
    level=settings.log_level,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    # Startup
    logger.info("Starting Loan AI application...")
    await init_db()
    logger.info("Database initialized")

    yield

    # Shutdown
    logger.info("Shutting down...")
    await close_db()
    logger.info("Application stopped")


# Create FastAPI application
app = FastAPI(
    title="Loan AI - Agentic Loan Approval System",
    description="Multi-agent AI system for intelligent loan approval decisions",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "Loan AI API",
        "version": "1.0.0"
    }


# Status endpoint
@app.get("/status")
async def status():
    """System status endpoint"""
    return {
        "status": "operational",
        "environment": settings.fastapi_env,
        "model": settings.anthropic_model,
        "timestamp": datetime.utcnow().isoformat()
    }


# Include routers
app.include_router(applications.router)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Loan AI - Agentic Intelligent Loan Approval System",
        "endpoints": {
            "health": "/health",
            "status": "/status",
            "applications": "/api/v1/applications",
            "docs": "/docs"
        }
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main_api:app",
        host=settings.fastapi_host,
        port=settings.fastapi_port,
        reload=settings.fastapi_env == "development"
    )
