"""Subject CRUD endpoints."""

from fastapi import APIRouter, Request, status
from fastapi.exceptions import HTTPException
from pymongo.errors import DuplicateKeyError

from app.api.dependencies import ensure_unique_code, get_repository
from app.models.subject import Subject, SubjectCreate

router = APIRouter(prefix="/subjects", tags=["subjects"])


@router.get("/", response_model=list[Subject])
async def list_subjects(request: Request) -> list[Subject]:
    return await get_repository(request, "subjects", Subject).list(sort=[("name", 1)])


@router.post("/", response_model=Subject, status_code=status.HTTP_201_CREATED)
async def create_subject(payload: SubjectCreate, request: Request) -> Subject:
    repository = get_repository(request, "subjects", Subject)
    await ensure_unique_code(repository, payload.code, "Subject")
    try:
        return await repository.create(Subject(**payload.model_dump()))
    except DuplicateKeyError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Subject code already exists.") from exc


@router.put("/{subject_id}", response_model=Subject)
async def update_subject(subject_id: str, payload: SubjectCreate, request: Request) -> Subject:
    repository = get_repository(request, "subjects", Subject)
    existing = await repository.get(subject_id)
    if existing is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subject not found.")
    await ensure_unique_code(repository, payload.code, "Subject", current_id=subject_id)
    updated = Subject(id=subject_id, created_at=existing.created_at, **payload.model_dump())
    return await repository.replace(subject_id, updated)


@router.delete("/{subject_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_subject(subject_id: str, request: Request) -> None:
    deleted = await get_repository(request, "subjects", Subject).delete(subject_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subject not found.")
