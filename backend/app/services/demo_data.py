"""Sample data helpers for local development and demos."""

from __future__ import annotations

from app.models.common import RoomType
from app.models.room import Room
from app.models.section import Section, SectionSubjectRequirement
from app.models.subject import Subject
from app.models.teacher import Teacher


WEEKDAY_AVAILABILITY = {
    day: [0, 1, 2, 3, 4, 5, 6]
    for day in ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
}


def _teacher(name: str, code: str, department: str,
             *, max_periods_per_day: int = 5,
             max_periods_per_week: int = 24) -> Teacher:
    return Teacher(
        name=name,
        code=code,
        department=department,
        availability=WEEKDAY_AVAILABILITY,
        max_periods_per_day=max_periods_per_day,
        max_periods_per_week=max_periods_per_week,
    )


def sample_catalogue() -> dict[str, list]:

    # ================= TEACHERS =================
    teachers = [
        _teacher("Dr. SK Dubey", "T-MATH-01", "Mathematics"),
        _teacher("Dr. MN Shukla", "T-PHY-01", "Physics"),
        _teacher("Ms. Prakash K. Singh", "T-CS-01", "Computer Science"),
        _teacher("Mr. Joel Thomas", "T-ENG-01", "Humanities"),
        _teacher("Mr. Akash Gautam", "T-DS-01", "Data Science"),
        _teacher("Mr. Dharamraj", "T-LAB-01", "Laboratory Studies", max_periods_per_day=4, max_periods_per_week=16),
        _teacher("Mr Vinpin Tyagi", "T-OS-01", "Operating Systems"),
        _teacher("Ms. Kalpna Suman", "T-AI-01", "Artificial Intelligence"),
        _teacher("Ms. Smriti Yadav", "T-DB-01", "Databases"),
    ]

    # ================= SUBJECTS =================
    subjects = [
        # ===== LIBRARY SESSIONS =====
        Subject(name="Library Session - Year 1", code="LIB-Y1-A", department="Library", year=1, semester=1, credit=1, room_type_required=RoomType.theory, default_consecutive_slots=1),
        Subject(name="Library Session - Year 1 (B)", code="LIB-Y1-B", department="Library", year=1, semester=1, credit=1, room_type_required=RoomType.theory, default_consecutive_slots=1),
        Subject(name="Library Session - Year 1 (C)", code="LIB-Y1-C", department="Library", year=1, semester=1, credit=1, room_type_required=RoomType.theory, default_consecutive_slots=1),
        Subject(name="Library Session - Year 2", code="LIB-Y2-A", department="Library", year=2, semester=3, credit=1, room_type_required=RoomType.theory, default_consecutive_slots=1),
        Subject(name="Library Session - Year 2 (B)", code="LIB-Y2-B", department="Library", year=2, semester=3, credit=1, room_type_required=RoomType.theory, default_consecutive_slots=1),
        Subject(name="Library Session - Year 2 (C)", code="LIB-Y2-C", department="Library", year=2, semester=3, credit=1, room_type_required=RoomType.theory, default_consecutive_slots=1),
        Subject(name="Library Session - Year 3", code="LIB-Y3-A", department="Library", year=3, semester=5, credit=1, room_type_required=RoomType.theory, default_consecutive_slots=1),
        Subject(name="Library Session - Year 3 (B)", code="LIB-Y3-B", department="Library", year=3, semester=5, credit=1, room_type_required=RoomType.theory, default_consecutive_slots=1),
        Subject(name="Library Session - Year 3 (C)", code="LIB-Y3-C", department="Library", year=3, semester=5, credit=1, room_type_required=RoomType.theory, default_consecutive_slots=1),
        Subject(name="Library Session - Year 4", code="LIB-Y4-A", department="Library", year=4, semester=7, credit=1, room_type_required=RoomType.theory, default_consecutive_slots=1),
        Subject(name="Library Session - Year 4 (B)", code="LIB-Y4-B", department="Library", year=4, semester=7, credit=1, room_type_required=RoomType.theory, default_consecutive_slots=1),
        Subject(name="Library Session - Year 4 (C)", code="LIB-Y4-C", department="Library", year=4, semester=7, credit=1, room_type_required=RoomType.theory, default_consecutive_slots=1),

        # Year 1
        Subject(name="Engineering Mathematics I", code="MAT101", department="Mathematics", year=1, semester=1, credit=4, room_type_required=RoomType.theory),
        Subject(name="Engineering Physics", code="PHY101", department="Physics", year=1, semester=1, credit=3, room_type_required=RoomType.theory),
        Subject(name="Basic Electrical Engineering", code="EE101", department="Electrical", year=1, semester=1, credit=3, room_type_required=RoomType.theory),
        Subject(name="Programming Fundamentals", code="CS101", department="Computer Science", year=1, semester=1, credit=3, room_type_required=RoomType.theory),
        Subject(name="Programming Lab", code="CSL101", department="Computer Science", year=1, semester=1, credit=1, room_type_required=RoomType.lab, default_consecutive_slots=2),

        Subject(name="Engineering Mathematics II", code="MAT102", department="Mathematics", year=1, semester=2, credit=4, room_type_required=RoomType.theory),
        Subject(name="Engineering Chemistry", code="CHE101", department="Chemistry", year=1, semester=2, credit=3, room_type_required=RoomType.theory),
        Subject(name="Engineering Mechanics", code="ME101", department="Mechanical", year=1, semester=2, credit=3, room_type_required=RoomType.theory),
        Subject(name="Environmental Science", code="ENV101", department="Humanities", year=1, semester=2, credit=2, room_type_required=RoomType.theory),
        Subject(name="Workshop Practice", code="WSP101", department="Mechanical", year=1, semester=2, credit=1, room_type_required=RoomType.lab, default_consecutive_slots=2),

        # Year 2
        Subject(name="Discrete Mathematics", code="MAT201", department="Mathematics", year=2, semester=3, credit=4, room_type_required=RoomType.theory),
        Subject(name="Data Structures", code="CS201", department="Computer Science", year=2, semester=3, credit=3, room_type_required=RoomType.theory),
        Subject(name="Digital Electronics", code="EC201", department="Electronics", year=2, semester=3, credit=3, room_type_required=RoomType.theory),
        Subject(name="Object Oriented Programming", code="CS202", department="Computer Science", year=2, semester=3, credit=3, room_type_required=RoomType.theory),
        Subject(name="OOP Lab", code="CSL202", department="Computer Science", year=2, semester=3, credit=1, room_type_required=RoomType.lab, default_consecutive_slots=2),

        Subject(name="Probability & Statistics", code="MAT202", department="Mathematics", year=2, semester=4, credit=3, room_type_required=RoomType.theory),
        Subject(name="Computer Organization", code="CS203", department="Computer Science", year=2, semester=4, credit=3, room_type_required=RoomType.theory),
        Subject(name="Operating Systems", code="CS204", department="Systems", year=2, semester=4, credit=3, room_type_required=RoomType.theory),
        Subject(name="Database Management Systems", code="CS205", department="Databases", year=2, semester=4, credit=3, room_type_required=RoomType.theory),
        Subject(name="DBMS Lab", code="CSL205", department="Databases", year=2, semester=4, credit=1, room_type_required=RoomType.lab, default_consecutive_slots=2),

        # Year 3
        Subject(name="Computer Networks", code="CS301", department="Systems", year=3, semester=5, credit=3, room_type_required=RoomType.theory),
        Subject(name="Theory of Computation", code="CS302", department="Computer Science", year=3, semester=5, credit=3, room_type_required=RoomType.theory),
        Subject(name="Software Engineering", code="CS303", department="Software", year=3, semester=5, credit=3, room_type_required=RoomType.theory),
        Subject(name="Web Technologies", code="CS304", department="Computer Science", year=3, semester=5, credit=3, room_type_required=RoomType.theory),
        Subject(name="Web Lab", code="CSL304", department="Computer Science", year=3, semester=5, credit=1, room_type_required=RoomType.lab, default_consecutive_slots=2),

        Subject(name="Compiler Design", code="CS305", department="Computer Science", year=3, semester=6, credit=3, room_type_required=RoomType.theory),
        Subject(name="Machine Learning", code="CS306", department="Artificial Intelligence", year=3, semester=6, credit=3, room_type_required=RoomType.theory),
        Subject(name="Cloud Computing", code="CS307", department="Systems", year=3, semester=6, credit=3, room_type_required=RoomType.theory),
        Subject(name="Data Mining", code="CS308", department="Data Science", year=3, semester=6, credit=3, room_type_required=RoomType.theory),
        Subject(name="Mini Project", code="PRJ301", department="Project", year=3, semester=6, credit=2, room_type_required=RoomType.lab),

        # Year 4
        Subject(name="Artificial Intelligence", code="CS401", department="Artificial Intelligence", year=4, semester=7, credit=3, room_type_required=RoomType.theory),
        Subject(name="Big Data Analytics", code="CS402", department="Data Science", year=4, semester=7, credit=3, room_type_required=RoomType.theory),
        Subject(name="Cyber Security", code="CS403", department="Security", year=4, semester=7, credit=3, room_type_required=RoomType.theory),
        Subject(name="Elective I", code="EL401", department="Elective", year=4, semester=7, credit=3, room_type_required=RoomType.theory),
        Subject(name="AI Lab", code="CSL401", department="Artificial Intelligence", year=4, semester=7, credit=1, room_type_required=RoomType.lab, default_consecutive_slots=2),

        Subject(name="Internet of Things", code="CS501", department="Systems", year=4, semester=8, credit=3, room_type_required=RoomType.theory),
        Subject(name="Blockchain Technology", code="CS502", department="Computer Science", year=4, semester=8, credit=3, room_type_required=RoomType.theory),
        Subject(name="Elective II", code="EL402", department="Elective", year=4, semester=8, credit=3, room_type_required=RoomType.theory),
        Subject(name="Capstone Project", code="PRJ401", department="Project", year=4, semester=8, credit=4, room_type_required=RoomType.lab),
        Subject(name="Internship", code="INT401", department="Industry", year=4, semester=8, credit=2, room_type_required=RoomType.lab),
    ]

    teacher_code_map = {t.code: t.id for t in teachers}
    subject_code_map = {s.code: s.id for s in subjects}

    # ================= ROOMS =================
    rooms = [
        Room(name="LH101", code="LH101", capacity=80, room_type=RoomType.theory, building="Block A"),
        Room(name="LH102", code="LH102", capacity=80, room_type=RoomType.theory, building="Block A"),
        Room(name="LAB-A", code="LAB-A", capacity=60, room_type=RoomType.lab, building="Tech Block"),
        Room(name="LAB-B", code="LAB-B", capacity=60, room_type=RoomType.lab, building="Tech Block"),
        Room(name="Library", code="LIBRARY", capacity=200, room_type=RoomType.theory, building="Central Library"),
    ]

    # ================= SECTIONS =================
    sections = [
        Section(
            name="CSE-A",
            code="CSE-A",
            program="B.Tech CSE",
            year=1,
            semester=1,
            strength=40,
            availability={},
            subject_requirements=[
                SectionSubjectRequirement(subject_id=subject_code_map["MAT101"], teacher_ids=[teacher_code_map["T-MATH-01"]], weekly_hours=4, room_type=RoomType.theory),
                SectionSubjectRequirement(subject_id=subject_code_map["PHY101"], teacher_ids=[teacher_code_map["T-PHY-01"]], weekly_hours=3, room_type=RoomType.theory),
                SectionSubjectRequirement(subject_id=subject_code_map["EE101"], teacher_ids=[teacher_code_map["T-PHY-01"]], weekly_hours=3, room_type=RoomType.theory),
                SectionSubjectRequirement(subject_id=subject_code_map["CS101"], teacher_ids=[teacher_code_map["T-CS-01"]], weekly_hours=3, room_type=RoomType.theory),
                SectionSubjectRequirement(subject_id=subject_code_map["CSL101"], teacher_ids=[teacher_code_map["T-LAB-01"], teacher_code_map["T-CS-01"]], weekly_hours=1, room_type=RoomType.lab, consecutive_slots=2, preferred_days=["Tuesday", "Thursday"]),
                SectionSubjectRequirement(subject_id=subject_code_map["LIB-Y1-A"], teacher_ids=[], weekly_hours=1, room_type=RoomType.theory, consecutive_slots=1),
                SectionSubjectRequirement(subject_id=subject_code_map["LIB-Y1-B"], teacher_ids=[], weekly_hours=1, room_type=RoomType.theory, consecutive_slots=1),
                SectionSubjectRequirement(subject_id=subject_code_map["LIB-Y1-C"], teacher_ids=[], weekly_hours=1, room_type=RoomType.theory, consecutive_slots=1),
            ],
        ),
        Section(
            name="CSE-B",
            code="CSE-B",
            program="B.Tech CSE",
            year=2,
            semester=3,
            strength=38,
            availability={},
            subject_requirements=[
                SectionSubjectRequirement(subject_id=subject_code_map["MAT201"], teacher_ids=[teacher_code_map["T-MATH-01"]], weekly_hours=4, room_type=RoomType.theory),
                SectionSubjectRequirement(subject_id=subject_code_map["CS201"], teacher_ids=[teacher_code_map["T-CS-01"]], weekly_hours=3, room_type=RoomType.theory),
                SectionSubjectRequirement(subject_id=subject_code_map["EC201"], teacher_ids=[teacher_code_map["T-PHY-01"]], weekly_hours=3, room_type=RoomType.theory),
                SectionSubjectRequirement(subject_id=subject_code_map["CS202"], teacher_ids=[teacher_code_map["T-CS-01"], teacher_code_map["T-DS-01"]], weekly_hours=3, room_type=RoomType.theory),
                SectionSubjectRequirement(subject_id=subject_code_map["CSL202"], teacher_ids=[teacher_code_map["T-LAB-01"], teacher_code_map["T-CS-01"]], weekly_hours=1, room_type=RoomType.lab, consecutive_slots=2, preferred_days=["Monday", "Wednesday"]),
                SectionSubjectRequirement(subject_id=subject_code_map["LIB-Y2-A"], teacher_ids=[], weekly_hours=1, room_type=RoomType.theory, consecutive_slots=1),
                SectionSubjectRequirement(subject_id=subject_code_map["LIB-Y2-B"], teacher_ids=[], weekly_hours=1, room_type=RoomType.theory, consecutive_slots=1),
                SectionSubjectRequirement(subject_id=subject_code_map["LIB-Y2-C"], teacher_ids=[], weekly_hours=1, room_type=RoomType.theory, consecutive_slots=1),
            ],
        ),
        Section(
            name="CSE-C",
            code="CSE-C",
            program="B.Tech CSE",
            year=3,
            semester=5,
            strength=36,
            availability={},
            subject_requirements=[
                SectionSubjectRequirement(subject_id=subject_code_map["CS301"], teacher_ids=[teacher_code_map["T-OS-01"]], weekly_hours=3, room_type=RoomType.theory),
                SectionSubjectRequirement(subject_id=subject_code_map["CS302"], teacher_ids=[teacher_code_map["T-CS-01"]], weekly_hours=3, room_type=RoomType.theory),
                SectionSubjectRequirement(subject_id=subject_code_map["CS303"], teacher_ids=[teacher_code_map["T-CS-01"]], weekly_hours=3, room_type=RoomType.theory),
                SectionSubjectRequirement(subject_id=subject_code_map["CS304"], teacher_ids=[teacher_code_map["T-DS-01"]], weekly_hours=3, room_type=RoomType.theory),
                SectionSubjectRequirement(subject_id=subject_code_map["CSL304"], teacher_ids=[teacher_code_map["T-LAB-01"], teacher_code_map["T-CS-01"]], weekly_hours=1, room_type=RoomType.lab, consecutive_slots=2, preferred_days=["Wednesday", "Friday"]),
                SectionSubjectRequirement(subject_id=subject_code_map["LIB-Y3-A"], teacher_ids=[], weekly_hours=1, room_type=RoomType.theory, consecutive_slots=1),
                SectionSubjectRequirement(subject_id=subject_code_map["LIB-Y3-B"], teacher_ids=[], weekly_hours=1, room_type=RoomType.theory, consecutive_slots=1),
                SectionSubjectRequirement(subject_id=subject_code_map["LIB-Y3-C"], teacher_ids=[], weekly_hours=1, room_type=RoomType.theory, consecutive_slots=1),
            ],
        ),
        Section(
            name="CSE-D",
            code="CSE-D",
            program="B.Tech CSE",
            year=4,
            semester=7,
            strength=34,
            availability={},
            subject_requirements=[
                SectionSubjectRequirement(subject_id=subject_code_map["CS401"], teacher_ids=[teacher_code_map["T-AI-01"]], weekly_hours=3, room_type=RoomType.theory),
                SectionSubjectRequirement(subject_id=subject_code_map["CS402"], teacher_ids=[teacher_code_map["T-DS-01"]], weekly_hours=3, room_type=RoomType.theory),
                SectionSubjectRequirement(subject_id=subject_code_map["CS403"], teacher_ids=[teacher_code_map["T-OS-01"]], weekly_hours=3, room_type=RoomType.theory),
                SectionSubjectRequirement(subject_id=subject_code_map["EL401"], teacher_ids=[teacher_code_map["T-ENG-01"]], weekly_hours=3, room_type=RoomType.theory),
                SectionSubjectRequirement(subject_id=subject_code_map["CSL401"], teacher_ids=[teacher_code_map["T-LAB-01"], teacher_code_map["T-AI-01"]], weekly_hours=1, room_type=RoomType.lab, consecutive_slots=2, preferred_days=["Tuesday", "Thursday"]),
                SectionSubjectRequirement(subject_id=subject_code_map["LIB-Y4-A"], teacher_ids=[], weekly_hours=1, room_type=RoomType.theory, consecutive_slots=1),
                SectionSubjectRequirement(subject_id=subject_code_map["LIB-Y4-B"], teacher_ids=[], weekly_hours=1, room_type=RoomType.theory, consecutive_slots=1),
                SectionSubjectRequirement(subject_id=subject_code_map["LIB-Y4-C"], teacher_ids=[], weekly_hours=1, room_type=RoomType.theory, consecutive_slots=1),
            ],
        ),
    ]

    return {
        "teachers": teachers,
        "subjects": subjects,
        "rooms": rooms,
        "sections": sections,
    }