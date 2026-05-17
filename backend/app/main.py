# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# FastAPI application entry point for Plex Retention Manager.
# Registers all routers, middleware, lifespan hooks, and static file serving.
# Does not contain business logic — delegates everything to routers and services.

import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from backend.app.api.routes import auth, exclusions, health, libraries, quarantine, runs, settings
from backend.app.config import settings as app_settings
from backend.app.db.session import init_db
from backend.app.logging import configure_logging
from backend.app.workers.scheduler import start_scheduler, stop_scheduler, sync_library_schedules

configure_logging()
logger = logging.getLogger(__name__)

FRONTEND_DIST = Path(__file__).parent.parent.parent / "frontend" / "dist"


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Plex Retention Manager starting up")
    await init_db()
    start_scheduler()
    await sync_library_schedules()
    yield
    stop_scheduler()
    logger.info("Plex Retention Manager shut down")


app = FastAPI(
    title="Plex Retention Manager",
    version="0.1.0",
    docs_url="/api/docs" if app_settings.is_development else None,
    redoc_url=None,
    lifespan=lifespan,
)

# Allow the Vite dev server to call the API during local development
if app_settings.is_development:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.error("Unhandled exception on %s: %s", request.url, exc, exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"error": {"code": "internal_error", "message": "An unexpected error occurred."}},
    )


# ── API routers ────────────────────────────────────────────────────────────────
app.include_router(health.router)
app.include_router(auth.router)
app.include_router(settings.router)
app.include_router(libraries.router)
app.include_router(runs.router)
app.include_router(quarantine.router)
app.include_router(exclusions.router)

# ── Frontend static files ──────────────────────────────────────────────────────
# In production the React build is copied into the image and served here.
if FRONTEND_DIST.exists():
    app.mount("/assets", StaticFiles(directory=str(FRONTEND_DIST / "assets")), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    async def serve_spa(full_path: str) -> FileResponse:
        # API routes are matched above; this catches everything else for the SPA
        index = FRONTEND_DIST / "index.html"
        return FileResponse(str(index))
