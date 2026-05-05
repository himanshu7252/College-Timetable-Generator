LOKMATA DEVI AHILYABAI HOLKAR RAJKIYA ENGINEERING COLLEGE MAINPURI
Department of Computer Science & Engineering
4th Yr Project Synopsis

Guide Name: Vipin Tyagi
Group Member 1: Himanshu 28
Group Member 2: Aman Pratap singh
Project Name: Timetable Generator

Formatting for Word Print
- Font: Times New Roman
- Size: 12
- Line spacing: 1.5
- Alignment: Justified
- Margins: Normal (1 inch on all sides)

1. Introduction
In educational institutions, preparing class timetables is a repetitive and complex task. Traditional timetable planning is usually done manually, which requires significant effort and often leads to errors such as teacher overlap, room clashes, and unbalanced workloads. This project proposes an intelligent Timetable Generator that automates timetable creation using constraint-based scheduling. The system provides a reliable, fast, and editable timetable workflow for college administration.

2. Problem Statement
In many colleges, timetable preparation and updates are still managed manually or through semi-automated sheets, which are not fully reliable.
- Manual timetable design takes too much time and depends heavily on individual experience.
- Teacher, room, and section conflicts are difficult to detect in advance.
- Last-minute changes such as faculty leave, room unavailability, and section updates are hard to manage.
- Existing methods do not provide smart regeneration for only affected sections.
- There is limited analytical visibility into teacher workload, room utilization, and section gaps.

3. Objectives
The main objective of this project is to develop an automated and conflict-aware timetable generation system for colleges.
- To implement a constraint-based timetable generation engine using scheduling logic.
- To reduce teacher, room, and section clashes during timetable creation and editing.
- To provide quick data setup using CRUD forms and CSV import.
- To allow manual timetable adjustments with real-time validation.
- To support partial timetable regeneration for selected sections without rebuilding the full schedule.
- To generate useful analytics and downloadable reports in Excel and PDF formats.

4. Proposed System
The system follows a practical workflow where institution data is first prepared and then processed by a scheduling engine.
i. Admin adds teachers, subjects, rooms, and sections through the dashboard or CSV import.
ii. The scheduling engine converts section requirements into sessions and applies constraints.
iii. A valid timetable is generated using backtracking with optimization heuristics.
iv. The generated timetable can be viewed in section, teacher, or room mode.
v. Manual edits are supported, and each update is validated for conflicts before saving.
vi. The final timetable can be analyzed and exported in Excel/PDF format for official use.

All data is maintained in a central MongoDB database and can be accessed anytime by the admin for updates and regeneration.

5. Methodology / Working
The working of the system can be explained in the following steps:
a) Input preparation: Teachers, rooms, subjects, and sections are created with availability, capacity, and subject-hour requirements.
b) Request expansion: Weekly subject requirements are split into schedule requests with duration and preferred days.
c) Constraint check: For every candidate slot, the system verifies teacher availability, room compatibility, section availability, and load limits.
d) Timetable generation: A backtracking-based solver places sessions in valid slots and retries alternate placements when conflicts occur.
e) Manual refinement: Admin can move or edit entries, and every edit is validated to prevent new conflicts.
f) Reporting and analysis: The system computes workload, utilization, and gap analytics, and supports Excel/PDF export for operational use.

6. Tools & Technologies
The following tools and technologies are used in the development of this system:
- Backend Framework: FastAPI (Python)
- Frontend Framework: React with Vite
- Database: MongoDB (Motor async driver)
- Scheduling Logic: Constraint Satisfaction and backtracking heuristics
- Validation/Models: Pydantic
- Export Tools: OpenPyXL (Excel), ReportLab (PDF)
- Development and Deployment Tools: VS Code, Docker Compose, Uvicorn

7. Future Scope
The system can be enhanced further by adding advanced features and broader integration.
- Add user authentication and role-based access for admin, faculty, and department users.
- Integrate teacher preference weighting and additional soft-constraint optimization.
- Add notifications for timetable updates through email/SMS.
- Provide mobile-friendly interface and dedicated app support.
- Add cloud-native scaling and background scheduling jobs for large institutions.
- Extend to multi-campus and inter-department timetable coordination.

8. Conclusion
This project presents an efficient and practical solution for timetable planning in educational institutions. It reduces manual effort, minimizes scheduling conflicts, and improves overall planning quality through automation. The system combines generation, validation, analytics, and export in one platform, making timetable management faster and more reliable for college administration.
