"""Excel and PDF exports for timetables."""

from __future__ import annotations

from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Spacer, Table, TableStyle

from app.models.common import TimetableViewMode
from app.models.room import Room
from app.models.section import Section
from app.models.subject import Subject
from app.models.teacher import Teacher
from app.models.timetable import Timetable, TimetableEntry


def _entry_text(
    entry: TimetableEntry,
    sections: dict[str, Section],
    subjects: dict[str, Subject],
    teachers: dict[str, Teacher],
    rooms: dict[str, Room],
) -> str:
    return (
        f"{subjects[entry.subject_id].name}\n"
        f"{sections[entry.section_id].name} | {teachers[entry.teacher_id].name}\n"
        f"{rooms[entry.room_id].name}"
    )


def _find_entry_for_slot(entries: list[TimetableEntry], day: str, slot_index: int) -> tuple[TimetableEntry | None, bool]:
    for entry in entries:
        if entry.day != day:
            continue
        if entry.slot_index == slot_index:
            return entry, True
        if entry.slot_index < slot_index < entry.slot_index + entry.duration:
            return entry, False
    return None, False


def _slot_text(
    entry: TimetableEntry | None,
    is_start: bool,
    sections: dict[str, Section],
    subjects: dict[str, Subject],
    teachers: dict[str, Teacher],
    rooms: dict[str, Room],
) -> str:
    if entry is None:
        return ""
    if is_start:
        return _entry_text(entry, sections, subjects, teachers, rooms)
    return f"Continues\n{subjects[entry.subject_id].name}"


def build_excel_export(
    timetable: Timetable,
    sections: list[Section],
    subjects: list[Subject],
    teachers: list[Teacher],
    rooms: list[Room],
) -> bytes:
    """Export one worksheet per section."""

    workbook = Workbook()
    workbook.remove(workbook.active) # type: ignore
    sections_by_id = {section.id: section for section in sections}
    subjects_by_id = {subject.id: subject for subject in subjects}
    teachers_by_id = {teacher.id: teacher for teacher in teachers}
    rooms_by_id = {room.id: room for room in rooms}

    for section in sections:
        sheet = workbook.create_sheet(title=section.code[:31])
        section_entries = [entry for entry in timetable.entries if entry.section_id == section.id]
        sheet.append(["Slot", *timetable.days])
        for header_cell in sheet[1]:
            header_cell.font = Font(bold=True, color="FFFFFF")
            header_cell.fill = PatternFill("solid", fgColor="1F3C88")
            header_cell.alignment = Alignment(horizontal="center", vertical="center")

        for slot_index, slot_label in enumerate(timetable.slot_labels):
            row = [slot_label]
            for day in timetable.days:
                matching_entry, is_start = _find_entry_for_slot(section_entries, day, slot_index)
                row.append(_slot_text(matching_entry, is_start, sections_by_id, subjects_by_id, teachers_by_id, rooms_by_id))
            sheet.append(row)

        for column in sheet.columns:
            for cell in column:
                cell.alignment = Alignment(wrap_text=True, horizontal="center", vertical="center")
            sheet.column_dimensions[column[0].column_letter].width = 24

    buffer = BytesIO()
    workbook.save(buffer)
    return buffer.getvalue()


def build_pdf_export(
    timetable: Timetable,
    entries: list[TimetableEntry],
    mode: TimetableViewMode,
    reference_name: str,
    sections: dict[str, Section],
    subjects: dict[str, Subject],
    teachers: dict[str, Teacher],
    rooms: dict[str, Room],
) -> bytes:
    """Export a single timetable view as PDF."""

    buffer = BytesIO()
    document = SimpleDocTemplate(buffer, pagesize=landscape(A4))
    table_data = [[f"{mode.value.title()} Timetable: {reference_name}"]]
    table_data.append(["Slot", *timetable.days])

    for slot_index, slot_label in enumerate(timetable.slot_labels):
        row = [slot_label]
        for day in timetable.days:
            matching_entry, is_start = _find_entry_for_slot(entries, day, slot_index)
            row.append(_slot_text(matching_entry, is_start, sections, subjects, teachers, rooms))
        table_data.append(row)

    flowables = [Spacer(1, 12)]
    table = Table(table_data, repeatRows=2)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F3C88")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("SPAN", (0, 0), (-1, 0)),
                ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#DBE4FF")),
                ("GRID", (0, 0), (-1, -1), 0.6, colors.grey),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]
        )
    )
    flowables.append(table) # type: ignore
    document.build(flowables) # type: ignore
    return buffer.getvalue()
    