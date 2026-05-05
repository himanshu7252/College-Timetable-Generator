"""Shared Pydantic models."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, Field, field_validator

from app.core.constants import WEEK_DAYS

AvailabilityMap = dict[str, list[int]]


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def generate_id() -> str:
    return uuid4().hex


class RoomType(str, Enum):
    theory = "theory"
    lab = "lab"
    any = "any"


class TimetableViewMode(str, Enum):
    section = "section"
    teacher = "teacher"
    room = "room"


class MongoModel(BaseModel):
    """Base model stored in Mongo with string IDs."""

    id: str = Field(default_factory=generate_id)
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class CodeNamedModel(BaseModel):
    """Shared input shape for named catalogue items."""

    name: str = Field(min_length=2, max_length=120)
    code: str = Field(min_length=2, max_length=40)

    @field_validator("code")
    @classmethod
    def normalise_code(cls, value: str) -> str:
        return value.strip().upper().replace(" ", "-")


class ConflictDetail(BaseModel):
    """Conflict information returned to the client."""

    type: Literal["teacher", "section", "room", "availability", "rule"]
    message: str
    entry_id: str | None = None


def validate_availability_map(value: AvailabilityMap) -> AvailabilityMap:
    cleaned: AvailabilityMap = {}
    for day, slots in value.items():
        if day not in WEEK_DAYS:
            raise ValueError(f"Unsupported day '{day}'.")
        cleaned[day] = sorted(set(slots))
    return cleaned

