"""Room CRUD endpoints."""

from fastapi import APIRouter, Request, status
from fastapi.exceptions import HTTPException
from pymongo.errors import DuplicateKeyError

from app.api.dependencies import ensure_unique_code, get_repository
from app.models.room import Room, RoomCreate

router = APIRouter(prefix="/rooms", tags=["rooms"])


@router.get("/", response_model=list[Room])
async def list_rooms(request: Request) -> list[Room]:
    return await get_repository(request, "rooms", Room).list(sort=[("name", 1)])


@router.post("/", response_model=Room, status_code=status.HTTP_201_CREATED)
async def create_room(payload: RoomCreate, request: Request) -> Room:
    repository = get_repository(request, "rooms", Room)
    await ensure_unique_code(repository, payload.code, "Room")
    try:
        return await repository.create(Room(**payload.model_dump()))
    except DuplicateKeyError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Room code already exists.") from exc


@router.put("/{room_id}", response_model=Room)
async def update_room(room_id: str, payload: RoomCreate, request: Request) -> Room:
    repository = get_repository(request, "rooms", Room)
    existing = await repository.get(room_id)
    if existing is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Room not found.")
    await ensure_unique_code(repository, payload.code, "Room", current_id=room_id)
    updated = Room(id=room_id, created_at=existing.created_at, **payload.model_dump())
    return await repository.replace(room_id, updated)


@router.delete("/{room_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_room(room_id: str, request: Request) -> None:
    deleted = await get_repository(request, "rooms", Room).delete(room_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Room not found.")
