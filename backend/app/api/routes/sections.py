"""Section CRUD endpoints."""

from fastapi import APIRouter, Request, status
from fastapi.exceptions import HTTPException
from pymongo.errors import DuplicateKeyError

from app.api.dependencies import ensure_unique_code, get_repository, validate_section_references
from app.models.section import Section, SectionCreate

router = APIRouter(prefix="/sections", tags=["sections"])


@router.get("/", response_model=list[Section])
async def list_sections(request: Request) -> list[Section]:
    return await get_repository(request, "sections", Section).list(sort=[("name", 1)])


@router.post("/", response_model=Section, status_code=status.HTTP_201_CREATED)
async def create_section(payload: SectionCreate, request: Request) -> Section:
    repository = get_repository(request, "sections", Section)
    await validate_section_references(payload, request)
    await ensure_unique_code(repository, payload.code, "Section")
    try:
        return await repository.create(Section(**payload.model_dump()))
    except DuplicateKeyError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Section code already exists.") from exc


@router.put("/{section_id}", response_model=Section)
async def update_section(section_id: str, payload: SectionCreate, request: Request) -> Section:
    repository = get_repository(request, "sections", Section)
    existing = await repository.get(section_id)
    if existing is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Section not found.")
    await validate_section_references(payload, request)
    await ensure_unique_code(repository, payload.code, "Section", current_id=section_id)
    updated = Section(id=section_id, created_at=existing.created_at, **payload.model_dump())
    return await repository.replace(section_id, updated)


@router.delete("/{section_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_section(section_id: str, request: Request) -> None:
    deleted = await get_repository(request, "sections", Section).delete(section_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Section not found.")
