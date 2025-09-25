"""Mock publishing endpoint."""

from __future__ import annotations

import time
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, validator

router = APIRouter()


class PublishRequest(BaseModel):
    """Payload accepted by the publishing stub."""

    headline: str = Field(..., description="Post headline")
    caption: str = Field(..., description="Social caption; links are rejected")
    category: str
    tasks: list[str] = Field(default_factory=list)
    sources: list[str] = Field(default_factory=list)

    @validator("caption")
    def no_links(cls, value: str) -> str:
        if "http://" in value or "https://" in value:
            raise ValueError("captions may not contain external links")
        if len(value) > 700:
            raise ValueError("captions must be 700 characters or fewer")
        return value


class PublishResponse(BaseModel):
    """Simple acknowledgement returned to the caller."""

    post_id: str
    status: str


@router.post("/publish", response_model=PublishResponse)
def publish(payload: PublishRequest) -> PublishResponse:
    """Pretend to schedule a post for publication."""

    if not payload.tasks:
        raise HTTPException(status_code=400, detail="at least one task is required to publish")

    identifier = f"DEV-{int(time.time())}"
    return PublishResponse(post_id=identifier, status="queued")
