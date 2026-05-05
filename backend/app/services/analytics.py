"""Analytics builders for generated timetables."""

from __future__ import annotations

from collections import Counter, defaultdict

from app.models.room import Room
from app.models.section import Section
from app.models.teacher import Teacher
from app.models.timetable import AnalyticsSnapshot, RoomUtilizationStat, SectionGapStat, TeacherWorkloadStat, Timetable


def build_analytics(
    timetable: Timetable,
    teachers: list[Teacher],
    rooms: list[Room],
    sections: list[Section],
) -> AnalyticsSnapshot:
    """Create simple analytics for workload, utilization, and section gaps."""

    total_periods = len(timetable.days) * len(timetable.slot_labels)
    teacher_load = Counter()
    room_load = Counter()
    section_day_slots: dict[str, dict[str, set[int]]] = defaultdict(lambda: defaultdict(set))

    for entry in timetable.entries:
        teacher_load[entry.teacher_id] += entry.duration
        room_load[entry.room_id] += entry.duration
        for slot in range(entry.slot_index, entry.slot_index + entry.duration):
            section_day_slots[entry.section_id][entry.day].add(slot)

    teacher_workloads = [
        TeacherWorkloadStat(
            teacher_id=teacher.id,
            teacher_name=teacher.name,
            scheduled_periods=teacher_load[teacher.id],
            max_periods_per_week=teacher.max_periods_per_week,
            utilization_percent=round((teacher_load[teacher.id] / max(teacher.max_periods_per_week, 1)) * 100, 2),
        )
        for teacher in teachers
    ]

    room_utilization = [
        RoomUtilizationStat(
            room_id=room.id,
            room_name=room.name,
            occupied_periods=room_load[room.id],
            total_periods=total_periods,
            utilization_percent=round((room_load[room.id] / max(total_periods, 1)) * 100, 2),
        )
        for room in rooms
    ]

    section_gap_summary: list[SectionGapStat] = []
    for section in sections:
        idle_periods = 0
        occupied_periods = 0
        for day in timetable.days:
            slots = sorted(section_day_slots[section.id].get(day, set()))
            occupied_periods += len(slots)
            if len(slots) >= 2:
                idle_periods += max(slots) - min(slots) + 1 - len(slots)
        section_gap_summary.append(
            SectionGapStat(
                section_id=section.id,
                section_name=section.name,
                total_periods=total_periods,
                occupied_periods=occupied_periods,
                idle_periods=idle_periods,
            )
        )

    return AnalyticsSnapshot(
        teacher_workloads=sorted(teacher_workloads, key=lambda item: item.utilization_percent, reverse=True),
        room_utilization=sorted(room_utilization, key=lambda item: item.utilization_percent, reverse=True),
        section_gap_summary=section_gap_summary,
    )
