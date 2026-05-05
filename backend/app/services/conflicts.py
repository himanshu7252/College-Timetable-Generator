"""Conflict detection helpers."""

from __future__ import annotations

from collections import Counter, defaultdict

from app.models.common import ConflictDetail, RoomType
from app.models.room import Room
from app.models.section import Section
from app.models.teacher import Teacher
from app.models.timetable import TimetableEntry


def slot_range(slot_index: int, duration: int) -> range:
    return range(slot_index, slot_index + duration)


def availability_allows(availability: dict[str, list[int]], day: str, slot_index: int, duration: int) -> bool:
    if not availability:
        return True
    allowed_slots = set(availability.get(day, []))
    return all(slot in allowed_slots for slot in slot_range(slot_index, duration))


def entries_overlap(first: TimetableEntry, second: TimetableEntry) -> bool:
    if first.day != second.day:
        return False
    first_slots = set(slot_range(first.slot_index, first.duration))
    second_slots = set(slot_range(second.slot_index, second.duration))
    return not first_slots.isdisjoint(second_slots)


def room_matches_requirement(room_type: RoomType, required_room_type: RoomType) -> bool:
    if required_room_type == RoomType.any:
        return True
    if room_type == required_room_type:
        return True
    return room_type == RoomType.any


def build_requirement_index(section: Section) -> dict[str, dict]:
    return {requirement.subject_id: requirement.model_dump(mode="python") for requirement in section.subject_requirements}


class ConflictReport:
    """Comprehensive conflict detection for timetables."""
    
    def __init__(self):
        self.teacher_conflicts = []  # Cross-year and same-slot conflicts
        self.rest_violations = []    # Teacher rest period violations
        self.room_conflicts = []     # Room double-booking
        self.section_conflicts = []  # Section double-booking
        self.library_issues = []     # Library room/teacher issues
        
    def add_teacher_conflict(self, teacher_name: str, subject1: str, section1: str, day: str, time: str, 
                           subject2: str, section2: str, message: str):
        self.teacher_conflicts.append({
            "teacher": teacher_name,
            "subject1": subject1,
            "section1": section1,
            "subject2": subject2,
            "section2": section2,
            "day": day,
            "time": time,
            "message": message
        })
    
    def add_rest_violation(self, teacher_name: str, day: str, slots: str, message: str):
        self.rest_violations.append({
            "teacher": teacher_name,
            "day": day,
            "slots": slots,
            "message": message
        })
    
    def to_dict(self):
        return {
            "teacher_conflicts": len(self.teacher_conflicts),
            "rest_violations": len(self.rest_violations),
            "room_conflicts": len(self.room_conflicts),
            "section_conflicts": len(self.section_conflicts),
            "library_issues": len(self.library_issues),
            "total": sum([len(self.teacher_conflicts), len(self.rest_violations), 
                         len(self.room_conflicts), len(self.section_conflicts), len(self.library_issues)]),
            "details": {
                "teacher_conflicts": self.teacher_conflicts,
                "rest_violations": self.rest_violations,
                "room_conflicts": self.room_conflicts,
                "section_conflicts": self.section_conflicts,
                "library_issues": self.library_issues,
            }
        }


def detect_cross_year_teacher_conflicts(
    entries: list[TimetableEntry],
    teachers_by_id: dict[str, Teacher],
    sections_by_id: dict[str, Section],
    subjects_by_id: dict[str, any], # type: ignore
    slot_labels: list[str],
) -> ConflictReport:
    """Detect teacher conflicts across different years/sections."""
    
    report = ConflictReport()
    
    # Build teacher schedule: teacher_id -> day -> [(slot_index, duration, section_id, subject_id)]
    teacher_schedule = defaultdict(lambda: defaultdict(list))
    
    for entry in entries:
        if not entry.teacher_id:  # Skip library sessions with no teacher
            continue
        
        teacher_schedule[entry.teacher_id][entry.day].append({
            "slot_index": entry.slot_index,
            "duration": entry.duration,
            "section_id": entry.section_id,
            "subject_id": entry.subject_id,
            "room_id": entry.room_id,
        })
    
    # Check for overlaps per teacher per day
    for teacher_id, days in teacher_schedule.items():
        teacher = teachers_by_id.get(teacher_id)
        if not teacher:
            continue
        
        for day, sessions in days.items():
            # Check each pair of sessions for overlaps
            for i, sess1 in enumerate(sessions):
                for sess2 in sessions[i+1:]:
                    # Check if they overlap
                    slots1 = set(slot_range(sess1["slot_index"], sess1["duration"]))
                    slots2 = set(slot_range(sess2["slot_index"], sess2["duration"]))
                    
                    if not slots1.isdisjoint(slots2):
                        section1 = sections_by_id.get(sess1["section_id"])
                        section2 = sections_by_id.get(sess2["section_id"])
                        
                        subject1_name = subjects_by_id.get(sess1["subject_id"], {}).get("name", "Unknown")
                        subject2_name = subjects_by_id.get(sess2["subject_id"], {}).get("name", "Unknown")
                        
                        slot1_label = slot_labels[sess1["slot_index"]] if sess1["slot_index"] < len(slot_labels) else "Unknown"
                        
                        section1_name = section1.name if section1 else "Unknown"
                        section2_name = section2.name if section2 else "Unknown"
                        
                        report.add_teacher_conflict(
                            teacher.name,
                            subject1_name,
                            section1_name,
                            day,
                            slot1_label,
                            subject2_name,
                            section2_name,
                            f"Teacher {teacher.name} is assigned to both {subject1_name} ({section1_name}) and {subject2_name} ({section2_name}) at the same time"
                        )
    
    return report


def validate_entry(
    candidate: TimetableEntry,
    all_entries: list[TimetableEntry],
    teachers_by_id: dict[str, Teacher],
    rooms_by_id: dict[str, Room],
    sections_by_id: dict[str, Section],
    slot_count: int,
) -> list[ConflictDetail]:
    """Return every rule violation for a proposed timetable entry."""

    conflicts: list[ConflictDetail] = []

    if candidate.slot_index + candidate.duration > slot_count:
        conflicts.append(
            ConflictDetail(type="rule", message="The class extends beyond the number of daily slots.", entry_id=candidate.id)
        )
        return conflicts

    # For library sessions (empty teacher_id), teacher may not exist
    is_library_session = candidate.teacher_id == ""
    
    teacher = teachers_by_id.get(candidate.teacher_id) if not is_library_session else None
    room = rooms_by_id.get(candidate.room_id)
    section = sections_by_id.get(candidate.section_id)

    if (not is_library_session and teacher is None) or room is None or section is None:
        conflicts.append(
            ConflictDetail(type="rule", message="The selected teacher, room, or section does not exist.", entry_id=candidate.id)
        )
        return conflicts

    requirement = build_requirement_index(section).get(candidate.subject_id)
    if requirement is None:
        conflicts.append(
            ConflictDetail(type="rule", message="The selected subject is not part of this section.", entry_id=candidate.id)
        )
        return conflicts

    # For library sessions, teacher_ids should be empty
    if is_library_session:
        if requirement["teacher_ids"]:  # Library session should have no teachers
            conflicts.append(
                ConflictDetail(
                    type="rule",
                    message="Library session should not have teachers assigned.",
                    entry_id=candidate.id,
                )
            )
    else:
        # For regular sessions, teacher must be in the requirement list
        if candidate.teacher_id not in requirement["teacher_ids"]:
            conflicts.append(
                ConflictDetail(
                    type="rule",
                    message="The selected teacher is not assigned to teach this subject for the section.",
                    entry_id=candidate.id,
                )
            )

    required_room_type = RoomType(requirement["room_type"])
    if not room_matches_requirement(room.room_type, required_room_type):
        conflicts.append(
            ConflictDetail(
                type="room",
                message=f"Room '{room.name}' is incompatible with required room type '{required_room_type.value}'.",
                entry_id=candidate.id,
            )
        )

    if room.capacity < section.strength:
        conflicts.append(
            ConflictDetail(
                type="room",
                message=f"Room '{room.name}' capacity is lower than the section strength.",
                entry_id=candidate.id,
            )
        )

    if not availability_allows(room.availability, candidate.day, candidate.slot_index, candidate.duration):
        conflicts.append(
            ConflictDetail(
                type="availability",
                message=f"Room '{room.name}' is unavailable for the chosen slot.",
                entry_id=candidate.id,
            )
        )

    if not availability_allows(section.availability, candidate.day, candidate.slot_index, candidate.duration):
        conflicts.append(
            ConflictDetail(
                type="availability",
                message=f"Section '{section.name}' is unavailable for the chosen slot.",
                entry_id=candidate.id,
            )
        )

    # Only check teacher constraints for non-library sessions
    if not is_library_session and teacher is not None:
        if not availability_allows(teacher.availability, candidate.day, candidate.slot_index, candidate.duration):
            conflicts.append(
                ConflictDetail(
                    type="availability",
                    message=f"Teacher '{teacher.name}' is unavailable for the chosen slot.",
                    entry_id=candidate.id,
                )
            )

        teacher_daily_load = Counter()
        teacher_weekly_load = Counter()
        for entry in all_entries:
            if entry.id == candidate.id:
                continue
            if entry.teacher_id == candidate.teacher_id:
                teacher_daily_load[(entry.teacher_id, entry.day)] += entry.duration
                teacher_weekly_load[entry.teacher_id] += entry.duration
            if entries_overlap(candidate, entry):
                if entry.teacher_id == candidate.teacher_id:
                    conflicts.append(
                        ConflictDetail(
                            type="teacher",
                            message="Teacher conflict detected: another class already uses this teacher in the same slot.",
                            entry_id=entry.id,
                        )
                    )
                if entry.room_id == candidate.room_id:
                    conflicts.append(
                        ConflictDetail(
                            type="room",
                            message="Room conflict detected: another class already uses this room in the same slot.",
                            entry_id=entry.id,
                        )
                    )
                if entry.section_id == candidate.section_id:
                    conflicts.append(
                        ConflictDetail(
                            type="section",
                            message="Section conflict detected: another class already exists in the same slot.",
                            entry_id=entry.id,
                        )
                    )

        if teacher_daily_load[(candidate.teacher_id, candidate.day)] + candidate.duration > teacher.max_periods_per_day:
            conflicts.append(
                ConflictDetail(
                    type="teacher",
                    message=f"Teacher '{teacher.name}' would exceed the daily teaching limit.",
                    entry_id=candidate.id,
                )
            )

        if teacher_weekly_load[candidate.teacher_id] + candidate.duration > teacher.max_periods_per_week:
            conflicts.append(
                ConflictDetail(
                    type="teacher",
                    message=f"Teacher '{teacher.name}' would exceed the weekly teaching limit.",
                    entry_id=candidate.id,
                )
            )
    else:
        # For library sessions, check non-teacher overlaps
        for entry in all_entries:
            if entry.id == candidate.id:
                continue
            if entries_overlap(candidate, entry):
                if entry.room_id == candidate.room_id:
                    conflicts.append(
                        ConflictDetail(
                            type="room",
                            message="Room conflict detected: another class already uses this room in the same slot.",
                            entry_id=entry.id,
                        )
                    )
                if entry.section_id == candidate.section_id:
                    conflicts.append(
                        ConflictDetail(
                            type="section",
                            message="Section conflict detected: another class already exists in the same slot.",
                            entry_id=entry.id,
                        )
                    )

    return conflicts


def detect_conflicts(
    entries: list[TimetableEntry],
    teachers_by_id: dict[str, Teacher],
    rooms_by_id: dict[str, Room],
    sections_by_id: dict[str, Section],
    slot_count: int,
) -> list[ConflictDetail]:
    """Run validation against a timetable and return all discovered conflicts."""

    conflicts: list[ConflictDetail] = []
    for entry in entries:
        conflicts.extend(validate_entry(entry, entries, teachers_by_id, rooms_by_id, sections_by_id, slot_count))

    seen: set[tuple[str, str, str | None]] = set()
    unique_conflicts: list[ConflictDetail] = []
    for conflict in conflicts:
        key = (conflict.type, conflict.message, conflict.entry_id)
        if key not in seen:
            seen.add(key)
            unique_conflicts.append(conflict)
    return unique_conflicts
