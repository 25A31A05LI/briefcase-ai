"""
BriefCase AI — FastAPI application entry point.

Run with: uvicorn app.main:app --reload
Docs at: http://127.0.0.1:8000/docs
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.db.base import init_db

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(name)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup/shutdown logic — initialize DB on startup."""
    logger.info("🚀 BriefCase AI starting...")
    try:
        await init_db()
        logger.info("✅ Database initialized")
    except Exception as exc:
        logger.warning("⚠️  Database init failed (offline?): %s", exc)
    yield
    logger.info("👋 BriefCase AI shutting down")


app = FastAPI(
    title="BriefCase AI",
    description="Multi-Agent Criminal Case File Intelligence",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — allow frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Lock this down in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(router)
from fastapi.staticfiles import StaticFiles

app.mount("/ui", StaticFiles(directory="frontend", html=True), name="ui")