
import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from backend.app.api.v1.endpoints import (
    health,
    analyze,
    auth,
    investigations
)

logger = logging.getLogger(__name__)

app = FastAPI(
    title="INTRUST API",
    description="Job and recruitment scam investigation API",
    version="1.0.0"
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(
        "Unhandled API exception: %s",
        type(exc).__name__
    )

    return JSONResponse(
        status_code=500,
        content={
            "detail": "An internal server error occurred."
        }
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
