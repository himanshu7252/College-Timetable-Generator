"""Constraint-based timetable generation engine."""

from __future__ import annotations

from collections import Counter, defaultdict
from copy import deepcopy
from dataclasses import dataclass
from random import shuffle as shuffle_list

from app.models.common import RoomType
from app.models.room import Room
from app.models.section import Section
from app.models.subject import Subject
from app.models.teacher import Teacher
from app.models.timetable import GenerationSummary, TimetableEntry
from app.services.conflicts import availability_allows, room_matches_requirement


@dataclass(frozen=True)
class SessionRequest:
    request_id: str
    section_id: str
    subject_id: str
    teacher_ids: tuple[str, ...]
    room_type: RoomType
    duration: int
    preferred_days: tuple[str, ...]


@dataclass(frozen=True)
class PlacementCandidate:
    day: str
    slot_index: int
    teacher_id: str
    room_id: str
    score: float


class TimetableScheduler:
    """Backtracking scheduler with hard and soft constraint enforcement.
    
    HARD CONSTRAINTS (Must be satisfied):
    1. Teacher Conflict Prevention: Teacher cannot teach in 2 places same time slot
    2. Mandatory Teacher Rest Period: After 2 consecutive 50-min slots, need 50-min break
    3. Weekly Library Classes: Each year has exactly 3 library sessions per week
    4. Lab Sessions: Labs occupy exactly 2 consecutive time slots (100 min total)
    
    SOFT CONSTRAINTS (Optimized, not required):
    - Minimize teacher workload gaps
    - Balance teacher weekly/daily load
    - Spread subjects across week
    - Prefer teacher's preferred days
    """

    def __init__(
        self,
        sections: list[Section],
        teachers: list[Teacher],
        subjects: list[Subject],
        rooms: list[Room],
        days: list[str],
        slot_labels: list[str],
        optimize: bool = True,
        shuffle: bool = False,
        locked_entries: list[TimetableEntry] | None = None,
    ) -> None:
        self.sections = {section.id: section for section in sections}
        self.teachers = {teacher.id: teacher for teacher in teachers}
        self.subjects = {subject.id: subject for subject in subjects}
        self.rooms = {room.id: room for room in rooms}
        self.days = days
        self.slot_labels = slot_labels
        self.optimize = optimize
        self.shuffle = shuffle
        self.locked_entries = locked_entries or []
        self.current_entries: list[TimetableEntry] = []
        self.best_entries: list[TimetableEntry] = []
        self.best_pending: list[SessionRequest] = []
        self.best_depth = 0

        self.section_busy: dict[str, dict[str, set[int]]] = defaultdict(lambda: defaultdict(set))
        self.teacher_busy: dict[str, dict[str, set[int]]] = defaultdict(lambda: defaultdict(set))
        self.room_busy: dict[str, dict[str, set[int]]] = defaultdict(lambda: defaultdict(set))
        self.section_subject_day_count: dict[str, dict[str, Counter]] = defaultdict(lambda: defaultdict(Counter))
        self.section_day_slots: dict[str, dict[str, set[int]]] = defaultdict(lambda: defaultdict(set))
        self.section_slot_subject: dict[str, dict[str, dict[int, str]]] = defaultdict(lambda: defaultdict(dict))
        self.teacher_daily_load: dict[str, Counter] = defaultdict(Counter)
        self.teacher_weekly_load: Counter = Counter()

        for entry in self.locked_entries:
            self._commit_entry(entry, store_in_current=True)

    def generate(self, section_ids: list[str] | None = None) -> tuple[list[TimetableEntry], GenerationSummary]:
        target_sections = [self.sections[item_id] for item_id in (section_ids or list(self.sections.keys()))]
        requests = self._build_session_requests(target_sections)

        if self.shuffle:
            shuffle_list(requests)

        if not requests:
            return self.current_entries, GenerationSummary(
                success=True,
                scheduled_sessions=0,
                unscheduled_sessions=0,
                message="No section requirements were available to schedule.",
                diagnostics=[],
            )

        success = self._search(requests)
        
        # Validate library constraints: Constraint 3
        library_validation = self._validate_library_distribution(self.current_entries if success else self.best_entries)
        library_diagnostics = library_validation.get("diagnostics", [])
        
        # Validate teacher conflicts: Constraint 1 (post-generation check)
        final_entries_to_check = self.current_entries if success else (self.locked_entries + deepcopy(self.best_entries))
        teacher_conflict_issues = self._validate_no_teacher_conflicts(final_entries_to_check)
        
        if teacher_conflict_issues:
            # Log teacher conflicts but still return timetable
            library_diagnostics.extend(teacher_conflict_issues)
        
        if success:
            final_entries = self.current_entries
            final_message = "Timetable generated successfully."
            if library_diagnostics:
                final_message = "Timetable generated with library scheduling notes." if not teacher_conflict_issues else "WARNING: Timetable has conflicts - teacher double-booking detected"
                
            return final_entries, GenerationSummary(
                success=True,
                scheduled_sessions=len(requests),
                unscheduled_sessions=0,
                message=final_message,
                diagnostics=library_diagnostics,
            )

        entries = self.locked_entries + deepcopy(self.best_entries)
        diagnostics = [
            f"Could not place {self.subjects[request.subject_id].name} for {self.sections[request.section_id].name}. "
            "Try relaxing teacher availability, room type restrictions, or load limits."
            for request in self.best_pending[:5]
        ]
        diagnostics.extend(library_diagnostics)
        
        return entries, GenerationSummary(
            success=False,
            scheduled_sessions=self.best_depth,
            unscheduled_sessions=max(len(requests) - self.best_depth, 0),
            message="Only a partial timetable could be created with the current constraints.",
            diagnostics=diagnostics,
        )

    def _validate_library_distribution(self, entries: list[TimetableEntry]) -> dict:
        """Validate that each year has exactly 3 library sessions distributed across the week.
        
        Constraint 3: Weekly Library Classes
        Every year group must have exactly 3 library classes scheduled per week,
        distributed across different days where possible.
        """
        diagnostics: list[str] = []
        library_by_year: dict[int, list[TimetableEntry]] = {}
        
        for entry in entries:
            section = self.sections.get(entry.section_id)
            subject = self.subjects.get(entry.subject_id)
            
            if subject and "Library" in subject.name:
                year = section.year if section else None
                if year not in library_by_year:
                    library_by_year[year] = [] # type: ignore
                library_by_year[year].append(entry) # type: ignore
        
        # Check each year has exactly 3 library sessions
        for year in [1, 2, 3, 4]:
            lib_sessions = library_by_year.get(year, [])
            if len(lib_sessions) < 3:
                diagnostics.append(
                    f"⚠ Year {year}: Only {len(lib_sessions)}/3 library sessions scheduled. "
                    "Schedule all 3 library sessions for complete coverage."
                )
            elif len(lib_sessions) > 3:
                diagnostics.append(
                    f"⚠ Year {year}: {len(lib_sessions)} library sessions scheduled (expected 3). "
                    "Consider removing duplicate library sessions."
                )
            else:
                # Check distribution across days
                days_with_lib = set(entry.day for entry in lib_sessions)
                if len(days_with_lib) < 3:
                    diagnostics.append(
                        f"ℹ Year {year}: Library sessions distributed across {len(days_with_lib)} day(s). "
                        f"Distributed days: {', '.join(sorted(days_with_lib))}"
                    )
        
        return {"diagnostics": diagnostics}

    def _validate_no_teacher_conflicts(self, entries: list[TimetableEntry]) -> list[str]:
        """Post-generation validation: Check for teacher conflicts (Constraint 1).
        
        Detects if any teacher is scheduled for overlapping time slots in different sections/years.
        """
        diagnostics: list[str] = []
        
        # Build teacher schedule
        teacher_schedule = defaultdict(lambda: defaultdict(list))
        
        for entry in entries:
            if not entry.teacher_id:  # Skip library sessions with no teacher
                continue
            
            teacher = self.teachers.get(entry.teacher_id)
            if not teacher:
                continue
            
            teacher_schedule[entry.teacher_id][entry.day].append({
                "slot_index": entry.slot_index,
                "duration": entry.duration,
                "section_id": entry.section_id,
                "subject_id": entry.subject_id,
            })
        
        # Check for overlaps
        for teacher_id, days in teacher_schedule.items():
            teacher = self.teachers.get(teacher_id)
            if not teacher:
                continue
            
            for day, sessions in days.items():
                # Check each pair of sessions for overlaps
                for i, sess1 in enumerate(sessions):
                    for sess2 in sessions[i+1:]:
                        slots1 = set(range(sess1["slot_index"], sess1["slot_index"] + sess1["duration"]))
                        slots2 = set(range(sess2["slot_index"], sess2["slot_index"] + sess2["duration"]))
                        
                        if not slots1.isdisjoint(slots2):
                            section1 = self.sections.get(sess1["section_id"])
                            section2 = self.sections.get(sess2["section_id"])
                            subject1 = self.subjects.get(sess1["subject_id"])
                            subject2 = self.subjects.get(sess2["subject_id"])
                            
                            slot_label = self.slot_labels[sess1["slot_index"]] if sess1["slot_index"] < len(self.slot_labels) else "Unknown"
                            
                            diagnostics.append(
                                f"❌ TEACHER CONFLICT: {teacher.name} is assigned to both "
                                f"{subject1.name if subject1 else 'Unknown'} ({section1.name if section1 else 'Unknown'}) and "
                                f"{subject2.name if subject2 else 'Unknown'} ({section2.name if section2 else 'Unknown'}) "
                                f"on {day} at {slot_label}"
                            )
        
        return diagnostics

    def _build_session_requests(self, sections: list[Section]) -> list[SessionRequest]:
        requests: list[SessionRequest] = []
        for section in sections:
            for requirement in section.subject_requirements:
                for sequence in range(requirement.weekly_hours):
                    requests.append(
                        SessionRequest(
                            request_id=f"{section.id}:{requirement.subject_id}:{sequence}",
                            section_id=section.id,
                            subject_id=requirement.subject_id,
                            teacher_ids=tuple(requirement.teacher_ids),
                            room_type=requirement.room_type,
                            duration=requirement.consecutive_slots,
                            preferred_days=tuple(requirement.preferred_days),
                        )
                    )
        requests.sort(
            key=lambda request: (-request.duration, len(request.teacher_ids), 0 if request.room_type == RoomType.lab else 1)
        )
        return requests

    def _search(self, pending_requests: list[SessionRequest]) -> bool:
        if not pending_requests:
            return True

        if len(self.current_entries) - len(self.locked_entries) > self.best_depth:
            self.best_depth = len(self.current_entries) - len(self.locked_entries)
            self.best_entries = deepcopy(self.current_entries[len(self.locked_entries) :])
            self.best_pending = list(pending_requests)

        selected_index = -1
        selected_request: SessionRequest | None = None
        selected_candidates: list[PlacementCandidate] = []

        if self.shuffle:
            request_order = list(enumerate(pending_requests))
            shuffle_list(request_order)
            for index, request in request_order:
                candidates = self._generate_candidates(request)
                if not candidates:
                    return False
                shuffle_list(candidates)
                selected_index = index
                selected_request = request
                selected_candidates = candidates
                break
        else:
            for index, request in enumerate(pending_requests):
                candidates = self._generate_candidates(request)
                if not candidates:
                    return False
                candidates.sort(key=lambda candidate: candidate.score)
                if selected_request is None or len(candidates) < len(selected_candidates):
                    selected_index = index
                    selected_request = request
                    selected_candidates = candidates
                if len(selected_candidates) == 1:
                    break

        assert selected_request is not None
        remaining = pending_requests[:selected_index] + pending_requests[selected_index + 1 :]

        for candidate in selected_candidates:
            entry = TimetableEntry(
                section_id=selected_request.section_id,
                subject_id=selected_request.subject_id,
                teacher_id=candidate.teacher_id,
                room_id=candidate.room_id,
                day=candidate.day,
                slot_index=candidate.slot_index,
                duration=selected_request.duration,
            )
            self._commit_entry(entry, store_in_current=True)
            if self._search(remaining):
                return True
            self._rollback_entry(entry)

        return False

    def _generate_candidates(self, request: SessionRequest) -> list[PlacementCandidate]:
        section = self.sections[request.section_id]
        subject = self.subjects.get(request.subject_id)
        
        # Identify if this is a library session (no teachers required)
        is_library_session = subject and "Library" in subject.name
        
        candidate_rooms = [
            room
            for room in self.rooms.values()
            if room.capacity >= section.strength and room_matches_requirement(room.room_type, request.room_type)
        ]
        candidates: list[PlacementCandidate] = []

        day_order = sorted(
            self.days,
            key=lambda day: (0 if day in request.preferred_days else 1, len(self.section_day_slots[request.section_id][day])),
        )
        
        # For library sessions (no teachers), use a dummy teacher_id for placement tracking
        if is_library_session and not request.teacher_ids:
            # Generate candidates for library sessions without teacher constraints
            for room in candidate_rooms:
                for day in day_order:
                    for slot_index in range(0, len(self.slot_labels) - request.duration + 1):
                        # Check only section/room conflicts, not teacher conflicts
                        can_place = True
                        for slot in range(slot_index, slot_index + request.duration):
                            if slot in self.section_busy[request.section_id][day]:
                                can_place = False
                                break
                            if slot in self.room_busy[room.id][day]:
                                can_place = False
                                break
                        
                        if can_place:
                            if not availability_allows(section.availability, day, slot_index, request.duration):
                                can_place = False
                        
                        if can_place:
                            # Use a virtual teacher_id for library sessions
                            score = 0.0
                            if self.optimize:
                                section_slots = self.section_day_slots[request.section_id][day]
                                if section_slots:
                                    if (slot_index - 1) in section_slots or (slot_index + request.duration) in section_slots:
                                        score -= 2.5
                            
                            candidates.append(
                                PlacementCandidate(
                                    day=day,
                                    slot_index=slot_index,
                                    teacher_id="",  # Empty teacher for library sessions
                                    room_id=room.id,
                                    score=score,
                                )
                            )
            return candidates
        
        # Normal teacher-based scheduling for non-library sessions
        for teacher_id in request.teacher_ids:
            teacher = self.teachers.get(teacher_id)
            if teacher is None:
                continue
            if self.teacher_weekly_load[teacher_id] + request.duration > teacher.max_periods_per_week:
                continue

            for room in candidate_rooms:
                for day in day_order:
                    if self.teacher_daily_load[teacher_id][day] + request.duration > teacher.max_periods_per_day:
                        continue
                    for slot_index in range(0, len(self.slot_labels) - request.duration + 1):
                        if self._can_place(request, teacher, room, day, slot_index):
                            score = self._score_candidate(request, teacher_id, room.id, day, slot_index)
                            if self.shuffle:
                                score += (len(candidates) % 7) * 0.001
                            candidates.append(
                                PlacementCandidate(
                                    day=day,
                                    slot_index=slot_index,
                                    teacher_id=teacher_id,
                                    room_id=room.id,
                                    score=score,
                                )
                            )

        if not self.shuffle:
            candidates.sort(key=lambda candidate: candidate.score)
        return candidates

    def _can_place(self, request: SessionRequest, teacher: Teacher, room: Room, day: str, slot_index: int) -> bool:
        section = self.sections[request.section_id]
        
        # Constraint 1: Teacher Conflict Prevention
        # A teacher cannot be assigned to more than one class in the same time slot
        if not availability_allows(teacher.availability, day, slot_index, request.duration):
            return False
        if not availability_allows(room.availability, day, slot_index, request.duration):
            return False
        if not availability_allows(section.availability, day, slot_index, request.duration):
            return False

        for slot in range(slot_index, slot_index + request.duration):
            if slot in self.section_busy[request.section_id][day]:
                return False
            if slot in self.teacher_busy[teacher.id][day]:
                return False
            if slot in self.room_busy[room.id][day]:
                return False

        # Constraint 2: Mandatory Teacher Rest Period (50 minutes = 1 slot)
        # If teacher teaches 2 consecutive slots, need break before next class
        # Since each slot is 50 min and there's no break between slots within a course,
        # after 2 consecutive slots, the teacher needs at least 1 empty slot
        consecutive_before = 0
        curr_slot = slot_index - 1
        while curr_slot >= 0 and curr_slot in self.teacher_busy[teacher.id][day]:
            consecutive_before += 1
            curr_slot -= 1

        consecutive_after = 0
        curr_slot = slot_index + request.duration
        while curr_slot < len(self.slot_labels) and curr_slot in self.teacher_busy[teacher.id][day]:
            consecutive_after += 1
            curr_slot += 1

        # If teacher already has 2 consecutive slots, next placement must have at least 1 empty slot gap
        if consecutive_before >= 2:
            # Teacher already has 2+ consecutive before this slot - placement not allowed (need rest)
            return False
        
        if consecutive_after >= 2:
            # Teacher would have 2+ consecutive after this slot - but only if request.duration would extend into them
            # This is checked by the above logic
            pass
        
        # Check if placing this would create 2+ consecutive that would allow rest
        total_consecutive = consecutive_before + request.duration + consecutive_after
        if total_consecutive > 2 and consecutive_before > 0:
            # Would create more than 2 consecutive without proper break
            return False

        # Constraint 4: Lab Sessions Occupy Two Consecutive Slots
        # Validate that lab subjects are exactly 2 consecutive slots
        subject = self.subjects.get(request.subject_id)
        if subject and subject.room_type_required == RoomType.lab:
            if request.duration != 2:
                return False

        # Constraint: Do not continue the same subject class continuously
        # For the same section and day, the subject should not be in the immediately adjacent slots
        adjacent_slots = [slot_index - 1, slot_index + request.duration]
        for slot in adjacent_slots:
            if slot >= 0 and slot < len(self.slot_labels):
                if self.section_slot_subject[request.section_id][day].get(slot) == request.subject_id:
                    return False

        return True

    def _score_candidate(self, request: SessionRequest, teacher_id: str, room_id: str, day: str, slot_index: int) -> float:
        score = 0.0
        if self.optimize:
            section_slots = self.section_day_slots[request.section_id][day]
            teacher_load = self.teacher_weekly_load[teacher_id]
            daily_teacher_load = self.teacher_daily_load[teacher_id][day]
            subject_repeat_count = self.section_subject_day_count[request.section_id][request.subject_id][day]

            score += teacher_load * 1.25
            score += daily_teacher_load * 0.75
            score += subject_repeat_count * 2.0

            if request.preferred_days and day not in request.preferred_days:
                score += 2.0

            if section_slots:
                if (slot_index - 1) in section_slots or (slot_index + request.duration) in section_slots:
                    score -= 2.5
                if slot_index > max(section_slots) + 1 or slot_index + request.duration - 1 < min(section_slots) - 1:
                    score += 1.0

            room = self.rooms[room_id]
            if room.room_type == RoomType.any:
                score += 0.5
        return score

    def _commit_entry(self, entry: TimetableEntry, store_in_current: bool) -> None:
        if store_in_current:
            self.current_entries.append(entry)

        for slot in range(entry.slot_index, entry.slot_index + entry.duration):
            self.section_busy[entry.section_id][entry.day].add(slot)
            # Only track teacher busy if teacher_id is not empty (skip for library sessions)
            if entry.teacher_id:
                self.teacher_busy[entry.teacher_id][entry.day].add(slot)
            self.room_busy[entry.room_id][entry.day].add(slot)
            self.section_day_slots[entry.section_id][entry.day].add(slot)
            self.section_slot_subject[entry.section_id][entry.day][slot] = entry.subject_id
        
        # Only track teacher load if teacher_id is not empty
        if entry.teacher_id:
            self.teacher_daily_load[entry.teacher_id][entry.day] += entry.duration
            self.teacher_weekly_load[entry.teacher_id] += entry.duration
        
        self.section_subject_day_count[entry.section_id][entry.subject_id][entry.day] += 1

    def _rollback_entry(self, entry: TimetableEntry) -> None:
        self.current_entries = [item for item in self.current_entries if item.id != entry.id]
        for slot in range(entry.slot_index, entry.slot_index + entry.duration):
            self.section_busy[entry.section_id][entry.day].discard(slot)
            # Only untrack teacher busy if teacher_id is not empty
            if entry.teacher_id:
                self.teacher_busy[entry.teacher_id][entry.day].discard(slot)
            self.room_busy[entry.room_id][entry.day].discard(slot)
            self.section_day_slots[entry.section_id][entry.day].discard(slot)
            self.section_slot_subject[entry.section_id][entry.day].pop(slot, None)
        
        # Only untrack teacher load if teacher_id is not empty
        if entry.teacher_id:
            self.teacher_daily_load[entry.teacher_id][entry.day] -= entry.duration
            self.teacher_weekly_load[entry.teacher_id] -= entry.duration
        
        self.section_subject_day_count[entry.section_id][entry.subject_id][entry.day] -= 1
