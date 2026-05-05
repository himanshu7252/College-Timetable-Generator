"""Shared route dependencies and validation helpers."""

from __future__ import annotations

from fastapi import HTTPException, Request, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.models.room import Room
from app.models.section import Section, SectionCreate
from app.models.subject import Subject
from app.models.teacher import Teacher
from app.models.timetable import Timetable
from app.services.repository import BaseRepository


def get_database(request: Request) -> AsyncIOMotorDatabase:
    return request.app.state.db


def get_repository(request: Request, collection_name: str, model_cls: type):
    return BaseRepository(get_database(request), collection_name, model_cls)


async def ensure_unique_code(repository: BaseRepository, code: str, entity_label: str, current_id: str | None = None) -> None:
    existing = await repository.get_by_field("code", code)
    if existing and existing.id != current_id:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"{entity_label} code '{code}' already exists.",
        )


async def validate_section_references(payload: SectionCreate, request: Request) -> None:
    subjects_repo = get_repository(request, "subjects", Subject)
    teachers_repo = get_repository(request, "teachers", Teacher)

    subject_ids = {subject.id for subject in await subjects_repo.list()}
    teacher_ids = {teacher.id for teacher in await teachers_repo.list()}

    for requirement in payload.subject_requirements:
        if requirement.subject_id not in subject_ids:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Subject '{requirement.subject_id}' does not exist.",
            )
        missing_teachers = [teacher_id for teacher_id in requirement.teacher_ids if teacher_id not in teacher_ids]
        if missing_teachers:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Unknown teachers in section requirement: {', '.join(missing_teachers)}.",
            )


async def load_catalogue(request: Request) -> tuple[list[Teacher], list[Subject], list[Room], list]:
    teachers = await get_repository(request, "teachers", Teacher).list(sort=[("name", 1)])
    subjects = await get_repository(request, "subjects", Subject).list(sort=[("name", 1)])
    rooms = await get_repository(request, "rooms", Room).list(sort=[("name", 1)])
    sections = await get_repository(request, "sections", Section).list(sort=[("name", 1)])
    return teachers, subjects, rooms, sections


async def get_timetable_or_404(request: Request, timetable_id: str) -> Timetable:
    repository = get_repository(request, "timetables", Timetable)
    timetable = await repository.get(timetable_id)
    if timetable is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Timetable not found.")
    return timetable
