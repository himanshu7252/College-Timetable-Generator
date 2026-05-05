"""Section models."""

from pydantic import BaseModel, Field, field_validator

from app.models.common import AvailabilityMap, CodeNamedModel, MongoModel, RoomType, validate_availability_map


class SectionSubjectRequirement(BaseModel):
    subject_id: str
    teacher_ids: list[str] = Field(default_factory=list, min_length=0)  # Allow 0 for library sessions
    weekly_hours: int = Field(ge=1, le=12)
    room_type: RoomType = RoomType.theory
    consecutive_slots: int = Field(default=1, ge=1, le=2)
    preferred_days: list[str] = Field(default_factory=list)

    @field_validator("preferred_days")
    @classmethod
    def validate_days(cls, value: list[str]) -> list[str]:
        for day in value:
            if day not in {"Monday", "Tuesday", "Wednesday", "Thursday", "Friday"}:
                raise ValueError(f"Unsupported preferred day '{day}'.")
        return value

class SectionBase(CodeNamedModel):
    program: str = Field(min_length=2, max_length=80)
    year: int = Field(ge=1, le=4)
    semester: int = Field(ge=1, le=8)
    strength: int = Field(ge=1, le=300)
    availability: AvailabilityMap = Field(default_factory=dict)
    subject_requirements: list[SectionSubjectRequirement] = Field(default_factory=list)

    @field_validator("availability")
    @classmethod
    def validate_availability(cls, value: AvailabilityMap) -> AvailabilityMap:
        return validate_availability_map(value)


class SectionCreate(SectionBase):
    pass


class Section(MongoModel, SectionBase):
    pass
