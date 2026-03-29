

"""
VoiceTrace Backend — FastAPI Application.

Serves as the brain connecting the React frontend to PostgreSQL database
and Groq AI services (Whisper STT + LLaMA 3.1 NLP).
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import create_tables
from .routers import users, transactions, dashboard, inventory, insights, ledger

app = FastAPI(
    title="VoiceTrace API",
    description="Voice-powered business management for street vendors",
    version="1.0.0",
)

# CORS — allow React dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers under /api/v1
app.include_router(users.router, prefix="/api/v1")
app.include_router(transactions.router, prefix="/api/v1")
app.include_router(dashboard.router, prefix="/api/v1")
app.include_router(inventory.router, prefix="/api/v1")
app.include_router(insights.router, prefix="/api/v1")
app.include_router(ledger.router, prefix="/api/v1")


@app.on_event("startup")
def on_startup():
    """Create database tables on startup."""
    create_tables()


@app.get("/")
def root():
    return {"app": "VoiceTrace", "version": "1.0.0", "status": "running"}


@app.get("/health")
def health():
    return {"status": "healthy"}
