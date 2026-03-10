from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routers import audit, dashboard, list
from contextlib import asynccontextmanager
from backend.db import create_db_and_tables, engine, SessionLocalSync
from backend.services.audit import model as absa_model
from sqlalchemy import text
import redis
import os

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🚀 BOOTING: Creating Database Tables...")
    await create_db_and_tables()
    yield
    await engine.dispose()

app = FastAPI(lifespan=lifespan)

# --- 1. CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("ALLOWED_ORIGINS", "*").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- 2. ROUTERS ---
app.include_router(audit.router)
app.include_router(list.router)
app.include_router(dashboard.router)

# --- 3. ROOT ---
@app.get("/")
async def root():
    return {
        "status": "online",
        "service": "Marketing Backend"
    }

# --- 4. HEALTH CHECK ---
@app.get("/health")
async def health_check():
    status = {
        "app":      "ok",
        "database": "unknown",
        "redis":    "unknown",
        "ml_model": "unknown",
    }

    # Check Database
    try:
        with SessionLocalSync() as db:
            db.execute(text("SELECT 1"))
        status["database"] = "ok"
    except Exception as e:
        status["database"] = f"error: {str(e)}"

    # Check Redis
    try:
        r = redis.from_url(
            os.getenv("REDIS_URL", "redis://localhost:6379")
        )
        r.ping()
        status["redis"] = "ok"
    except Exception as e:
        status["redis"] = f"error: {str(e)}"

    # Check ML Model
    try:
        status["ml_model"] = "ok" if absa_model is not None else "not loaded"
    except Exception as e:
        status["ml_model"] = f"error: {str(e)}"

    # Overall
    all_ok = all(v == "ok" for v in status.values())
    status["status"] = "healthy" if all_ok else "degraded"

    return status
