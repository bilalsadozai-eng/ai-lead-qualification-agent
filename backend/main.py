from contextlib import asynccontextmanager
from fastapi import FastAPI
from backend.config import settings
from backend.routes.leads import router as leads_router
from database.session import Base, engine
import database.models  # noqa: F401


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=settings.app_name,
    version="0.2.0",
    description="Domain-agnostic AI Lead Qualification & Automation Engine",
    lifespan=lifespan,
)

app.include_router(leads_router)


@app.get("/health", tags=["System"])
async def health_check() -> dict:
    return {
        "status": "healthy",
        "app_name": settings.app_name,
        "environment": settings.app_env,
        "business_profile": settings.business_profile,
    }
