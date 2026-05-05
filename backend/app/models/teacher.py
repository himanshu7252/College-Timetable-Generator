"""Teacher models."""

from pydantic import Field, field_validator

from app.models.common import AvailabilityMap, CodeNamedModel, MongoModel, validate_availability_map


class TeacherBase(CodeNamedModel):
    department: str = Field(min_length=2, max_length=80)
    email: str | None = None
    availability: AvailabilityMap = Field(default_factory=dict)
    max_periods_per_day: int = Field(default=5, ge=1, le=8)
    max_periods_per_week: int = Field(default=24, ge=1, le=40)

    @field_validator("availability")
    @classmethod
    def validate_availability(cls, value: AvailabilityMap) -> AvailabilityMap:
        return validate_availability_map(value)


class TeacherCreate(TeacherBase):
    pass


class Teacher(MongoModel, TeacherBase):
    pass

