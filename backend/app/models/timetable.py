"""Timetable and scheduling models."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, Field, field_validator

from app.core.constants import WEEK_DAYS
from app.models.common import ConflictDetail, MongoModel, generate_id


class TimetableEntry(BaseModel):
    id: str = Field(default_factory=generate_id)
    section_id: str
    subject_id: str
    teacher_id: str
    room_id: str
    day: str
    slot_index: int = Field(ge=0)
    duration: int = Field(default=1, ge=1, le=3)
    manual_override: bool = False
    notes: str | None = None

    @field_validator("day")
    @classmethod
    def validate_day(cls, value: str) -> str:
        if value not in WEEK_DAYS:
            raise ValueError(f"Unsupported day '{value}'.")
        return value


class TeacherWorkloadStat(BaseModel):
    teacher_id: str
    teacher_name: str
    scheduled_periods: int
    max_periods_per_week: int
    utilization_percent: float


class RoomUtilizationStat(BaseModel):
    room_id: str
    room_name: str
    occupied_periods: int
    total_periods: int
    utilization_percent: float


class SectionGapStat(BaseModel):
    section_id: str
    section_name: str
    total_periods: int
    occupied_periods: int
    idle_periods: int


class AnalyticsSnapshot(BaseModel):
    teacher_workloads: list[TeacherWorkloadStat] = Field(default_factory=list)
    room_utilization: list[RoomUtilizationStat] = Field(default_factory=list)
    section_gap_summary: list[SectionGapStat] = Field(default_factory=list)


class GenerationSummary(BaseModel):
    success: bool
    scheduled_sessions: int
    unscheduled_sessions: int
    message: str
    diagnostics: list[str] = Field(default_factory=list)


class Timetable(MongoModel):
    name: str
    generated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    days: list[str]
    slot_labels: list[str]
    entries: list[TimetableEntry] = Field(default_factory=list)
    analytics: AnalyticsSnapshot = Field(default_factory=AnalyticsSnapshot)
    summary: GenerationSummary
    scope_section_ids: list[str] = Field(default_factory=list)


class GenerateTimetableRequest(BaseModel):
    name: str = "Generated Timetable"
    optimize: bool = True
    section_ids: list[str] | None = None
    replace_existing: bool = False
    semester_group: Literal["all", "even", "odd"] = "all"


class RegenerateRequest(BaseModel):
    name: str | None = None
    optimize: bool = True
    section_ids: list[str] = Field(default_factory=list)
    semester_group: Literal["all", "even", "odd"] = "all"
    shuffle: bool = False


class TimetableEntryUpdateRequest(BaseModel):
    day: str | None = None
    slot_index: int | None = Field(default=None, ge=0)
    teacher_id: str | None = None
    room_id: str | None = None
    duration: int | None = Field(default=None, ge=1, le=3)
    notes: str | None = None


class TimetableViewResponse(BaseModel):
    timetable_id: str
    mode: Literal["section", "teacher", "room"]
    reference_id: str
    entries: list[TimetableEntry]
    days: list[str]
    slot_labels: list[str]
    conflicts: list[ConflictDetail] = Field(default_factory=list)
