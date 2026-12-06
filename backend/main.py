from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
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
    version="1.0.0",
    description="Domain-agnostic AI Lead Qualification & Automation Engine",
    lifespan=lifespan,
)

app.include_router(leads_router)


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def dashboard() -> str:
    html_path = Path(__file__).resolve().parent.parent / "frontend" / "index.html"
    return html_path.read_text(encoding="utf-8")


@app.get("/health", tags=["System"])
async def health_check() -> dict:
    return {
        "status": "healthy",
        "app_name": settings.app_name,
        "environment": settings.app_env,
        "business_profile": settings.business_profile,
    }
