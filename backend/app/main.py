import os
import logging
from pathlib import Path
from contextlib import asynccontextmanager
from dotenv import load_dotenv

# Load backend/.env on application startup
_env_file = Path(__file__).resolve().parents[1] / ".env"
if _env_file.exists():
    load_dotenv(dotenv_path=_env_file)

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from .routers import auth, complaints, admin, officers, ai, help
from .data.demo_data import ensure_mongo_initialized
from .db.mysql import init_mysql_schema_and_seed, check_mysql_health
from .db.mongodb import check_mongodb_health

logger = logging.getLogger("civicresolve.main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize MongoDB grievances store and seed initial complaints if empty
    try:
        ensure_mongo_initialized()
    except Exception as exc:
        logger.warning("MongoDB startup initialization failed: %s", exc)

    # Initialize MySQL users schema and seed Admin, Officers, and sample Citizen
    try:
        init_mysql_schema_and_seed()
    except Exception as exc:
        logger.warning(
            "MySQL startup initialization skipped/failed (%s). "
            "Set MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DATABASE in backend/.env.",
            exc,
        )
    yield


app = FastAPI(
    title="Smart Grievance Management System",
    description="AI-Powered civic grievance management with MySQL authentication and MongoDB issue tracking",
    version="2.0.0",
    lifespan=lifespan,
)

# Configure CORS with explicit allowed origins from environment (never '*' with credentials)
_raw_origins = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
_allowed_origins = [o.strip() for o in _raw_origins.split(",") if o.strip() and o.strip() != "*"]
if not _allowed_origins:
    _allowed_origins = ["http://localhost:5173", "http://127.0.0.1:5173","https://civicresolve-pi.vercel.app"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=_allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Cache-Control", "Pragma"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})

app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(complaints.router, prefix="/api/complaints", tags=["Complaints"])
app.include_router(admin.router, prefix="/api/admin", tags=["Admin"])
app.include_router(officers.router, prefix="/api/officers", tags=["Officers"])
app.include_router(ai.router, prefix="/api/ai", tags=["AI Routing"])
app.include_router(help.router, prefix="/api/help", tags=["Help Centre"])


@app.get("/api/departments")
def get_public_departments():
    from app.data.demo_data import get_departments
    return get_departments()


@app.get("/api/health")
def health_check():
    return {
        "api": "running",
        "mysql": check_mysql_health(),
        "mongodb": check_mongodb_health(),
    }


@app.get("/")
def read_root():
    return {"message": "Smart Grievance Management API is running."}
