"""Content generation endpoints."""

from __future__ import annotations

from textwrap import shorten

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from ..deps import GardenData, get_data, parse_date

router = APIRouter()


class GenerateRequest(BaseModel):
    """Request payload for ``POST /generate/post``."""

    today: str | None = Field(None, description="Generation date; defaults to today")
    zone: str = Field("8a", description="USDA hardiness zone")
    target_category: str = Field(..., description="Category to focus on, e.g. soil-care")
    recent_topics: list[str] = Field(default_factory=list, description="Recent topics to avoid repeating")
    recent_tasks: list[str] = Field(default_factory=list, description="Recent tasks already completed")


class GeneratedPost(BaseModel):
    """Structured representation of an auto-generated garden post."""

    headline: str
    caption: str
    category: str
    season: str | None
    tasks: list[str]
    sources: list[str]


@router.post("/post", response_model=GeneratedPost)
def generate_post(payload: GenerateRequest) -> GeneratedPost:
    """Create a Facebook-ready post using local knowledge cards."""

    target_date = parse_date(payload.today)
    try:
        data: GardenData = get_data(payload.zone)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    season = data.season_for(target_date)
    season_name = season.name if season else None

    cards = data.cards_for_category(payload.target_category, season=season_name)
    if not cards:
        cards = data.cards_for_category(payload.target_category)
    if not cards:
        raise HTTPException(status_code=404, detail=f"No knowledge cards for category '{payload.target_category}'")

    card = cards[0]

    avoided_topics = {topic.lower() for topic in payload.recent_topics}
    avoided_tasks = {task.lower() for task in payload.recent_tasks}

    filtered_actions = [
        action for action in card.actions if action.lower() not in avoided_tasks
    ] or card.actions

    summary_sentence = card.summary
    if avoided_topics:
        summary_sentence += " This angle stays fresh by steering clear of: " + ", ".join(sorted(avoided_topics)) + "."

    raw_caption = (
        f"{summary_sentence} Today's focus: {card.title}. "
        f"Steps: " + "; ".join(filtered_actions) + "."
    )
    caption = shorten(raw_caption, width=600, placeholder="…")

    headline = f"{card.title} for zone {payload.zone.upper()}"
    if season_name:
        headline += f" ({season_name})"

    return GeneratedPost(
        headline=headline,
        caption=caption,
        category=card.category,
        season=season_name,
        tasks=filtered_actions,
        sources=[card.id],
    )
