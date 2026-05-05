"""Teacher CRUD endpoints."""

from fastapi import APIRouter, Request, status
from fastapi.exceptions import HTTPException
from pymongo.errors import DuplicateKeyError

from app.api.dependencies import ensure_unique_code, get_repository
from app.models.teacher import Teacher, TeacherCreate

router = APIRouter(prefix="/teachers", tags=["teachers"])


@router.get("/", response_model=list[Teacher])
async def list_teachers(request: Request) -> list[Teacher]:
    return await get_repository(request, "teachers", Teacher).list(sort=[("name", 1)])


@router.post("/", response_model=Teacher, status_code=status.HTTP_201_CREATED)
async def create_teacher(payload: TeacherCreate, request: Request) -> Teacher:
    repository = get_repository(request, "teachers", Teacher)
    await ensure_unique_code(repository, payload.code, "Teacher")
    try:
        return await repository.create(Teacher(**payload.model_dump()))
    except DuplicateKeyError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Teacher code already exists.") from exc


@router.put("/{teacher_id}", response_model=Teacher)
async def update_teacher(teacher_id: str, payload: TeacherCreate, request: Request) -> Teacher:
    repository = get_repository(request, "teachers", Teacher)
    existing = await repository.get(teacher_id)
    if existing is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Teacher not found.")
    await ensure_unique_code(repository, payload.code, "Teacher", current_id=teacher_id)
    updated = Teacher(id=teacher_id, created_at=existing.created_at, **payload.model_dump())
    return await repository.replace(teacher_id, updated)


@router.delete("/{teacher_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_teacher(teacher_id: str, request: Request) -> None:
    deleted = await get_repository(request, "teachers", Teacher).delete(teacher_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Teacher not found.")
