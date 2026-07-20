"""
main.py — FastAPI application factory and entry point.

Run with:
  uvicorn main:app --reload --port 8000
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.routes import chat_router, work_orders_router
from app.data.store import get_store

# ── Validate settings at startup (raises if GROQ_API_KEY is missing) ───────
settings = get_settings()

# ── Eagerly load the data store so bad JSON fails fast ──────────────────────
_store = get_store()

app = FastAPI(
    title="Field-Service Assistant API",
    version="1.0.0",
    description="AI-powered chat agent for UnfoldXR field technicians.",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── CORS — allow Vite dev server ─────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Global exception handler ─────────────────────────────────────────────────
import traceback

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    traceback.print_exc()
    return JSONResponse(
        status_code=500,
        content={"detail": f"Unexpected server error: {str(exc)}"},
    )

# ── Routes ────────────────────────────────────────────────────────────────────
app.include_router(chat_router)
app.include_router(work_orders_router)


@app.get("/health", tags=["Health"])
async def health():
    return {
        "status": "ok",
        "model": settings.groq_model,
        "current_user": _store.current_user.model_dump(),
    }


@app.get("/me", tags=["Auth"])
async def me():
    """Return the currently logged-in technician."""
    return _store.current_user.model_dump()
