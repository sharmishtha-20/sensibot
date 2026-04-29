"""
main.py — FastAPI application entry point.

This is where the app is created, routers are registered,
startup/shutdown events are handled, and CORS is configured.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from config import get_settings
from database import connect_db, close_db
from routers import auth, chat, assessment, admin

settings = get_settings()


# ─── Lifespan (startup + shutdown) ─────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Runs connect_db on startup, close_db on shutdown."""
    await connect_db()
    yield
    await close_db()


# ─── App creation ──────────────────────────────────────────────────────────────
app = FastAPI(
    title=settings.app_name,
    description="AI-powered mental health assessment API",
    version="1.0.0",
    lifespan=lifespan,
)

# ─── CORS Middleware ───────────────────────────────────────────────────────────
# Allows the React frontend (different port/domain) to call this API
origins = [origin.strip() for origin in settings.allowed_origins.split(",")]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Register Routers ──────────────────────────────────────────────────────────
app.include_router(auth.router,       prefix="/auth",       tags=["Authentication"])
app.include_router(chat.router,       prefix="/chat",       tags=["Chatbot"])
app.include_router(assessment.router, prefix="/assessment", tags=["Assessment"])
app.include_router(admin.router,      prefix="/admin",      tags=["Admin"])


# ─── Health check ─────────────────────────────────────────────────────────────
@app.get("/", tags=["Health"])
async def root():
    return {"status": "ok", "message": "Sensibot API is running 🧠"}


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "healthy", "version": "1.0.0"}
