import subprocess
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.logging import logger
from app.routers.auth_router import router as auth_router
from app.routers.admin_router import router as admin_router
from app.routers.cycle_router import router as cycle_router
from app.routers.appraisal_router import router as appraisal_router
from app.routers.dashboard_router import router as dashboard_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Run migrations on startup, log shutdown."""
    logger.info("Starting Appraisal Management System backend...")
    run_migrations()
    logger.info("Backend ready - accepting requests")
    yield
    logger.info("Shutting down backend...")


def run_migrations():
    """Apply Alembic migrations to head."""
    logger.info("Running database migrations...")
    result = subprocess.run(
        ["alembic", "upgrade", "head"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        logger.error("Migration failed: %s", result.stderr)
        raise RuntimeError(f"Database migration failed: {result.stderr}")
    logger.info("Database migrations complete")


app = FastAPI(
    title="Appraisal Management System",
    version="0.1.0",
    description="Backend API for managing company appraisals",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(cycle_router)
app.include_router(appraisal_router)
app.include_router(dashboard_router)


@app.get("/health")
async def health_check():
    """Liveness probe."""
    return {"status": "healthy"}
