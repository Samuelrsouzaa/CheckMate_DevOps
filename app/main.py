import logging
import time
import uuid

from fastapi import Depends, FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api import auth, checklists, dashboard, tags, tasks
from app.core.config import settings
from app.core.logging_config import setup_logging
from app.db.database import get_db

setup_logging(settings.LOG_LEVEL)
logger = logging.getLogger("checkmate.api")
APP_START_TIME = time.monotonic()

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="API REST para gestão de checklists, tarefas e produtividade (CheckMate).",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Attach a correlation ID to each HTTP request and log structured outcome data."""
    request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
    start = time.perf_counter()

    try:
        response = await call_next(request)
    except Exception:
        duration_ms = round((time.perf_counter() - start) * 1000, 2)
        logger.exception(
            "Unhandled exception while processing HTTP request",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "duration_ms": duration_ms,
            },
        )
        raise

    duration_ms = round((time.perf_counter() - start) * 1000, 2)
    response.headers["X-Request-ID"] = request_id

    if response.status_code >= 500:
        log_level = logging.ERROR
    elif response.status_code >= 400:
        log_level = logging.WARNING
    else:
        log_level = logging.INFO

    logger.log(
        log_level,
        "HTTP request processed",
        extra={
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "status_code": response.status_code,
            "duration_ms": duration_ms,
        },
    )
    return response


app.include_router(auth.router, prefix="/api")
app.include_router(checklists.router, prefix="/api")
app.include_router(tasks.router, prefix="/api")
app.include_router(tags.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api")


@app.get("/", tags=["observability"])
def root():
    """Return basic API metadata and documentation links."""
    return {
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "message": "Welcome to CheckMate API. Visit /docs for Swagger UI.",
    }


@app.get("/health", tags=["observability"])
def health_check(db: Session = Depends(get_db)):
    """Verify API readiness and database connectivity."""
    uptime_seconds = round(time.monotonic() - APP_START_TIME, 2)
    try:
        db.execute(text("SELECT 1"))
    except Exception as exc:
        logger.error(
            "Healthcheck database connectivity check failed",
            extra={"error": str(exc)},
        )
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "degraded",
                "service": settings.PROJECT_NAME,
                "version": settings.VERSION,
                "environment": settings.APP_ENV,
                "database": "unreachable",
                "uptime_seconds": uptime_seconds,
            },
        )

    return {
        "status": "ok",
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "environment": settings.APP_ENV,
        "database": "connected",
        "uptime_seconds": uptime_seconds,
    }
