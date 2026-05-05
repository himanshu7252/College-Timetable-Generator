"""CSV import endpoints for admin bulk upload."""

from __future__ import annotations

import csv
import json
import re
from io import StringIO
from typing import Any

from fastapi import APIRouter, File, HTTPException, Request, UploadFile, status

from app.api.dependencies import ensure_unique_code, get_repository, validate_section_references
from app.models.common import RoomType
from app.models.room import Room, RoomCreate
from app.models.section import Section, SectionCreate, SectionSubjectRequirement
from app.models.subject import Subject, SubjectCreate
from app.models.teacher import Teacher, TeacherCreate

router = APIRouter(prefix="/imports", tags=["imports"])

YEAR_IMPORT_COLUMNS = [
    "subject_code",
    "subject_name",
    "no_of_lectures",
    "no_of_tutorials",
    "no_of_practical_labs",
    "faculty_name",
    "abbreviation",
]

YEAR_IMPORT_HEADER_ALIASES = {
    "subjectcode": "subject_code",
    "subject_code": "subject_code",
    "code": "subject_code",
    "subjectname": "subject_name",
    "subject_name": "subject_name",
    "name": "subject_name",
    "lectures": "no_of_lectures",
    "lecture": "no_of_lectures",
    "l": "no_of_lectures",
    "no_of_lectures": "no_of_lectures",
    "tutorials": "no_of_tutorials",
    "tutorial": "no_of_tutorials",
    "t": "no_of_tutorials",
    "no_of_tutorials": "no_of_tutorials",
    "labs": "no_of_practical_labs",
    "lab": "no_of_practical_labs",
    "p": "no_of_practical_labs",
    "practical_labs": "no_of_practical_labs",
    "no_of_practical_labs": "no_of_practical_labs",
    "faculty": "faculty_name",
    "facultyname": "faculty_name",
    "faculty_name": "faculty_name",
    "abbrev": "abbreviation",
    "abbreviation": "abbreviation",
}

LEGACY_SUBJECT_HEADER_ALIASES = {
    "name": "subject_name",
    "code": "subject_code",
    "department": "department",
    "roomtype_required": "room_type_required",
    "room_type_required": "room_type_required",
    "default_consecutive_slots": "default_consecutive_slots",
    "description": "description",
}


def _get_year_import_store(request: Request) -> dict[int, dict[str, Any]]:
    return request.app.state.year_csv_imports


def _trim(value: str | None) -> str:
    return value.strip() if isinstance(value, str) else ""


def _slugify_code(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "imported-faculty"


def _normalize_header_name(value: str | None) -> str:
    if value is None:
        return ""
    return re.sub(r"[^a-z0-9]+", "", value.strip().lower())


def _parse_int(raw_value: str, field_name: str, *, allow_zero: bool = False) -> int:
    try:
        parsed = int(raw_value)
    except ValueError as exc:
        raise ValueError(f"{field_name} must be an integer.") from exc
    if allow_zero:
        if parsed < 0:
            raise ValueError(f"{field_name} must be 0 or greater.")
    elif parsed <= 0:
        raise ValueError(f"{field_name} must be a positive integer.")
    return parsed


def _load_rows(file_bytes: bytes) -> list[dict[str, str]]:
    decoded = file_bytes.decode("utf-8-sig")
    reader = csv.DictReader(StringIO(decoded))
    if reader.fieldnames is None:
        return []

    header_map = {
        field_name: YEAR_IMPORT_HEADER_ALIASES.get(_normalize_header_name(field_name), field_name.strip())
        for field_name in reader.fieldnames
        if field_name is not None
    }

    rows: list[dict[str, str]] = []
    for row in reader:
        normalized = {
            header_map.get(key, key): _trim(value)
            for key, value in (row or {}).items()
            if key is not None
        }
        if all(not value for value in normalized.values()):
            continue
        rows.append(normalized)
    return rows


def _looks_like_legacy_subject_rows(rows: list[dict[str, str]]) -> bool:
    if not rows:
        return False
    sample = rows[0]
    return "subject_code" in sample or ("code" in sample and "name" in sample)


def _convert_legacy_subject_row(year: int, row: dict[str, str]) -> dict[str, str] | None:
    subject_code = row.get("subject_code") or row.get("code") or ""
    subject_name = row.get("subject_name") or row.get("name") or subject_code
    if not subject_code or not subject_name:
        return None

    room_type = (row.get("room_type_required") or "theory").lower()
    default_slots = row.get("default_consecutive_slots") or "1"
    abbreviation = row.get("abbreviation") or subject_code
    faculty_name = row.get("faculty_name") or f"Imported Faculty {subject_code}"

    lectures = row.get("no_of_lectures") or row.get("credit") or row.get("l") or row.get("lectures") or "0"
    tutorials = row.get("no_of_tutorials") or row.get("t") or row.get("tutorials") or "0"
    practical_labs = row.get("no_of_practical_labs") or row.get("p") or row.get("labs") or row.get("lab") or "0"

    if room_type == "lab" and practical_labs in {"0", ""}:
        practical_labs = row.get("credit") or row.get("weekly_hours") or "1"

    if lectures in {"0", ""} and tutorials in {"0", ""} and practical_labs in {"0", ""}:
        if room_type == "lab":
            practical_labs = "1"
        else:
            lectures = row.get("credit") or row.get("weekly_hours") or "3"

    return {
        "subject_code": subject_code,
        "subject_name": subject_name,
        "no_of_lectures": lectures,
        "no_of_tutorials": tutorials,
        "no_of_practical_labs": practical_labs,
        "faculty_name": faculty_name,
        "abbreviation": abbreviation,
    }


def _normalize_year_import_rows(year: int, rows: list[dict[str, str]]) -> tuple[list[dict[str, Any]], list[dict[str, str]]]:
    valid_rows: list[dict[str, Any]] = []
    errors: list[dict[str, str]] = []

    for line_number, row in enumerate(rows, start=2):
        legacy_row = None
        if not all(row.get(column) for column in YEAR_IMPORT_COLUMNS) and _looks_like_legacy_subject_rows([row]):
            legacy_row = _convert_legacy_subject_row(year, row)

        working_row = legacy_row or row
        missing_columns = [column for column in YEAR_IMPORT_COLUMNS if not working_row.get(column)]
        if missing_columns:
            errors.append({
                "row": str(line_number),
                "message": f"Missing required columns: {', '.join(missing_columns)}.",
            })
            continue

        try:
            lectures = _parse_int(working_row["no_of_lectures"], "no_of_lectures", allow_zero=True)
            tutorials = _parse_int(working_row["no_of_tutorials"], "no_of_tutorials", allow_zero=True)
            practical_labs = _parse_int(working_row["no_of_practical_labs"], "no_of_practical_labs", allow_zero=True)
        except ValueError as exc:
            errors.append({"row": str(line_number), "message": str(exc)})
            continue

        if lectures + tutorials + practical_labs == 0:
            errors.append({"row": str(line_number), "message": "At least one session count must be greater than zero."})
            continue

        if not working_row["subject_code"] or not working_row["faculty_name"] or not working_row["abbreviation"]:
            errors.append({"row": str(line_number), "message": "Subject code, faculty name, and abbreviation are required."})
            continue

        valid_rows.append(
            {
                "subject_code": working_row["subject_code"],
                "subject_name": working_row["subject_name"],
                "no_of_lectures": lectures,
                "no_of_tutorials": tutorials,
                "no_of_practical_labs": practical_labs,
                "faculty_name": working_row["faculty_name"],
                "faculty_code": f"FAC-{_slugify_code(working_row['faculty_name'])}",
                "abbreviation": working_row["abbreviation"],
                "year": year,
            }
        )

    return valid_rows, errors


def _year_import_hint() -> str:
    return (
        "Expected columns: subject_code, subject_name, no_of_lectures, no_of_tutorials, "
        "no_of_practical_labs, faculty_name, abbreviation."
    )


async def _upsert_by_code(repository, payload, entity_label: str):
    existing = await repository.get_by_field("code", payload.code)
    if existing is None:
        await ensure_unique_code(repository, payload.code, entity_label)
        return await repository.create(payload)
    return existing


@router.post("/year-csv/{year}", status_code=status.HTTP_201_CREATED)
async def import_year_csv(year: int, request: Request, file: UploadFile = File(...)) -> dict[str, Any]:
    if year not in {1, 2, 3, 4}:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Year must be between 1 and 4.")

    rows = _load_rows(await file.read())
    if not rows:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="CSV file is empty or unreadable.")

    valid_rows, errors = _normalize_year_import_rows(year, rows)
    if not valid_rows:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"message": f"No valid rows were found in the CSV. {_year_import_hint()}", "errors": errors},
        )

    teachers_repo = get_repository(request, "teachers", Teacher)
    subjects_repo = get_repository(request, "subjects", Subject)
    rooms_repo = get_repository(request, "rooms", Room)
    sections_repo = get_repository(request, "sections", Section)

    room_payload = RoomCreate(
        name="Library",
        code="LIBRARY",
        capacity=200,
        room_type=RoomType.theory,
        building="Central Library",
        availability={},
    )
    await _upsert_by_code(rooms_repo, room_payload, "Room")

    imported_subjects: list[Subject] = []
    teacher_cache: dict[str, Teacher] = {}
    section_requirements: list[SectionSubjectRequirement] = []
    semester = max(1, min(8, (year - 1) * 2 + 1))

    for row in valid_rows:
        teacher_payload = TeacherCreate(
            name=row["faculty_name"],
            code=row["faculty_code"],
            department=f"Imported Year {year}",
            availability={},
            max_periods_per_day=8,
            max_periods_per_week=40,
        )
        teacher = await _upsert_by_code(teachers_repo, teacher_payload, "Teacher")
        teacher_cache[row["faculty_code"]] = teacher

        subject_payload = SubjectCreate(
            name=row["subject_name"],
            code=row["subject_code"],
            department=f"Imported Year {year}",
            year=year,
            semester=semester,
            credit=max(1, min(4, row["no_of_lectures"] + row["no_of_tutorials"] + row["no_of_practical_labs"])),
            room_type_required=RoomType.any,
            default_consecutive_slots=2 if row["no_of_practical_labs"] > 0 else 1,
            abbreviation=row["abbreviation"],
            description=f"Imported from year {year} CSV.",
        )
        subject = await _upsert_by_code(subjects_repo, subject_payload, "Subject")
        imported_subjects.append(subject)

        if row["no_of_lectures"] > 0:
            section_requirements.append(
                SectionSubjectRequirement(
                    subject_id=subject.id,
                    teacher_ids=[teacher.id],
                    weekly_hours=row["no_of_lectures"],
                    room_type=RoomType.theory,
                    consecutive_slots=1,
                )
            )
        if row["no_of_tutorials"] > 0:
            section_requirements.append(
                SectionSubjectRequirement(
                    subject_id=subject.id,
                    teacher_ids=[teacher.id],
                    weekly_hours=row["no_of_tutorials"],
                    room_type=RoomType.theory,
                    consecutive_slots=1,
                )
            )
        if row["no_of_practical_labs"] > 0:
            section_requirements.append(
                SectionSubjectRequirement(
                    subject_id=subject.id,
                    teacher_ids=[teacher.id],
                    weekly_hours=row["no_of_practical_labs"],
                    room_type=RoomType.lab,
                    consecutive_slots=2,
                )
            )

    library_subject_ids: list[str] = []
    for suffix in ("A", "B", "C"):
        library_subject = await _upsert_by_code(
            subjects_repo,
            SubjectCreate(
                name=f"Library Session - Year {year} ({suffix})",
                code=f"LIB-Y{year}-{suffix}",
                department="Library",
                year=year,
                semester=semester,
                credit=1,
                room_type_required=RoomType.theory,
                default_consecutive_slots=1,
                abbreviation="LIB", # type: ignore
                description=f"Auto-generated library session for year {year}.",
            ),
            "Subject",
        )
        library_subject_ids.append(library_subject.id)
        section_requirements.append(
            SectionSubjectRequirement(
                subject_id=library_subject.id,
                teacher_ids=[],
                weekly_hours=1,
                room_type=RoomType.theory,
                consecutive_slots=1,
            )
        )

    section_payload = SectionCreate(
        name=f"CSV Year {year}",
        code=f"CSV-Y{year}",
        program="Imported CSV Curriculum",
        year=year,
        semester=semester,
        strength=40,
        availability={},
        subject_requirements=section_requirements,
    )
    await validate_section_references(section_payload, request)
    section = await _upsert_by_code(sections_repo, section_payload, "Section")

    request.app.state.year_csv_imports[year] = {
        "year": year,
        "section_id": section.id,
        "subject_count": len(valid_rows),
        "library_subject_ids": library_subject_ids,
        "rows": valid_rows,
        "errors": errors,
        "file_name": file.filename,
    }

    return {
        "year": year,
        "section_id": section.id,
        "status": f"Imported — {len(valid_rows)} subjects",
        "imported_subjects": len(valid_rows),
        "library_sessions": 3,
        "rows": valid_rows,
        "errors": errors,
    }


@router.post("/{entity_type}", status_code=status.HTTP_201_CREATED)
async def import_csv(entity_type: str, request: Request, file: UploadFile = File(...)) -> dict[str, int]:
    rows = _load_rows(await file.read())
    if not rows:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="CSV file is empty.")

    if entity_type == "teachers":
        repository = get_repository(request, "teachers", Teacher)
        created = 0
        for row in rows:
            payload = TeacherCreate(
                name=row["name"],
                code=row["code"],
                department=row["department"],
                email=row.get("email") or None,
                availability=json.loads(row.get("availability", "{}")),
                max_periods_per_day=int(row.get("max_periods_per_day", 5)),
                max_periods_per_week=int(row.get("max_periods_per_week", 24)),
            )
            await ensure_unique_code(repository, payload.code, "Teacher")
            await repository.create(Teacher(**payload.model_dump()))
            created += 1
        return {"created": created}

    if entity_type == "subjects":
        repository = get_repository(request, "subjects", Subject)
        created = 0
        for row in rows:
            payload = SubjectCreate(
                name=row["name"],
                code=row["code"],
                department=row["department"],
                year=int(row.get("year", 1)),
                semester=int(row.get("semester", 1)),
                credit=int(row.get("credit", row.get("weekly_hours", 1))),
                room_type_required=row.get("room_type_required", "theory"),
                default_consecutive_slots=int(row.get("default_consecutive_slots", 1)),
                description=row.get("description") or None,
            )
            await ensure_unique_code(repository, payload.code, "Subject")
            await repository.create(Subject(**payload.model_dump()))
            created += 1
        return {"created": created}

    if entity_type == "rooms":
        repository = get_repository(request, "rooms", Room)
        created = 0
        for row in rows:
            payload = RoomCreate(
                name=row["name"],
                code=row["code"],
                capacity=int(row["capacity"]),
                room_type=row.get("room_type", "theory"),
                building=row.get("building") or None,
                availability=json.loads(row.get("availability", "{}")),
            )
            await ensure_unique_code(repository, payload.code, "Room")
            await repository.create(Room(**payload.model_dump()))
            created += 1
        return {"created": created}

    if entity_type == "sections":
        repository = get_repository(request, "sections", Section)
        subjects = await get_repository(request, "subjects", Subject).list()
        teachers = await get_repository(request, "teachers", Teacher).list()
        subject_ids_by_code = {subject.code: subject.id for subject in subjects}
        teacher_ids_by_code = {teacher.code: teacher.id for teacher in teachers}
        created = 0
        for row in rows:
            raw_requirements = json.loads(row.get("subject_requirements", "[]"))
            resolved_requirements = []
            for requirement in raw_requirements:
                subject_id = requirement.get("subject_id") or subject_ids_by_code.get(requirement.get("subject_code", ""))
                teacher_ids = requirement.get("teacher_ids") or [
                    teacher_ids_by_code[code] for code in requirement.get("teacher_codes", []) if code in teacher_ids_by_code
                ]
                resolved_requirements.append(
                    {
                        "subject_id": subject_id,
                        "teacher_ids": teacher_ids,
                        "weekly_hours": requirement["weekly_hours"],
                        "room_type": requirement.get("room_type", "theory"),
                        "consecutive_slots": requirement.get("consecutive_slots", 1),
                        "preferred_days": requirement.get("preferred_days", []),
                    }
                )
            payload = SectionCreate(
                name=row["name"],
                code=row["code"],
                program=row["program"],
                year=int(row.get("year", 1)),
                semester=int(row["semester"]),
                strength=int(row["strength"]),
                availability=json.loads(row.get("availability", "{}")),
                subject_requirements=resolved_requirements,
            )
            await validate_section_references(payload, request)
            await ensure_unique_code(repository, payload.code, "Section")
            await repository.create(Section(**payload.model_dump()))
            created += 1
        return {"created": created}

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Supported import types are teachers, subjects, rooms, and sections.",
    )
