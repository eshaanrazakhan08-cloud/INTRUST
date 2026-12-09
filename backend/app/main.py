
from fastapi import FastAPI

from backend.app.api.v1.endpoints import (
    health,
    analyze,
    auth,
    investigations
)

app = FastAPI(
    title="INTRUST API",
    description="Job and recruitment scam investigation API",
    version="1.0.0"
)

app.include_router(
    health.router,
    prefix="/api/v1",
    tags=["Health"]
)

app.include_router(
    analyze.router,
    prefix="/api/v1",
    tags=["Analysis"]
)

app.include_router(
    auth.router,
    prefix="/api/v1",
    tags=["Authentication"]
)

app.include_router(
    investigations.router,
    prefix="/api/v1",
    tags=["Investigations"]
)
