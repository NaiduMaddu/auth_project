"""
FlyRank Internship - Backend Track - W2 - A4
Auth: Login & protect (Python / FastAPI lane)

Run with:  uvicorn app.main:app --reload --port 8000
Docs at:   http://localhost:8000/docs
"""
from fastapi import FastAPI

from app.config import PORT  # noqa: F401 (imported to fail fast if .env is missing)
from app.routes_auth import router as auth_router
from app.routes_public import router as public_router
from app.routes_protected import router as protected_router

app = FastAPI(
    title="FlyRank Auth API",
    description="Supabase-backed auth: signup, login, logout, and protected routes.",
    version="1.0.0",
)

app.include_router(auth_router)
app.include_router(public_router)
app.include_router(protected_router)


@app.get("/")
def root():
    return {"status": "Server running and connected to Supabase"}
