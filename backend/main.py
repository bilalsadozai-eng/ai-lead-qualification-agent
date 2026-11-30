from fastapi import FastAPI
from backend.config import settings
from backend.routes.leads import router as leads_router

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Domain-agnostic AI Lead Qualification & Automation Engine"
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
