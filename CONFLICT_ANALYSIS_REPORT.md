# Timetable Conflict Analysis Report
**Generated:** May 4, 2026  
**Status:** 🔴 CRITICAL CONFLICTS DETECTED

---

## Executive Summary

The current timetable generation has **3 critical categories of teacher conflicts** that violate scheduling constraints. These conflicts occur because:

1. **Teacher double-booking across years** - The scheduler allows the same teacher to teach in different sections at the same time
2. **Consecutive slot violations** - Teachers scheduled for 3+ consecutive slots without mandatory 50-minute breaks
3. **Cross-year scheduling awareness** - The scheduler doesn't properly enforce teacher availability when multiple years are scheduled together

---

## Detected Conflicts

### **CONFLICT CASE 1: Dr. Ananya Rao - Cross-Year Double-Booking**

**Issue:** Same teacher teaching in multiple years at same time slot

```
1st Year:  Engineering Mathematics I    (10:00-10:50) - Tuesday, Wednesday, Thursday
2nd Year:  Discrete Mathematics         (10:00-10:50) - Tuesday, Wednesday, Thursday
```

**Root Cause:** Teacher availability is not checked globally across all sections when scheduling

**Impact:** Dr. Ananya Rao would need to be in 2 places simultaneously  
**Severity:** 🔴 CRITICAL

---

### **CONFLICT CASE 2: Prof. Vikram Iyer - Cross-Year Double-Booking with Same Subject**

**Issue:** Same teacher assigned to same subject in different slots AND different years at overlapping times

```
1st Year:  Engineering Physics          (10:50-11:40) - Multiple days
1st Year:  Engineering Physics          (11:40-12:30) - Multiple days  
2nd Year:  Digital Electronics          (11:40-12:30) - Overlaps with 1st Year slot
```

**Violations:**
- Same subject taught in consecutive slots (likely schedule inefficiency)
- Different years sharing same classroom at same time
- Prof. Vikram cannot teach both classes simultaneously

**Severity:** 🔴 CRITICAL

---

### **CONFLICT CASE 3: Kavya Singh - Multiple Violations**

**Issue:** Teacher scheduled for conflicting times across years AND rest period violation

```
2nd Year:   Data Structures            (10:50-11:40)
3rd Year:   Theory of Computation      (10:50-11:40)  ← Simultaneous conflict
            
3rd Year:   Teaching 3 consecutive slots (10:50-12:30)
1st Year:   Teaching at               (12:30-1:20)    ← No rest break between
```

**Violations:**
1. **Cross-year teacher conflict** - Teaching two different sections at same time
2. **Rest period violation** - Constraint 2 requires 50-min break after 2 consecutive 50-min slots
3. **Consecutive slots without rest** - 3 consecutive slots (2.5 hours) without a break

**Severity:** 🔴 CRITICAL

---

## Root Causes

### 1. **Scheduler Teacher Conflict Detection Bug**

The scheduler's `_can_place()` method is NOT properly preventing teacher double-booking:

```python
# Current implementation (BUGGY):
for slot in range(slot_index, slot_index + request.duration):
    if slot in self.teacher_busy[teacher.id][day]:
        return False
```

**Problem:** This only checks if a slot is already occupied for the SAME day, but doesn't account for:
- Teachers can be in only one place at a time ACROSS ALL DAYS simultaneously
- When multiple sections are scheduled together, we need GLOBAL teacher availability tracking

**Fix needed:** Track teacher availability as (day, slot) pairs globally, not just per-day

### 2. **Rest Period Constraint (Constraint 2) Not Enforced**

Current code validates rest periods but may allow violations during backtracking:

```python
# Current implementation (INCOMPLETE):
consecutive_before = count of slots before current
consecutive_after = count of slots after current

if consecutive_before >= 2:
    return False  # Already has 2 consecutive - need rest
```

**Problem:** 
- Doesn't account for rest periods BETWEEN different years' classes
- May allow scheduling optimization to violate rest constraints

### 3. **Room Segregation Missing**

Rooms are shared between years when they should be separate:

```
1st Year: LH101
2nd Year: LH101  ← Same room, should use different room per year
3rd Year: LH101
4th Year: LH101
```

---

## Solutions Required

### **SOLUTION 1: Global Teacher Availability Tracking**

Implement cross-year teacher conflict detection:

```python
# Pseudocode
global_teacher_schedule = {}  # teacher_id -> [(day, slot, year, section)]

def can_place_global(teacher, day, slot, duration):
    for s in range(slot, slot + duration):
        if (day, s) in global_teacher_schedule[teacher.id]:
            return False
    return True
```

**Implementation Location:** `backend/app/services/scheduler.py` - Modify `_search()` method

---

### **SOLUTION 2: Enforced Rest Periods Between Any Classes**

Track consecutive slots including breaks:

```python
# Requirements per Constraint 2:
# - Max 2 consecutive 50-min teaching slots
# - MUST have 50-min break after 2 consecutive slots
# - Break applies across ALL years (not just within year)

def validate_teacher_rest_across_years(teacher, all_entries):
    # Group all slots for this teacher chronologically
    # Check for 3+ consecutive slots without break
    # Reject if violation found
```

**Implementation Location:** `backend/app/services/scheduler.py` - New method `_validate_rest_periods()`

---

### **SOLUTION 3: Room Segregation by Year**

Assign rooms uniquely per year:

```python
# Current state (WRONG):
Classrooms = [LH101, LH102, LAB-A, LAB-B] - Shared across all years

# Proposed state (CORRECT):
Year 1 Rooms = [LH101, LAB-A]
Year 2 Rooms = [LH102, LAB-B]  ← Different rooms per year
Year 3 Rooms = [LH101, LAB-A]
Year 4 Rooms = [LH102, LAB-B]
```

**Alternative:** Keep shared room pool but prevent same room for overlapping times across years

**Implementation:** Add room assignment constraint in `_generate_candidates()`

---

### **SOLUTION 4: Library Room Assignment**

Ensure all library sessions use the dedicated Library room:

```python
# Current state (WRONG):
Library sessions scheduled in LH101, LH102 (theory classrooms)

# Proposed state (CORRECT):
All library sessions → LIBRARY (code: "LIBRARY", capacity: 200)
```

**Implementation:** In `_generate_candidates()`, filter room list for library subjects to ONLY include Library room

---

## Recommended Fix Priority

1. **Priority 1 (CRITICAL):** Fix global teacher availability tracking - prevents all teacher double-booking
2. **Priority 2 (HIGH):** Enforce rest period validation across years
3. **Priority 3 (MEDIUM):** Add room segregation logic
4. **Priority 4 (LOW):** Ensure library room usage

---

## Testing Strategy

After each fix, run:

```bash
# 1. Generate timetable
POST /api/timetables/generate

# 2. Check for conflicts
GET /api/timetables/{id}/report/conflicts-comprehensive

# 3. Verify no conflicts
- teacher_conflicts: 0
- rest_violations: 0
- library_issues: 0
```

---

## Code Locations to Modify

| Issue | File | Method | Line# |
|-------|------|--------|-------|
| Teacher conflicts | `scheduler.py` | `_can_place()` | 366 |
| Teacher conflicts | `scheduler.py` | `_search()` | 218 |
| Rest periods | `scheduler.py` | `_validate_library_distribution()` | 153 |
| Room segregation | `scheduler.py` | `_generate_candidates()` | 276 |
| Library room | `scheduler.py` | `_generate_candidates()` | 276 |

---

## Next Steps

1. ✅ Created conflict detection infrastructure
2. ⚠️ Identified root causes of teacher conflicts
3. 📋 Documented required fixes with solutions
4. ⏳ **NEXT:** Implement Priority 1 fix (global teacher availability)
5. ⏳ **NEXT:** Add comprehensive validation tests
6. ⏳ **NEXT:** Re-generate and verify conflict-free timetable
