"""EduBridge AI FastAPI application entrypoint."""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .data.seed import seed_all_catalogs, seed_demo_student
from .database import SessionLocal, engine
from .migrations import run_safe_migrations
from .routers import (
    admin_analytics,
    admin_auth,
    admin_career,
    admin_datasets,
    admin_students,
    analytics,
    auth_profile,
    career,
    games,
    jobs,
    learning,
    roles,
    resumes,
)


def init_application_db() -> None:
    """Safely migrate schema and seed catalogs + demo student without dropping existing data."""
    run_safe_migrations(engine)
    db = SessionLocal()
    try:
        seed_all_catalogs(db)
        seed_demo_student(db)
    finally:
        db.close()


init_application_db()


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="AI-Powered Personalized Learning, Competency Development and Career Intelligence Platform",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS if settings.CORS_ORIGINS else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check():
    return {"status": "ok", "service": settings.PROJECT_NAME, "version": settings.VERSION}


app.include_router(auth_profile.router)
app.include_router(learning.router)
app.include_router(games.router)
app.include_router(resumes.router)
app.include_router(career.router)
app.include_router(jobs.router)
app.include_router(roles.router)
app.include_router(analytics.router)
app.include_router(admin_auth.router)
app.include_router(admin_students.router)
app.include_router(admin_datasets.router)
app.include_router(admin_career.router)
app.include_router(admin_analytics.router)
