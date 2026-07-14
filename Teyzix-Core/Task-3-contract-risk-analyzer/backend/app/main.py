import os
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app import models  # noqa: F401 - ensures models are registered before create_all

# Configure logging to write to both console and a log file
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("logs/app.log", encoding="utf-8")
    ]
)
from app.routers import auth_router, documents_router, admin_router

# Create tables if they don't exist yet (fine for dev; use Alembic migrations for production)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI-Powered Contract & Legal Document Risk Analyzer",
    description="Upload contracts, get AI-driven risk analysis, compliance scoring, and RAG-based Q&A.",
    version="1.0.0",
)

# Allow the Vite dev server (default port 5173) to call the API during development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(documents_router.router)
app.include_router(admin_router.router)


@app.get("/")
def root():
    return {"status": "ok", "service": "contract-analyzer-api"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
