"""Timetable generation, retrieval, editing, and export endpoints."""

from __future__ import annotations

from io import BytesIO

from fastapi import APIRouter, HTTPException, Query, Request, status
from fastapi.responses import StreamingResponse

from app.api.dependencies import get_repository, get_timetable_or_404, load_catalogue
from app.core.config import get_settings
from app.models.common import TimetableViewMode
from app.models.section import Section
from app.models.timetable import (
    GenerateTimetableRequest,
    RegenerateRequest,
    Timetable,
    TimetableEntry,
    TimetableEntryUpdateRequest,
    TimetableViewResponse,
)
from app.services.analytics import build_analytics
from app.services.conflicts import detect_conflicts, validate_entry, detect_cross_year_teacher_conflicts
from app.services.exporters import build_excel_export, build_pdf_export
from app.services.scheduler import TimetableScheduler

router = APIRouter(prefix="/timetables", tags=["timetables"])


def _semester_matches(section: Section, semester_group: str) -> bool:
    if semester_group == "even":
        return section.semester % 2 == 0
    if semester_group == "odd":
        return section.semester % 2 == 1
    return True


async def _get_latest_timetable(request: Request) -> Timetable | None:
    records = await get_repository(request, "timetables", Timetable).list(sort=[("generated_at", -1)])
    return records[0] if records else None


def _filter_entries(entries: list[TimetableEntry], mode: TimetableViewMode, reference_id: str) -> list[TimetableEntry]:
    if mode == TimetableViewMode.section:
        return [entry for entry in entries if entry.section_id == reference_id]
    if mode == TimetableViewMode.teacher:
        return [entry for entry in entries if entry.teacher_id == reference_id]
    return [entry for entry in entries if entry.room_id == reference_id]


def _reference_name(mode: TimetableViewMode, reference_id: str, sections, teachers, rooms) -> str:
    if mode == TimetableViewMode.section:
        return sections[reference_id].name
    if mode == TimetableViewMode.teacher:
        return teachers[reference_id].name
    return rooms[reference_id].name


def _reference_exists(mode: TimetableViewMode, reference_id: str, sections, teachers, rooms) -> bool:
    if mode == TimetableViewMode.section:
        return reference_id in sections
    if mode == TimetableViewMode.teacher:
        return reference_id in teachers
    return reference_id in rooms


def _build_timetable(
    name: str,
    entries: list[TimetableEntry],
    summary,
    sections: list[Section],
    teachers,
    rooms,
) -> Timetable:
    settings = get_settings()
    timetable = Timetable(
        name=name,
        days=settings.week_days,
        slot_labels=settings.slot_labels,
        entries=entries,
        summary=summary,
        scope_section_ids=[section.id for section in sections],
    )
    timetable.analytics = build_analytics(timetable, teachers, rooms, sections)
    return timetable


@router.post("/generate", response_model=Timetable, status_code=status.HTTP_201_CREATED)
async def generate_timetable(payload: GenerateTimetableRequest, request: Request) -> Timetable:
    teachers, subjects, rooms, sections = await load_catalogue(request)
    if not teachers or not subjects or not rooms or not sections:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Teachers, subjects, rooms, and sections are required before generation.")

    selected_sections = [
        section
        for section in sections
        if (not payload.section_ids or section.id in payload.section_ids) and _semester_matches(section, payload.semester_group)
    ]
    if not selected_sections:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="No matching sections were found for generation.")

    locked_entries: list[TimetableEntry] = []
    if payload.section_ids and not payload.replace_existing:
        latest = await _get_latest_timetable(request)
        if latest is not None:
            locked_entries = [entry for entry in latest.entries if entry.section_id not in set(payload.section_ids)]

    scheduler = TimetableScheduler(
        sections=selected_sections,
        teachers=teachers,
        subjects=subjects,
        rooms=rooms,
        days=get_settings().week_days,
        slot_labels=get_settings().slot_labels,
        optimize=payload.optimize,
        locked_entries=locked_entries,
    )
    entries, summary = scheduler.generate(section_ids=[section.id for section in selected_sections])

    timetable = _build_timetable(payload.name, entries, summary, selected_sections, teachers, rooms)
    repository = get_repository(request, "timetables", Timetable)
    return await repository.create(timetable)


@router.post("/{timetable_id}/regenerate", response_model=Timetable, status_code=status.HTTP_201_CREATED)
async def regenerate_timetable(timetable_id: str, payload: RegenerateRequest, request: Request) -> Timetable:
    source_timetable = await get_timetable_or_404(request, timetable_id)
    teachers, subjects, rooms, sections = await load_catalogue(request)
    target_section_ids = payload.section_ids or source_timetable.scope_section_ids or [section.id for section in sections]
    selected_sections = [
        section
        for section in sections
        if section.id in target_section_ids and _semester_matches(section, payload.semester_group)
    ]

    locked_entries = [entry for entry in source_timetable.entries if entry.section_id not in set(target_section_ids)]
    scheduler = TimetableScheduler(
        sections=selected_sections,
        teachers=teachers,
        subjects=subjects,
        rooms=rooms,
        days=source_timetable.days,
        slot_labels=source_timetable.slot_labels,
        optimize=payload.optimize,
        shuffle=payload.shuffle,
        locked_entries=locked_entries,
    )
    entries, summary = scheduler.generate(section_ids=[section.id for section in selected_sections])
    timetable = _build_timetable(payload.name or f"{source_timetable.name} (Regenerated)", entries, summary, selected_sections, teachers, rooms)
    return await get_repository(request, "timetables", Timetable).create(timetable)


@router.get("/latest", response_model=Timetable)
async def get_latest_timetable(request: Request) -> Timetable:
    timetable = await _get_latest_timetable(request)
    if timetable is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No generated timetable found yet.")
    return timetable


@router.get("/{timetable_id}", response_model=Timetable)
async def get_timetable(timetable_id: str, request: Request) -> Timetable:
    return await get_timetable_or_404(request, timetable_id)


@router.get("/{timetable_id}/view", response_model=TimetableViewResponse)
async def get_timetable_view(
    timetable_id: str,
    request: Request,
    mode: TimetableViewMode = Query(default=TimetableViewMode.section),
    reference_id: str = Query(...),
) -> TimetableViewResponse:
    timetable = await get_timetable_or_404(request, timetable_id)
    teachers, subjects, rooms, sections = await load_catalogue(request)
    teachers_by_id = {teacher.id: teacher for teacher in teachers}
    rooms_by_id = {room.id: room for room in rooms}
    sections_by_id = {section.id: section for section in sections}

    if not _reference_exists(mode, reference_id, sections_by_id, teachers_by_id, rooms_by_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Requested section, teacher, or room does not exist.")

    filtered_entries = _filter_entries(timetable.entries, mode, reference_id)
    visible_entry_ids = {entry.id for entry in filtered_entries}
    conflicts = [
        conflict
        for conflict in detect_conflicts(timetable.entries, teachers_by_id, rooms_by_id, sections_by_id, len(timetable.slot_labels))
        if conflict.entry_id is None or conflict.entry_id in visible_entry_ids
    ]
    return TimetableViewResponse(
        timetable_id=timetable.id,
        mode=mode.value,
        reference_id=reference_id,
        entries=filtered_entries,
        days=timetable.days,
        slot_labels=timetable.slot_labels,
        conflicts=conflicts,
    )


@router.get("/{timetable_id}/conflicts")
async def get_timetable_conflicts(timetable_id: str, request: Request) -> dict:
    """Get basic conflict detection for a timetable entry."""
    timetable = await get_timetable_or_404(request, timetable_id)
    teachers, subjects, rooms, sections = await load_catalogue(request)
    teachers_by_id = {teacher.id: teacher for teacher in teachers}
    rooms_by_id = {room.id: room for room in rooms}
    sections_by_id = {section.id: section for section in sections}
    conflicts = detect_conflicts(timetable.entries, teachers_by_id, rooms_by_id, sections_by_id, len(timetable.slot_labels))
    return {"conflicts": [conflict.model_dump() for conflict in conflicts]}


@router.get("/{timetable_id}/report/conflicts-comprehensive")
async def get_comprehensive_conflict_report(timetable_id: str, request: Request) -> dict:
    """Get comprehensive conflict detection including cross-year teacher conflicts."""
    timetable = await get_timetable_or_404(request, timetable_id)
    teachers, subjects, rooms, sections = await load_catalogue(request)
    
    teachers_by_id = {teacher.id: teacher for teacher in teachers}
    rooms_by_id = {room.id: room for room in rooms}
    sections_by_id = {section.id: section for section in sections}
    subjects_by_id = {subject.id: subject.model_dump() for subject in subjects}
    
    # Get basic conflicts
    basic_conflicts = detect_conflicts(
        timetable.entries, 
        teachers_by_id, 
        rooms_by_id, 
        sections_by_id, 
        len(timetable.slot_labels)
    )
    
    # Get cross-year teacher conflicts
    teacher_conflict_report = detect_cross_year_teacher_conflicts(
        timetable.entries,
        teachers_by_id,
        sections_by_id,
        subjects_by_id,
        timetable.slot_labels,
    )
    
    return {
        "basic_conflicts": [conflict.model_dump() for conflict in basic_conflicts],
        "cross_year_conflicts": teacher_conflict_report.to_dict(),
    }


@router.patch("/{timetable_id}/entries/{entry_id}", response_model=Timetable)
async def update_entry(
    timetable_id: str,
    entry_id: str,
    payload: TimetableEntryUpdateRequest,
    request: Request,
) -> Timetable:
    timetable = await get_timetable_or_404(request, timetable_id)
    teachers, subjects, rooms, sections = await load_catalogue(request)
    teachers_by_id = {teacher.id: teacher for teacher in teachers}
    rooms_by_id = {room.id: room for room in rooms}
    sections_by_id = {section.id: section for section in sections}

    existing_entry = next((entry for entry in timetable.entries if entry.id == entry_id), None)
    if existing_entry is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Timetable entry not found.")

    updated_entry = existing_entry.model_copy(
        update={
            key: value
            for key, value in payload.model_dump(exclude_none=True).items()
        }
        | {"manual_override": True}
    )
    remaining_entries = [entry for entry in timetable.entries if entry.id != entry_id]
    conflicts = validate_entry(
        updated_entry,
        [updated_entry, *remaining_entries],
        teachers_by_id,
        rooms_by_id,
        sections_by_id,
        len(timetable.slot_labels),
    )
    if conflicts:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={"message": "Manual edit created conflicts.", "conflicts": [item.model_dump() for item in conflicts]},
        )

    timetable.entries = [updated_entry if entry.id == entry_id else entry for entry in timetable.entries]
    timetable.analytics = build_analytics(timetable, teachers, rooms, sections)
    updated_timetable = await get_repository(request, "timetables", Timetable).replace(timetable.id, timetable)
    return updated_timetable


@router.get("/{timetable_id}/export/excel")
async def export_excel(timetable_id: str, request: Request) -> StreamingResponse:
    timetable = await get_timetable_or_404(request, timetable_id)
    teachers, subjects, rooms, sections = await load_catalogue(request)
    content = build_excel_export(timetable, sections, subjects, teachers, rooms)
    filename = f"{timetable.name.lower().replace(' ', '_')}.xlsx"
    return StreamingResponse(
        BytesIO(content),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/{timetable_id}/export/pdf")
async def export_pdf(
    timetable_id: str,
    request: Request,
    mode: TimetableViewMode = Query(default=TimetableViewMode.section),
    reference_id: str = Query(...),
) -> StreamingResponse:
    timetable = await get_timetable_or_404(request, timetable_id)
    teachers, subjects, rooms, sections = await load_catalogue(request)
    teachers_by_id = {teacher.id: teacher for teacher in teachers}
    subjects_by_id = {subject.id: subject for subject in subjects}
    rooms_by_id = {room.id: room for room in rooms}
    sections_by_id = {section.id: section for section in sections}

    if not _reference_exists(mode, reference_id, sections_by_id, teachers_by_id, rooms_by_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Requested section, teacher, or room does not exist.")

    filtered_entries = _filter_entries(timetable.entries, mode, reference_id)
    if not filtered_entries:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No timetable entries found for the selected view.")

    reference_name = _reference_name(mode, reference_id, sections_by_id, teachers_by_id, rooms_by_id)
    content = build_pdf_export(
        timetable=timetable,
        entries=filtered_entries,
        mode=mode,
        reference_name=reference_name,
        sections=sections_by_id,
        subjects=subjects_by_id,
        teachers=teachers_by_id,
        rooms=rooms_by_id,
    )
    filename = f"{mode.value}_{reference_name.lower().replace(' ', '_')}.pdf"
    return StreamingResponse(
        BytesIO(content),
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
