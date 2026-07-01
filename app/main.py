# app/main.py
import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.api import health, chat
from app.utils.logger import logger
from app.utils.config import Config

# Create FastAPI app
app = FastAPI(
    title="SHL Assessment Recommender",
    description="Conversational AI agent for SHL assessment recommendations",
    version="1.0.0"
)

# Check if static directory exists
static_dir = "app/static"
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")
    logger.info(f"Static directory mounted: {static_dir}")
else:
    logger.warning(f"Static directory not found: {static_dir}")

# Include routers
app.include_router(health.router, tags=["Health"])
app.include_router(chat.router, tags=["Chat"])

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    logger.info("SHL Assessment Recommender starting...")
    logger.info(f"Using Gemini model: {Config.GEMINI_MODEL}")
    logger.info(f"Using catalog: {Config.ASSESSMENTS_DATA_PATH}")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("SHL Assessment Recommender shutting down...")

@app.get("/")
async def root():
    """Serve the main UI"""
    index_path = "app/static/index.html"
    if os.path.exists(index_path):
        return FileResponse(index_path)
    else:
        logger.warning(f"index.html not found at: {index_path}")
        return {
            "error": "index.html not found",
            "message": "Please check that app/static/index.html exists",
            "status": "error"
        }

@app.get("/health")
async def health_check():
    """Health check endpoint for deployment"""
    return {"status": "ok", "service": "SHL Assessment Recommender"}

@app.get("/api/status")
async def api_status():
    """API status endpoint for deployment monitoring"""
    return {
        "status": "running",
        "service": "SHL Assessment Recommender",
        "model": Config.GEMINI_MODEL,
        "catalog_loaded": os.path.exists(Config.ASSESSMENTS_DATA_PATH)
    }

# For local development only
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )