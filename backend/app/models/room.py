"""Room models."""

from pydantic import Field, field_validator

from app.models.common import AvailabilityMap, CodeNamedModel, MongoModel, RoomType, validate_availability_map


class RoomBase(CodeNamedModel):
    capacity: int = Field(ge=1, le=500)
    room_type: RoomType = RoomType.theory
    building: str | None = None
    availability: AvailabilityMap = Field(default_factory=dict)

    @field_validator("availability")
    @classmethod
    def validate_availability(cls, value: AvailabilityMap) -> AvailabilityMap:
        return validate_availability_map(value)


class RoomCreate(RoomBase):
    pass


class Room(MongoModel, RoomBase):
    pass

