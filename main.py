"""Main entry point - imports from app.main_api for backward compatibility"""
from app.main_api import app

# This module maintains the original main.py interface
# The actual FastAPI app is in app.main_api.py

if __name__ == "__main__":
    import uvicorn
    from app.core.config import settings

    uvicorn.run(
        app,
        host=settings.fastapi_host,
        port=settings.fastapi_port,
        reload=settings.fastapi_env == "development"
    )