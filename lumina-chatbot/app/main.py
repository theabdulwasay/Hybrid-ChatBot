"""
Lumina — production FastAPI application entrypoint.

Run locally with:
    uvicorn app.main:app --reload

Or via the console script / Docker image described in the README.
"""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import SessionLocal, init_db
from app.engine_manager import refresh_index
from app.logger import get_logger
from app.rate_limit import RateLimitMiddleware
from app.routers import chat, health, knowledge
from app.seed import seed_knowledge_base

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting %s v%s (env=%s)", settings.APP_NAME, settings.APP_VERSION, settings.ENV)
    init_db()
    db = SessionLocal()
    try:
        seed_knowledge_base(db)
        refresh_index(db)
    finally:
        db.close()
    yield
    logger.info("Shutting down %s", settings.APP_NAME)


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "A production-grade hybrid chatbot combining rule-based intent matching "
        "with TF-IDF retrieval-based search over a persisted knowledge base."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(RateLimitMiddleware)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Internal server error."})


app.include_router(health.router)
app.include_router(chat.router)
app.include_router(knowledge.router)

# Serve the simple web chat UI at /
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
