from __future__ import annotations

from fastapi import APIRouter, Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from framevault import __version__
from framevault.core.config import get_settings
from framevault.core.errors import AppError, install_error_handlers
from framevault.core.logging import configure_logging
from framevault.core.request_context import RequestIdMiddleware
from framevault.db import get_db
from framevault.ai.router import router as ai_router
from framevault.identity.router import router as auth_router
from framevault.ingestion.router import router as files_router
from framevault.jobs.router import router as jobs_router
from framevault.projects.router import router as projects_router


def create_app() -> FastAPI:
    settings = get_settings()  # fails fast on invalid configuration
    configure_logging()

    app = FastAPI(title="FrameVault API", version=__version__,
                  openapi_url="/api/v1/openapi.json", docs_url="/api/v1/docs", redoc_url=None)
    app.add_middleware(CORSMiddleware, allow_origins=settings.allowed_origins, allow_credentials=True,
                       allow_methods=["GET", "POST", "PATCH", "DELETE"],
                       allow_headers=["Content-Type", "X-CSRF-Token", "X-Request-ID", "X-Workspace-ID",
                                      "Idempotency-Key"],
                       expose_headers=["X-Request-ID"])
    app.add_middleware(RequestIdMiddleware)
    install_error_handlers(app)

    @app.get("/healthz", tags=["ops"])
    def healthz():
        return {"status": "ok"}

    @app.get("/readyz", tags=["ops"])
    def readyz(db: Session = Depends(get_db)):
        try:
            db.execute(text("SELECT 1"))
        except Exception:
            raise AppError(503, "not_ready", "Database unavailable") from None
        return {"status": "ready"}

    api = APIRouter(prefix="/api/v1")
    api.include_router(auth_router)
    api.include_router(projects_router)
    api.include_router(files_router)
    api.include_router(jobs_router)
    api.include_router(ai_router)
    app.include_router(api)
    return app
