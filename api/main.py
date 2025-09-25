"""FastAPI entry-point for the GardenPost demo service."""

from fastapi import FastAPI

from .routers import generate, plan, publish

app = FastAPI(
    title="GardenPost",
    version="0.1.0",
    summary="Seasonal gardening helper with lightweight AI-free fallbacks.",
    description=(
        "GardenPost offers planning guidance and creates Facebook-ready posts "
        "using curated seasonal knowledge cards.  This simplified build ships "
        "without external service dependencies so it can be explored locally."
    ),
)


@app.get("/health", tags=["health"])
def healthcheck() -> dict[str, str]:
    """Return a static payload confirming the service is ready."""

    return {"status": "ok"}


app.include_router(plan.router, prefix="/plan", tags=["planning"])
app.include_router(generate.router, prefix="/generate", tags=["generation"])
app.include_router(publish.router, tags=["publishing"])
