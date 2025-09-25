"""Dependency helpers for the GardenPost API.

This module centralises access to the on-disk reference data that powers the
simplified planning and content generation flows.  The production project would
hydrate this information from PostgreSQL and an embeddings store; for the
exercise we keep everything in small JSON/YAML artefacts that ship with the
repository.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from functools import lru_cache
from pathlib import Path
from typing import Dict, Iterable, List, Optional

import yaml

DATA_DIR = Path(__file__).resolve().parent.parent / "app" / "data"


@dataclass(frozen=True)
class CalendarSeason:
    """Represents a named gardening season for a USDA hardiness zone."""

    name: str
    start: str  # MM-DD strings to keep the data legible
    end: str
    guidance: str

    def window(self, year: int) -> Dict[str, date]:
        """Return the inclusive date window for the season."""

        start_dt = _apply_year(self.start, year)
        end_dt = _apply_year(self.end, year)
        return {"start": start_dt, "end": end_dt}

    def contains(self, target: date) -> bool:
        """Return ``True`` if *target* falls within the season window.

        The month/day strings are interpreted against the year of ``target``.
        Seasons are assumed not to cross the calendar year boundary in this
        simplified data set, which keeps the implementation compact.
        """

        window = self.window(target.year)
        return window["start"] <= target <= window["end"]


@dataclass(frozen=True)
class CalendarTask:
    """Simple representation of a seasonal gardening task."""

    category: str
    name: str
    summary: str
    earliest: str
    latest: str

    def window(self, year: int) -> Dict[str, date]:
        """Return the earliest/latest window as ``datetime.date`` objects."""

        start_dt = _apply_year(self.earliest, year)
        end_dt = _apply_year(self.latest, year)
        return {"start": start_dt, "end": end_dt}

    def is_open(self, target: date) -> bool:
        """Return ``True`` when the task can be actioned on ``target``."""

        window = self.window(target.year)
        return window["start"] <= target <= window["end"]


@dataclass(frozen=True)
class KnowledgeCard:
    """Small knowledge snippets used by the mock content generator."""

    id: str
    category: str
    title: str
    summary: str
    season: str
    actions: List[str]


@dataclass
class GardenData:
    """Aggregates the seasonal rules and knowledge cards."""

    zone: str
    seasons: List[CalendarSeason]
    tasks: List[CalendarTask]
    cards: List[KnowledgeCard]

    def season_for(self, target: date) -> Optional[CalendarSeason]:
        """Return the matching season for ``target`` if available."""

        return next((season for season in self.seasons if season.contains(target)), None)

    def open_tasks(self, target: date) -> List[CalendarTask]:
        """Return the tasks that are actionable on ``target``."""

        return [task for task in self.tasks if task.is_open(target)]

    def cards_for_category(self, category: str, *, season: Optional[str] = None) -> List[KnowledgeCard]:
        """Return cards that match a category (and optionally a season)."""

        category_lower = category.lower()
        cards = [card for card in self.cards if card.category.lower() == category_lower]
        if season:
            season_lower = season.lower()
            cards = [card for card in cards if card.season.lower() == season_lower]
        return cards


def _apply_year(month_day: str, year: int) -> date:
    """Convert an ``MM-DD`` string into a ``datetime.date`` using *year*."""

    month, day = (int(part) for part in month_day.split("-"))
    return date(year=year, month=month, day=day)


def _load_calendar(zone: str) -> Dict[str, Iterable[dict]]:
    path = DATA_DIR / f"calendar_rules.zone{zone}.yaml"
    if not path.exists():
        raise FileNotFoundError(f"No calendar rules available for zone {zone} ({path})")

    with path.open("r", encoding="utf8") as handle:
        raw = yaml.safe_load(handle)

    return raw


def _build_seasons(raw: Iterable[dict]) -> List[CalendarSeason]:
    return [
        CalendarSeason(
            name=item["name"],
            start=item["start"],
            end=item["end"],
            guidance=item["guidance"],
        )
        for item in raw
    ]


def _build_tasks(raw: Iterable[dict]) -> List[CalendarTask]:
    return [
        CalendarTask(
            category=item["category"],
            name=item["name"],
            summary=item["summary"],
            earliest=item["earliest"],
            latest=item["latest"],
        )
        for item in raw
    ]


def _load_cards() -> List[KnowledgeCard]:
    path = DATA_DIR / "knowledge_cards.jsonl"
    if not path.exists():
        raise FileNotFoundError(f"Knowledge cards file missing: {path}")

    cards: List[KnowledgeCard] = []
    with path.open("r", encoding="utf8") as handle:
        for line in handle:
            if not line.strip():
                continue
            payload = yaml.safe_load(line)
            cards.append(
                KnowledgeCard(
                    id=payload["id"],
                    category=payload["category"],
                    title=payload["title"],
                    summary=payload["summary"],
                    season=payload["season"],
                    actions=list(payload.get("actions", [])),
                )
            )
    return cards


@lru_cache(maxsize=4)
def get_data(zone: str = "8a") -> GardenData:
    """Return cached ``GardenData`` for a zone.

    The lru_cache keeps the dependency lightweight while avoiding repeated disk
    IO across requests in a running application server.
    """

    raw_calendar = _load_calendar(zone)
    seasons = _build_seasons(raw_calendar.get("seasons", []))
    tasks = _build_tasks(raw_calendar.get("tasks", []))
    cards = _load_cards()

    return GardenData(zone=zone, seasons=seasons, tasks=tasks, cards=cards)


def parse_date(date_str: Optional[str]) -> date:
    """Parse an optional ``YYYY-MM-DD`` string falling back to ``date.today``."""

    if date_str:
        try:
            return datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError as exc:  # pragma: no cover - FastAPI handles validation
            raise ValueError("date_str must use YYYY-MM-DD format") from exc
    return date.today()
