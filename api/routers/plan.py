"""Seasonal planning endpoints."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from ..deps import GardenData, get_data, parse_date

router = APIRouter()


class SeasonOut(BaseModel):
    """Serialised representation of a gardening season."""

    name: str = Field(..., description="Human readable season label")
    guidance: str = Field(..., description="Concise advice for the season")
    start: str = Field(..., description="Season start date in ISO format")
    end: str = Field(..., description="Season end date in ISO format")


class TaskWindow(BaseModel):
    start: str = Field(..., description="Earliest recommended date")
    end: str = Field(..., description="Latest recommended date")


class TaskOut(BaseModel):
    category: str
    name: str
    summary: str
    window: TaskWindow


class PlanResponse(BaseModel):
    zone: str
    today: str
    season: SeasonOut | None
    open_tasks: list[TaskOut]
    suggested_categories: list[str]


@router.get("/next", response_model=PlanResponse)
def next_actions(
    zone: str = Query("8a", description="USDA hardiness zone"),
    date_str: str | None = Query(None, description="Target day in YYYY-MM-DD format"),
) -> PlanResponse:
    """Return actionable gardening categories and tasks for the provided day."""

    try:
        target_date = parse_date(date_str)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    data: GardenData
    try:
        data = get_data(zone)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    season = data.season_for(target_date)
    open_tasks = data.open_tasks(target_date)
    suggested_categories: list[str] = []
    for task in open_tasks:
        if task.category not in suggested_categories:
            suggested_categories.append(task.category)
        if len(suggested_categories) >= 3:
            break

    season_out = None
    if season:
        window = season.window(target_date.year)
        season_out = SeasonOut(
            name=season.name,
            guidance=season.guidance,
            start=window["start"].isoformat(),
            end=window["end"].isoformat(),
        )

    task_out = []
    for task in open_tasks:
        window = task.window(target_date.year)
        task_out.append(
            TaskOut(
                category=task.category,
                name=task.name,
                summary=task.summary,
                window=TaskWindow(
                    start=window["start"].isoformat(),
                    end=window["end"].isoformat(),
                ),
            )
        )

    return PlanResponse(
        zone=zone,
        today=target_date.isoformat(),
        season=season_out,
        open_tasks=task_out,
        suggested_categories=suggested_categories,
    )
