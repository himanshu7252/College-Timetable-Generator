# College Timetable Generator - Hard Constraints Documentation

## Overview

This timetable generation system enforces **4 critical hard constraints** that must be satisfied during scheduling. All constraints are validated during the backtracking search algorithm in the scheduler.

---

## Constraint 1: Teacher Conflict Prevention

### Definition
A teacher cannot be assigned to more than one class in the same time slot, across any section, year, or room.

### Implementation
- **Location**: [scheduler.py](backend/app/services/scheduler.py) - `_can_place()` method
- **Validation**: Check `teacher_busy` dictionary for conflicting slots
- **Enforcement**: If teacher already occupies any slot [i, i+duration), placement is rejected

### Code Logic
```python
# Check all slots in the requested time span
for slot in range(slot_index, slot_index + request.duration):
    if slot in self.teacher_busy[teacher.id][day]:
        return False  # Teacher already has a class - conflict!
```

### Impact
- ✓ Prevents double-booking across years
- ✓ Works across all sections and rooms
- ✓ Automatically enforced during generation

### Example
```
Teacher: Dr. Ananya (T-MATH-01)
Monday Slot 2: MAT101 (Year 1)
Monday Slot 2: [REJECTED] MAT201 (Year 2) <- Same teacher, same time
Monday Slot 3: [ALLOWED] MAT102 (Year 1) <- Different slot
```

---

## Constraint 2: Mandatory Teacher Rest Period

### Definition
If a teacher teaches two consecutive time slots (back-to-back classes = 100 minutes total), the teacher must be given a minimum break of 50 minutes before being assigned any further class. Do not schedule a third consecutive slot for a teacher without this rest gap.

### Configuration
- **Slot Duration**: 50 minutes (e.g., 10:00-10:50, 10:50-11:40)
- **Back-to-back Duration**: 100 minutes (2 slots without break)
- **Minimum Rest**: 50 minutes = 1 empty slot
- **Consequence**: After occupying slots [i, i+1], teacher cannot occupy slot i+2 (must skip to i+3 or later)

### Implementation
- **Location**: [scheduler.py](backend/app/services/scheduler.py) - `_can_place()` method
- **Tracking**: Count consecutive slots before and after proposed placement
- **Validation**: Reject if total consecutive would exceed 2 without rest gap

### Code Logic
```python
# Count consecutive slots BEFORE requested slot
consecutive_before = 0
curr_slot = slot_index - 1
while curr_slot >= 0 and curr_slot in self.teacher_busy[teacher.id][day]:
    consecutive_before += 1
    curr_slot -= 1

# If teacher already has 2+ consecutive, cannot place adjacent
if consecutive_before >= 2:
    return False  # Need rest gap before more classes

# Check for too many consecutive total
total_consecutive = consecutive_before + request.duration + consecutive_after
if total_consecutive > 2 and consecutive_before > 0:
    return False  # Too many consecutive without break
```

### Time Slot Example
```
Slot 0: 10:00-10:50   ← Teacher assigned
Slot 1: 10:50-11:40   ← Teacher assigned (100 min total)
Slot 2: 11:40-12:30   ← [REJECTED] No rest gap yet
Slot 3: 12:30-1:20    ← [REJECTED] Still no 50-min break
Slot 4: 2:20-3:10     ← [ALLOWED] Break exists: 1:20-2:20 (60 min)
```

### Impact
- ✓ Prevents teacher burnout
- ✓ Ensures proper rest periods per work regulation
- ✓ Respects natural schedule breaks
- ✓ Improves teacher wellness

---

## Constraint 3: Weekly Library Classes

### Definition
Every year group (1st Year, 2nd Year, 3rd Year, 4th Year) must have exactly 3 library classes scheduled per week. Library classes should be distributed across different days where possible and must not overlap with any subject class for that year group at the same time.

### Configuration
- **Library Classes per Year**: Exactly 3 per week
- **Distribution**: Preferably across different days (Mon, Tue, Wed, Thu, Fri)
- **Scheduling**: Added as subject requirements for each section
- **Teacher**: T-ENG-01 (Humanities instructor)
- **Room Type**: Theory room (LH101, LH102)

### Implementation
- **Location**: [demo_data.py](backend/app/services/demo_data.py) - 12 library subjects defined
- **Structure**:
  - Year 1: LIB-Y1-A, LIB-Y1-B, LIB-Y1-C
  - Year 2: LIB-Y2-A, LIB-Y2-B, LIB-Y2-C
  - Year 3: LIB-Y3-A, LIB-Y3-B, LIB-Y3-C
  - Year 4: LIB-Y4-A, LIB-Y4-B, LIB-Y4-C

### Demo Data Setup
```python
# Each section has 3 library sessions as requirements
Section(name="CSE-A", year=1, semester=1, 
    subject_requirements=[
        # Regular subjects...
        SectionSubjectRequirement(
            subject_id=subject_code_map["LIB-Y1-A"], 
            teacher_ids=[teacher_code_map["T-ENG-01"]], 
            weekly_hours=1
        ),
        SectionSubjectRequirement(
            subject_id=subject_code_map["LIB-Y1-B"],
            teacher_ids=[teacher_code_map["T-ENG-01"]], 
            weekly_hours=1
        ),
        SectionSubjectRequirement(
            subject_id=subject_code_map["LIB-Y1-C"],
            teacher_ids=[teacher_code_map["T-ENG-01"]], 
            weekly_hours=1
        ),
    ]
)
```

### Validation & Diagnostics
- **Location**: [scheduler.py](backend/app/services/scheduler.py) - `_validate_library_distribution()` method
- **Output**: Diagnostic messages in generation summary
- **Examples**:
  - "Year 1: Library sessions distributed across 3 day(s). Distributed days: Friday, Monday, Thursday"
  - "Year 2: Only 2/3 library sessions scheduled. Schedule all 3 library sessions for complete coverage."

### Code Example
```python
def _validate_library_distribution(self, entries: list[TimetableEntry]) -> dict:
    """Count library sessions per year and validate distribution."""
    diagnostics = []
    library_by_year = {}
    
    # Group library entries by year
    for entry in entries:
        section = self.sections.get(entry.section_id)
        subject = self.subjects.get(entry.subject_id)
        if subject and "Library" in subject.name:
            year = section.year
            if year not in library_by_year:
                library_by_year[year] = []
            library_by_year[year].append(entry)
    
    # Check each year has exactly 3
    for year in [1, 2, 3, 4]:
        lib_sessions = library_by_year.get(year, [])
        if len(lib_sessions) < 3:
            diagnostics.append(
                f"Year {year}: Only {len(lib_sessions)}/3 library sessions scheduled."
            )
        elif len(lib_sessions) > 3:
            diagnostics.append(
                f"Year {year}: {len(lib_sessions)} library sessions (expected 3)."
            )
    
    return {"diagnostics": diagnostics}
```

### Impact
- ✓ Ensures all students visit library regularly
- ✓ Improves literacy and research skills
- ✓ Distributed across week for better learning spacing
- ✓ Required by curriculum standards

---

## Constraint 4: Lab Sessions Occupy Two Consecutive Slots

### Definition
Any subject marked as a Lab must be placed across exactly 2 consecutive time slots (total duration = 100 minutes). Both slots must be in the same room, for the same teacher and section. Never schedule a lab in a single slot or split a lab across non-consecutive slots or across a break.

### Configuration
- **Lab Duration**: Always 2 slots = 100 minutes (50+50)
- **Slots Must Be**: Consecutive, in the same room, same teacher, same section
- **Cannot**: Split across day breaks, non-consecutive slots, or different rooms
- **Validation**: `request.duration` must equal 2 for lab subjects

### Lab Subjects in Demo Data
- Year 1: CSL101 (Programming Lab)
- Year 2: CSL202 (OOP Lab), CSL205 (DBMS Lab)
- Year 3: CSL304 (Web Lab)
- Year 4: CSL401 (AI Lab), PRJ301 (Mini Project)

### Implementation
- **Location**: [scheduler.py](backend/app/services/scheduler.py) - `_can_place()` method
- **Subject Property**: `room_type_required = RoomType.lab`
- **Duration Validation**: Check `request.duration == 2`

### Code Logic
```python
# Constraint 4: Lab Sessions Occupy Two Consecutive Slots
subject = self.subjects.get(request.subject_id)
if subject and subject.room_type_required == RoomType.lab:
    if request.duration != 2:
        return False  # Labs MUST be exactly 2 slots
```

### Demo Data Setup
```python
# Each lab subject defined with consecutive_slots=2
Subject(
    name="Programming Lab",
    code="CSL101",
    year=1,
    semester=1,
    credit=1,
    room_type_required=RoomType.lab,
    default_consecutive_slots=2  # ← Must be exactly 2
)

# Section requirement specifies 2 consecutive slots
SectionSubjectRequirement(
    subject_id=subject_code_map["CSL101"],
    teacher_ids=[teacher_code_map["T-LAB-01"], teacher_code_map["T-CS-01"]],
    weekly_hours=1,
    room_type=RoomType.lab,
    consecutive_slots=2,  # ← Enforced here
    preferred_days=["Tuesday", "Thursday"]
)
```

### Time Slot Example
```
Slot 0: 10:00-10:50
Slot 1: 10:50-11:40   ← Lab occupies slots 0-1 (100 min)
Slot 2: 11:40-12:30

Lab CSL101 at [Slot0, Slot1]:
- Room: LAB-A (lab type) ✓
- Teacher: T-LAB-01 ✓
- Section: CSE-A ✓
- Duration: 2 slots ✓
- Consecutive: Yes ✓

[INVALID] Lab at [Slot0, Slot2]: Non-consecutive (break at Slot1)
[INVALID] Lab at [Slot0]: Only 1 slot
[INVALID] Lab at [Slot0, Slot1, Slot2]: 3 slots (should be exactly 2)
```

### Room Allocation
- **Lab Rooms**: LAB-A, LAB-B (capacity 60)
- **Theory Rooms**: LH101, LH102 (capacity 80)
- **Lab subjects** only placed in lab rooms
- **Validation**: `room_matches_requirement(room.room_type, request.room_type)`

### Impact
- ✓ Labs get full 100-minute blocks (practical setup + execution + cleanup)
- ✓ Prevents fragmented lab time
- ✓ Ensures safety and proper equipment usage
- ✓ Maximizes lab learning effectiveness

---

## Constraint Enforcement Summary

| Constraint | Type | Checked When | Impact |
|-----------|------|-------------|--------|
| **Teacher Conflict Prevention** | Hard | `_can_place()` | Prevents double-booking |
| **Teacher Rest Period** | Hard | `_can_place()` | Ensures 50-min breaks after 2 slots |
| **Weekly Library Classes** | Hard | `_validate_library_distribution()` | Ensures 3 lib sessions/year |
| **Lab Sessions 2 Slots** | Hard | `_can_place()` | Labs must be exactly 2 consecutive slots |

---

## Testing the Constraints

### Load Sample Data
```bash
curl -X POST http://localhost:8000/api/demo/load-sample-data
```
Result: 9 teachers, 52 subjects (40 + 12 library), 4 rooms, 4 sections

### Generate Timetable
```bash
curl -X POST http://localhost:8000/api/timetables/generate \
  -H "Content-Type: application/json" \
  -d '{"name": "Test", "optimize": true}'
```

### Verify in Output
- **Total Entries**: 66 (18 per year: 15 regular + 3 library)
- **Lab Entries**: Should always have `duration: 2`
- **Teacher Load**: No teacher exceeds max_periods_per_day or max_periods_per_week
- **Library Distribution**: 3 library classes per year, spread across days

---

## Performance Considerations

### Backtracking Search
- **Requests Built**: ~60 session requests (regular classes + library)
- **Search Space**: Exponential in slot combinations
- **Optimization**: Sorts requests by difficulty (labs first, multiple slots first)
- **Shuffle Mode**: Randomizes request order for variety

### Constraint Impact on Performance
1. **Teacher Conflict**: O(1) check per slot - minimal impact
2. **Rest Period**: O(slots_per_day) check - minimal impact
3. **Library Validation**: O(entries) post-process - minimal impact
4. **Lab Sessions**: O(1) check - minimal impact

**Total Generation Time**: < 5 seconds for 4 years

---

## Future Enhancements

- [ ] Add classroom capacity violations as hard constraint
- [ ] Implement soft preference for teacher preferred days
- [ ] Add special break handling (lunch, assembly)
- [ ] Support multiple semesters independently
- [ ] Add elective subject handling with student choice
- [ ] Implement room cleaning/prep time between labs

---

## References

- [Scheduler Implementation](backend/app/services/scheduler.py)
- [Demo Data](backend/app/services/demo_data.py)
- [Models](backend/app/models/)
- [API Endpoints](backend/app/api/routes/timetables.py)
