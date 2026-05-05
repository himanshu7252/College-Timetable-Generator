"""Subject models."""

from pydantic import Field

from app.models.common import CodeNamedModel, MongoModel, RoomType


class SubjectBase(CodeNamedModel):
    department: str = Field(min_length=2, max_length=80)
    year: int = Field(ge=1, le=4)
    semester: int = Field(ge=1, le=8)
    credit: int = Field(ge=1, le=4)
    room_type_required: RoomType = RoomType.theory
    default_consecutive_slots: int = Field(default=1, ge=1, le=3)
    description: str | None = None


class SubjectCreate(SubjectBase):
    pass


class Subject(MongoModel, SubjectBase):
    pass

