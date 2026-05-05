# AI-Based College Timetable Generator

## Project Report

**Institution:** Lokmata Devi Ahilyabai Holkar Rajkiya Engineering College, Mainpuri  
**Department:** Computer Science & Engineering  
**Guide:** Vipin Tyagi  
**Team Members:** Himanshu (28), Aman Pratap Singh  
**Project Title:** AI-Based College Timetable Generator

---

## Certificate

This is to certify that the project report titled **AI-Based College Timetable Generator** is a genuine record of the work carried out by **Himanshu (28)** and **Aman Pratap Singh** under the guidance of **Vipin Tyagi**, in partial fulfillment of the requirements for the award of the degree of Bachelor of Technology in Computer Science & Engineering from Lokmata Devi Ahilyabai Holkar Rajkiya Engineering College, Mainpuri.

This project demonstrates the design and implementation of a college timetable generation system using FastAPI, React, MongoDB, and a constraint-based scheduling engine.

---

## Declaration

We hereby declare that this project report is the result of our own work carried out for academic purposes. The project has not been submitted previously to any other institution for the award of any degree, diploma, or other qualification.

All the code, diagrams, explanations, analysis, and implementation details included in this report have been prepared by us with guidance from our project supervisor.

---

## Acknowledgement

We express our sincere gratitude to our guide **Vipin Tyagi** for continuous support, valuable suggestions, and guidance throughout the development of this project. His direction helped us understand the practical aspects of timetable generation and the importance of balancing constraints in academic scheduling.

We also thank the faculty members of the Department of Computer Science & Engineering for their encouragement and support. Their feedback helped us refine the system design and improve the overall quality of the project.

We are grateful to our institution for providing the academic environment and resources required to complete this project successfully. We also acknowledge the open-source community, especially the developers of FastAPI, React, Vite, MongoDB driver libraries, and Python packages used in this project.

Finally, we thank our classmates and friends for their suggestions and motivation during the project development and documentation process.

---

## Abstract

Timetable generation in educational institutions is a highly repetitive, resource-sensitive, and constraint-heavy administrative task. A timetable must ensure that classes are distributed across available days and slots in a way that satisfies teacher availability, room capacity, section requirements, subject workload, and institutional policies. In a manual process, these constraints are handled by human planners who often depend on spreadsheets, experience, and trial-and-error adjustments. As the number of teachers, sections, rooms, and subject requirements grows, manual scheduling becomes difficult, slow, and more error-prone.

This project presents an AI-based college timetable generator that automates the timetable creation process by using a constraint-based scheduling model implemented with a backtracking search strategy and optimization heuristics. The system accepts master data such as teachers, subjects, rooms, and sections, and then expands weekly requirements into individual scheduling requests. Each request is evaluated against availability rules, room type requirements, load limits, and conflict detection logic. The scheduler generates a timetable that aims to be conflict-free and resource-efficient. If a fully valid solution cannot be produced, the system returns the best feasible partial schedule along with diagnostic information.

The application is implemented as a full-stack web system. The backend uses FastAPI for REST APIs and MongoDB for data persistence. The frontend uses React and Vite to provide an interactive dashboard, input forms, timetable explorer, drag-and-drop editing, CSV import, analytics snapshot, export functionality, and shuffle/regenerate actions. The system is designed to support administrative workflows in a practical college environment and to manage timetable input for all four academic years.

The project is not only a timetable generator; it is a complete scheduling platform. It supports data entry, CSV import, timetable generation, partial regeneration for selected sections, real-time validation, analytics, and export to Excel and PDF. The design emphasizes usability, modularity, conflict awareness, and maintainability. This report explains the problem, objectives, literature background, architecture, algorithms, data model, implementation, testing, and future scope in detail.

---

## Table of Contents

1. Introduction  
2. Problem Statement  
3. Objectives  
4. Literature Review  
5. Scope of the Project  
6. Proposed System  
7. System Requirements  
8. System Architecture  
9. Technology Stack  
10. Database Design  
11. Data Flow and Work Flow  
12. Scheduling Problem Model  
13. Algorithms Used  
14. Backend Implementation  
15. Frontend Implementation  
16. User Interface Design  
17. Timetable Explorer and Editing Workflow  
18. CSV Import Module  
19. Analytics and Export Features  
20. Testing and Validation  
21. Results and Discussion  
22. Advantages of the System  
23. Limitations  
24. Future Scope  
25. Conclusion  
26. References  
27. Appendix A: API Endpoints  
28. Appendix B: Sample Input Formats  
29. Appendix C: Deployment Notes  
30. Appendix D: Glossary  

---

# 1. Introduction

Timetable scheduling is one of the most important administrative tasks in a college or university. Every academic session requires a carefully arranged timetable that determines when each subject will be taught, which teacher will take the class, which room will be used, and how the workload will be distributed across the week. Although the task appears simple at first glance, it quickly becomes complex when real-world constraints are considered.

A timetable must satisfy many conditions simultaneously. Teachers cannot be assigned to two classes at the same time. Rooms must be large enough for the section strength and appropriate for the type of class. Lab sessions often require consecutive slots. A subject may need to be taught by specific teachers only. Some teachers may have limited daily or weekly load. Sections may have unavailable periods. These constraints create a scheduling problem that is computationally difficult and operationally sensitive.

In many colleges, timetable preparation is still performed manually or semi-manually using spreadsheets and human judgment. This approach has several disadvantages. It consumes time, depends heavily on experience, and becomes difficult to update when faculty leave, rooms become unavailable, or sections are modified. Manual schedules also make it hard to compare alternative arrangements or to regenerate only part of the timetable. In practice, the absence of a systematic scheduling engine often leads to conflicts, uneven workloads, and inefficient room usage.

The AI-Based College Timetable Generator addresses these issues by automating the scheduling process using a constraint-based engine. The system takes inputs from the administration, generates a timetable, validates conflicts, and provides editing capabilities. It can generate complete timetables, regenerate timetables for selected sections, and allow reshuffling of subject placement when needed. The application presents a practical workflow for institutional use instead of a purely theoretical algorithm.

The project is called AI-based because it applies intelligent scheduling logic, search heuristics, and decision-making under constraints. While it does not use machine learning in the strict sense, it uses algorithmic intelligence to explore feasible arrangements and produce usable outputs. The system combines software engineering, algorithmic planning, and user-centric interface design into one platform.

This report documents the complete work, from problem understanding and literature background to architecture, implementation, testing, and future extensions. It also explains how the actual system was built using FastAPI, React, MongoDB, and a backtracking-based scheduler.

---

# 2. Problem Statement

College timetable preparation is a resource allocation problem with many restrictions. A typical college has multiple departments, many teachers, several rooms, practical labs, theory classes, and sections across different semesters. Generating a timetable by hand requires balancing all these factors while ensuring that no forbidden overlaps occur.

The problem becomes more difficult when the number of sections increases or when the subjects have different credit structures. For example, a subject with three weekly credits may require three separate sessions or a mix of regular and consecutive slots. Lab sessions may need two continuous slots. Some subjects may be taught by more than one possible teacher, while some may require only one specific teacher. The timetable must also respect room types such as theory room, lab room, and any-type room.

The core problem can be described as follows: given a set of teachers, subjects, rooms, sections, and academic constraints, assign teaching sessions to time slots in such a way that all hard constraints are satisfied and the resulting timetable is as balanced and practical as possible.

Traditional timetable systems suffer from the following issues:

- High dependency on manual work.
- Difficulty in ensuring conflict-free placement.
- Limited support for partial update or regeneration.
- Poor scalability when the number of sections grows.
- Weak handling of teacher availability and room compatibility.
- Very little analytical support after generation.
- No structured export of final schedules in multiple formats.

The challenge is not only generating a timetable once. Institutions frequently change data. A teacher may become unavailable. A room may be under maintenance. A section may require schedule adjustment. If the system does not support regeneration and validation, administrators are forced to redo large parts of the timetable. This produces delays and introduces new mistakes.

Therefore, the problem is both algorithmic and operational. The system must generate a timetable, validate it, allow edits, support regeneration, and maintain a useful user interface for day-to-day use.

---

# 3. Objectives

The project was developed with the following objectives:

1. To automate the generation of college timetables using a constraint-based scheduling engine.
2. To reduce teacher, room, and section conflicts.
3. To support different timetable views such as section view, teacher view, and room view.
4. To provide easy CRUD operations for teachers, subjects, rooms, and sections.
5. To support CSV import for fast data preparation.
6. To allow drag-and-drop or direct update of timetable entries.
7. To provide partial timetable regeneration for selected sections.
8. To support reshuffling of timetable placement when users want a different distribution.
9. To compute analytics about workload, utilization, and idle periods.
10. To export timetable data in Excel and PDF format.
11. To design a responsive and usable interface for administrators.
12. To generate year-wise timetable output for all four academic years in separate pages.
13. To create a modular and maintainable full-stack application.

These objectives guided both the architecture and the implementation. Instead of building only a solver, the project was designed as a complete scheduling system that can be used and modified by an administrator.

---

# 4. Literature Review

Timetable generation has been studied for many years in the field of optimization, artificial intelligence, and operations research. Educational scheduling is a classic constraint satisfaction problem. A solution must assign entities to time slots while satisfying constraints that may be hard, soft, or both.

## 4.1 Early Manual and Rule-Based Systems

The earliest timetable systems were based on manual planning or simple rule-based software. These systems allowed an administrator to place classes manually and check basic conflicts. Such approaches worked for small institutions but quickly failed when the scheduling space became large or when updates were frequent.

## 4.2 Greedy Algorithms

Greedy techniques attempt to place classes using a fixed priority order. They are fast and easy to implement. However, greedy methods often create dead ends because they choose locally good options without considering future consequences. In timetable generation, this may cause unschedulable remaining requests later in the process.

## 4.3 Constraint Satisfaction Problems

Many timetable systems model scheduling as a CSP. In this approach, each class request is a variable, and each possible slot-room-teacher combination is part of the domain. Constraints eliminate invalid assignments. CSP methods are suitable because they align naturally with the structure of timetable scheduling. The downside is that the search space may be large, so pruning and heuristics are important.

## 4.4 Backtracking and Search-Based Methods

Backtracking is one of the most common methods used for exact or near-exact timetable construction. The algorithm tries a possible assignment, checks constraints, and if a conflict is detected, it backtracks and explores the next possibility. This method can produce valid schedules when they exist, but it may become expensive in large problem instances. Heuristics such as ordering by difficulty, choosing the most constrained variable first, and scoring candidates help reduce the search burden.

## 4.5 Genetic and Evolutionary Methods

Genetic algorithms and other evolutionary techniques have also been used for scheduling problems. They are useful for larger optimization spaces where exact methods become too expensive. These approaches search for a high-quality solution by repeatedly mutating and combining candidate schedules. They are often strong in soft-constraint optimization but may be more difficult to explain and control in day-to-day institutional use.

## 4.6 Hybrid Systems

Modern timetable systems often combine multiple strategies. They may use constraint checking for correctness, backtracking for exact placement, heuristic scoring for quality, and local optimization for refinement. This hybrid approach is practical because it allows the system to remain understandable while still producing useful schedules.

## 4.7 Why This Project Uses a Constraint-Based Backtracking Approach

For this college timetable generator, a constraint-based backtracking approach was selected because it is easier to reason about, naturally fits hard constraints, and can be integrated into a web application. The project needs clear validation, deterministic conflict checks, partial regeneration, and user-visible results. The backtracking solver provides a good balance between correctness and implementation simplicity.

---

# 5. Scope of the Project

The system is intended for academic institutions that need practical timetable generation and management. The current scope includes:

- Teacher data management.
- Subject data management.
- Room data management.
- Section data management.
- Year-wise input management for all four academic years.
- CSV-based bulk import.
- Automatic timetable generation.
- Separate timetable output pages for first year, second year, third year, and fourth year.
- Section, teacher, and room views.
- Manual drag-and-drop editing.
- Shuffle-based regeneration.
- Partial regeneration for one section.
- Export to Excel and PDF.
- Basic analytics on workload and utilization.

The current scope is suitable for a college department or a small multi-department environment. It is not yet a complete enterprise planning platform, but it provides a strong base for further expansion.

---

# 6. Proposed System

The proposed system is a web-based timetable generator with a React frontend, FastAPI backend, and MongoDB persistence layer. The system follows a practical workflow:

1. The administrator enters master data for all four years.
2. The system stores the data in MongoDB.
3. The scheduler expands each subject requirement into individual class requests.
4. The backtracking engine assigns requests to valid slots.
5. The timetable is displayed in a grid layout.
6. The user can view, move, shuffle, regenerate, or export the schedule.
7. The final output is organized into four separate timetable pages, one for each academic year.

The system is designed to be understandable, interactive, and maintainable. It is not a black-box scheduler. The administrator can see conflicts, view analytics, and understand why a schedule is valid or incomplete.

---

# 7. System Requirements

## 7.1 Functional Requirements

- Add and manage teachers.
- Add and manage subjects.
- Add and manage rooms.
- Add and manage sections.
- Enter input for all four academic years.
- Import CSV files for bulk data.
- Generate complete timetable.
- Regenerate timetable for selected sections.
- Shuffle timetable placement.
- Drag and drop timetable entries into empty valid cells.
- View timetable by section, teacher, or room.
- Export timetable as Excel or PDF.
- Show analytics on the dashboard.

## 7.2 Non-Functional Requirements

- The system should be responsive and usable on common laptop screens.
- The system should validate user actions and avoid silent failures.
- The system should maintain data consistency.
- The system should be modular and easy to extend.
- The system should be sufficiently performant for typical college workloads.
- The system should produce clear error messages when constraints are violated.

## 7.3 Software Requirements

- Python 3.11 or later.
- Node.js and npm.
- MongoDB.
- FastAPI.
- React.
- Vite.
- Motor async driver.
- Pydantic.
- OpenPyXL.
- ReportLab.

## 7.4 Hardware Requirements

- A laptop or desktop computer.
- At least 8 GB RAM recommended.
- Stable local development environment.
- Access to local or remote MongoDB instance.

---

# 8. System Architecture

The system follows a client-server architecture with three main layers.

## 8.1 Presentation Layer

The presentation layer is the React frontend. It contains:

- Dashboard cards.
- Input forms.
- Timetable explorer.
- CSV import panel.
- Entry editor.
- Analytics blocks.
- Export buttons.

The dashboard is arranged systematically so that year-wise input and timetable tools remain grouped in clear sections.

This layer handles user interaction and visual representation.

## 8.2 Application Layer

The application layer is the FastAPI backend. It provides:

- REST endpoints.
- Input validation.
- Conflict checking.
- Timetable generation logic.
- Regeneration logic.
- Export generation.
- CSV import handling.

## 8.3 Data Layer

The data layer is MongoDB. It stores:

- Teachers.
- Subjects.
- Rooms.
- Sections.
- Timetables.

MongoDB was selected because the data is naturally document-based and because the application benefits from flexible JSON-like models.

## 8.4 Architectural Flow

The system flow can be summarized as:

User -> React UI -> API Request -> FastAPI Route -> Scheduler / Repository -> MongoDB -> Response -> UI Update

This flow is repeated for creation, update, generation, regeneration, import, and export operations.

---

# 9. Technology Stack

## 9.1 FastAPI

FastAPI is used for the backend because it provides strong performance, modern Python typing support, and simple API development. It works well with Pydantic models and asynchronous I/O.

## 9.2 React

React is used for the frontend because it supports component-based UI design, state management, and dynamic rendering. It is suitable for interactive dashboard interfaces.

## 9.3 Vite

Vite is used to bundle and serve the frontend during development. It offers fast startup and fast hot reload.

## 9.4 MongoDB

MongoDB is used as the database because the project data is nested and document-oriented. Each timetable entry, section requirement, and availability object is more naturally represented as a document than as a relational row set.

## 9.5 Motor

Motor is the asynchronous MongoDB driver used by the backend for non-blocking database operations.

## 9.6 Pydantic

Pydantic is used for data validation and modeling in the backend. It ensures that the incoming and outgoing data match expected schema structures.

## 9.7 OpenPyXL and ReportLab

OpenPyXL is used for Excel export, while ReportLab is used for PDF export. Both are suitable for generating official reports and printable outputs.

---

# 10. Database Design

MongoDB collections are used to store the major entities in the system.

## 10.1 Teachers Collection

Stores:

- Name
- Code
- Department
- Email
- Availability
- Maximum periods per day
- Maximum periods per week

## 10.2 Subjects Collection

Stores:

- Name
- Code
- Department
- Year
- Semester
- Credit
- Room type required
- Default consecutive slots
- Description

## 10.3 Rooms Collection

Stores:

- Name
- Code
- Capacity
- Room type
- Building
- Availability

## 10.4 Sections Collection

Stores:

- Name
- Code
- Program
- Year
- Semester
- Strength
- Availability
- Subject requirements

## 10.5 Timetables Collection

Stores:

- Timetable name
- Generated timestamp
- Days
- Slot labels
- Entries
- Analytics snapshot
- Generation summary
- Scope section IDs

## 10.6 Data Relationships

Even though MongoDB is non-relational, the system uses reference identifiers to link documents. A timetable entry refers to a teacher, room, subject, and section by ID. This design keeps the data compact and easy to serialize.

## 10.7 Indexes

Indexes are created on important fields such as:

- Teacher code
- Subject code
- Room code
- Section code
- Timetable generation time

These indexes help with uniqueness and lookup efficiency.

---

# 11. Data Flow and Workflow

The workflow of the system can be explained in detail.

## 11.1 Data Entry Phase

The administrator enters master data manually or imports it through CSV. At this stage, the system validates the structure and stores the data.

## 11.2 Requirement Expansion Phase

Each section contains subject requirements. A requirement includes the subject, permitted teachers, weekly hours, room type, consecutive slot requirement, and preferred days. The scheduler converts each weekly requirement into separate session requests.

## 11.3 Candidate Generation Phase

For each request, the scheduler examines all possible combinations of teachers, rooms, days, and slots.

## 11.4 Constraint Filtering Phase

Invalid combinations are removed based on:

- Teacher availability.
- Room availability.
- Section availability.
- Room type compatibility.
- Capacity checks.
- Load limits.
- Existing overlaps.
- Consecutive slot rules.
- Subject adjacency rules.

## 11.5 Search Phase

The backtracking engine picks a candidate, commits it, and recursively attempts to place the remaining requests. If a dead end is reached, it backtracks.

## 11.6 Output Phase

If successful, the system stores the timetable and shows it in the UI. If only a partial solution is possible, the system returns the best partial schedule and diagnostic messages.

## 11.7 Editing and Regeneration Phase

The administrator may move entries by drag-and-drop or use the shuffle/regenerate actions to obtain a new schedule arrangement.

---

# 12. Scheduling Problem Model

The timetable generation problem can be modeled as follows.

## 12.1 Entities

- Teachers: finite set of instructors.
- Subjects: finite set of academic courses.
- Rooms: finite set of physical rooms.
- Sections: finite set of student groups.
- Days: weekly calendar days.
- Slots: discrete time periods per day.

## 12.2 Variables

Each subject requirement session is treated as a variable that must be assigned a day, slot, teacher, and room.

## 12.3 Domain

The domain of a variable consists of all valid teacher-room-day-slot combinations that satisfy the hard constraints.

## 12.4 Hard Constraints

- One teacher cannot teach two classes at the same time.
- One room cannot host two classes at the same time.
- One section cannot attend two classes at the same time.
- Room capacity must be sufficient.
- Room type must match requirement.
- Teacher must be assigned to the subject.
- Availability must permit the placement.
- Load limits must not be exceeded.

## 12.5 Soft Constraints

- Prefer balanced teacher loads.
- Prefer less idle time.
- Prefer subject continuity.
- Prefer preferred days.
- Prefer more compact daily distribution.

The system does not always enforce soft constraints absolutely; rather, it uses them to score choices.

---

# 13. Algorithms Used

## 13.1 Backtracking Algorithm

Backtracking is the main algorithm used for schedule generation. It works by trying one assignment at a time and undoing it if the remaining problem becomes impossible.

### Steps

1. Select a session request.
2. Generate valid candidates.
3. Pick one candidate.
4. Commit the placement.
5. Recurse on the remaining requests.
6. If a failure occurs, rollback the assignment.
7. Continue until all requests are placed or no solution remains.

### Why Backtracking Was Chosen

- It is easy to understand.
- It produces valid schedules when possible.
- It aligns with constraint checking.
- It can be combined with heuristics.

## 13.2 Heuristic Ordering

The scheduler sorts requests based on difficulty. Sessions with longer duration or fewer teacher choices are treated as more constrained and are scheduled earlier.

## 13.3 Candidate Scoring

Candidates are scored to prefer more balanced and sensible placements. The scoring can consider:

- Teacher load.
- Daily load.
- Subject repetition.
- Preferred days.
- Room type suitability.

## 13.4 Shuffle Mode

Shuffle mode randomizes the request order and candidate order so that regeneration can create a different timetable layout instead of repeating the same result.

## 13.5 Conflict Validation

Conflict validation is used both during generation and during manual updates. It checks overlaps and ensures the data remains consistent.

---

# 14. Backend Implementation

The backend is implemented using FastAPI. The main application creates a lifespan handler that connects to MongoDB at startup and closes the connection on shutdown. The API router exposes timetable, teacher, subject, room, section, import, and demo endpoints.

## 14.1 Project Structure

- `app/main.py` - FastAPI application entry point.
- `app/api/routes/` - API route definitions.
- `app/models/` - Pydantic data models.
- `app/services/` - Scheduling, analytics, export, repository, and conflict logic.
- `app/db/mongodb.py` - MongoDB connection and helpers.

## 14.2 API Design

The backend follows REST-style patterns. Example endpoints include:

- GET teachers
- POST teacher
- GET subjects
- POST subject
- GET rooms
- POST room
- GET sections
- POST section
- POST timetable generation
- POST timetable regeneration
- PATCH timetable entry
- GET timetable view
- GET export files

## 14.3 Lifespan and Health Check

The backend performs a ping on startup and exposes a health endpoint to verify that the service is running.

## 14.4 Validation Layer

Every incoming request is validated through Pydantic models. This prevents many malformed inputs from reaching the scheduling logic.

## 14.5 Timetable Update Route

The update route replaces a single entry after conflict validation. If a proposed move creates teacher, room, or section conflicts, the backend returns a structured 409 response.

## 14.6 Regeneration Route

The regeneration route can rebuild the whole timetable or only selected sections. With shuffle enabled, it uses randomized request and candidate ordering.

---

# 15. Frontend Implementation

The frontend is written in React and structured as a component-based single-page application.

## 15.1 Main Components

- `App.jsx` for application state and routing.
- `TimetableGrid.jsx` for schedule display.
- `EntryEditor.jsx` for shuffle control.
- `AvailabilityEditor.jsx` for availability editing.
- `CsvImportPanel.jsx` for bulk import.
- `SectionForm.jsx` for section creation.
- `StatCard.jsx` for dashboard counters.

## 15.2 State Management

The main app stores:

- Catalogue data.
- Current forms.
- Latest timetable.
- View mode.
- Selected reference entity.
- Selected timetable entry.
- Status messages.
- Busy state.

The application uses React state and effects to refresh data and display the latest timetable view.

## 15.3 Routing

React Router is used to switch between input and output screens.

## 15.4 API Integration

The frontend uses a client module that wraps all backend requests. This keeps network logic separate from UI logic.

## 15.5 Responsive Design

The stylesheet uses responsive grid layouts, card spacing, and flexible sizing so the dashboard remains practical on smaller screens.

---

# 16. User Interface Design

The UI is built around a dashboard model. The goal is to help a college administrator complete the full timetable workflow from data entry to export without leaving the application.

## 16.1 Input Studio

The Input Studio uses a horizontal dashboard layout so the main input blocks are arranged side by side in a systematic way.

The Input Studio contains cards for:

- Four separate year-wise input divs for first year, second year, third year, and fourth year
- Add Teacher
- Add Subject
- Add Room
- Add Section
- CSV Import

These cards are organized in a responsive grid.

The input workflow is designed to cover all four academic years, so the administrator can prepare year-wise data before timetable generation. Each year is kept in a separate div so the dashboard remains systematic, horizontal, and easy to navigate.

The dashboard uses colourful visual cards, clear section spacing, and distinct panel styling so the input area looks attractive while still remaining readable and practical.

## 16.2 Output Workspace

The output screen contains:

- Scheduler console.
- Timetable explorer.
- Timetable view controls.
- Export buttons.
- Analytics panels.
- Entry shuffle or drag-and-drop interaction.

## 16.3 Visual Style

The design uses:

- Soft gradients.
- Glass-like cards.
- Rounded corners.
- Clear spacing.
- Highlighted buttons.
- Responsive breakpoints.

The design is intended to look modern while remaining readable.

## 16.4 Usability Considerations

- Important actions are visible and accessible.
- Forms are grouped by task.
- Timetable entries are interactive.
- Error states are presented through messages.

---

# 17. Timetable Explorer and Editing Workflow

The timetable explorer is one of the core components of the application.

## 17.1 Grid Layout

The timetable is shown as a weekly matrix with days as columns and slots as rows. Each cell can display a class entry or remain empty.

For the final report and printable output, the timetable generation result is organized into four separate pages, one page for each academic year. This makes the schedule easier to read, print, and distribute department-wise.

## 17.2 Drag-and-Drop Support

The system allows moving a class card into an empty valid cell. The drop target is restricted to empty contiguous space so that a class can only be placed where enough free slots exist.

## 17.3 Subject Movement

When a class is dragged and dropped, the frontend sends a patch request to the backend. The backend validates the change against the full timetable and returns the updated schedule if it is valid.

## 17.4 Why Empty-Cell Drop Matters

Allowing drops only on empty valid cells reduces accidental overlaps and makes the UI behavior more predictable. It also reflects the real scheduling logic, where a class can only be moved if there is enough space.

## 17.5 Shuffling and Regeneration

The shuffle control rebuilds the timetable from the same master data using a randomized search order. This is useful when the administrator wants a different placement without manually editing each class.

---

# 18. CSV Import Module

CSV import is important because many institutions already maintain master data in spreadsheet form.

## 18.1 Purpose

Instead of entering every teacher or subject manually, the administrator can upload CSV files to populate the database faster.

## 18.2 Supported Entities

- Teachers
- Subjects
- Rooms
- Sections

## 18.3 Import Workflow

1. User selects entity type.
2. User uploads CSV file.
3. Frontend sends file to backend.
4. Backend reads and validates rows.
5. Valid records are stored.
6. The dashboard refreshes.

## 18.4 Benefits

- Saves time.
- Reduces repetitive typing.
- Helps when existing data is already in Excel format.

---

# 19. Analytics and Export Features

## 19.1 Teacher Workload Analytics

Shows how many periods each teacher has been assigned and compares that with the maximum limit.

## 19.2 Room Utilization Analytics

Shows how much of each room’s available schedule is occupied.

## 19.3 Section Gap Summary

Shows how many idle slots exist within each section timetable.

## 19.4 Excel Export

Excel output is useful for records, administrative sharing, and further editing.

## 19.5 PDF Export

PDF output is useful for printing and official circulation.

## 19.6 Why Analytics Matter

A timetable is more useful when administrators can see workload distribution and resource usage. Analytics turn a schedule into a management tool.

---

# 20. Testing and Validation

Testing was performed to ensure that the system behaves correctly under realistic use cases.

## 20.1 Unit Testing

Individual service functions and models were checked for syntax and behavior.

## 20.2 Integration Testing

End-to-end flows such as data creation, timetable generation, regeneration, and export were verified.

## 20.3 Conflict Validation Testing

The system was checked for teacher, room, and section conflicts during updates and generation.

## 20.4 UI Validation

Frontend build checks were run after layout updates and component changes.

## 20.5 Response Testing

Health endpoint and API route responses were checked during local execution.

## 20.6 What the Tests Confirmed

- The backend starts correctly.
- MongoDB connection is established.
- Timetable generation returns data.
- Drag-and-drop updates are validated.
- Shuffle/regenerate actions work through the backend.
- Frontend builds successfully.

---

# 21. Results and Analysis

The project successfully produced a working timetable system with the following outcomes:

- Timetable data can be added through forms or CSV files.
- The scheduler can generate a timetable from constraints.
- The timetable can be viewed in different modes.
- Subject cards can be moved to empty valid cells.
- The timetable can be reshuffled.
- Partial regeneration is supported.
- Analytics and exports are available.

From an analysis perspective, the project demonstrates that a structured scheduler can reduce manual effort and improve timetable quality. The algorithmic approach is also easier to reason about than a purely manual spreadsheet-based method.

The generated timetable quality depends on the completeness of the input data. If teacher availability, room data, or section requirements are incomplete, the solver may return only a partial schedule. This is not a failure of the system; it is an honest reflection of real scheduling constraints.

---

# 22. Advantages of the System

1. Reduces manual workload.
2. Detects conflicts automatically.
3. Supports direct editing and regeneration.
4. Works with CSV bulk imports.
5. Produces analytics for administration.
6. Exports timetable data in useful formats.
7. Uses a modular codebase.
8. Can be extended with more advanced optimization.
9. Supports multiple timetable views.
10. Provides a practical web interface.

---

# 23. Limitations

1. The quality of output depends on the completeness of input data.
2. Constraint solving may fail to place all sessions in very dense schedules.
3. The current system is designed for one institution workflow and not yet for multi-tenant deployment.
4. Soft-constraint optimization is limited compared with full research-grade metaheuristic systems.
5. Some adjustments still rely on user judgment.

These limitations are common in timetable systems and can be improved in future iterations.

---

# 24. Future Scope

The system can be extended in many directions.

## 24.1 Smarter Optimization

Add weighted soft constraints, preference scoring, and advanced search strategies.

## 24.2 Authentication and Roles

Add admin, faculty, and department-level access control.

## 24.3 Notifications

Send timetable update alerts through email or SMS.

## 24.4 Mobile Support

Create a dedicated mobile-friendly or native app.

## 24.5 Multi-Campus Scheduling

Support coordination across departments and campuses.

## 24.6 Cloud Deployment

Move the application to cloud infrastructure for larger institutions.

## 24.7 Calendar Integration

Integrate with academic calendars and personal schedules.

## 24.8 More Reports

Add printable workload, attendance, and utilization reports.

---

# 25. Conclusion

The AI-Based College Timetable Generator provides a practical and modern solution to the timetable planning problem in educational institutions. It combines a constraint-based scheduler, full-stack web interface, database persistence, analytics, and export functionality into one integrated platform.

The project shows that timetable generation can be automated effectively using algorithmic intelligence. The system reduces manual effort, supports updates, and makes the timetable process more transparent. It also offers a foundation for future improvements such as stronger optimization, authentication, mobile support, and richer analytics.

In conclusion, the project demonstrates how software engineering and scheduling algorithms can be combined to solve a real administrative problem in colleges.

---

# 26. References

1. FastAPI official documentation.
2. React official documentation.
3. MongoDB documentation.
4. Motor asynchronous MongoDB driver documentation.
5. Pydantic documentation.
6. OpenPyXL documentation.
7. ReportLab documentation.
8. Research literature on constraint satisfaction problems.
9. Research literature on backtracking and heuristic search.
10. General academic scheduling and timetabling references.

---

# 27. Appendix A: API Endpoints

## Teacher Endpoints

- `GET /api/teachers/`
- `POST /api/teachers/`

## Subject Endpoints

- `GET /api/subjects/`
- `POST /api/subjects/`

## Room Endpoints

- `GET /api/rooms/`
- `POST /api/rooms/`

## Section Endpoints

- `GET /api/sections/`
- `POST /api/sections/`

## Demo and Import

- `POST /api/demo/load-sample-data`
- `POST /api/imports/{entityType}`

## Timetable Endpoints

- `POST /api/timetables/generate`
- `POST /api/timetables/{id}/regenerate`
- `GET /api/timetables/latest`
- `GET /api/timetables/{id}`
- `GET /api/timetables/{id}/view`
- `PATCH /api/timetables/{id}/entries/{entryId}`
- `GET /api/timetables/{id}/conflicts`
- `GET /api/timetables/{id}/export/excel`
- `GET /api/timetables/{id}/export/pdf`

---

# 28. Appendix B: Sample Input Format

## Teacher Example

```json
{
  "name": "Dr. Ritu Sharma",
  "code": "T-AI-01",
  "department": "Artificial Intelligence",
  "email": "ritu.sharma@college.edu",
  "availability": {
    "Monday": [0, 1, 2, 3, 4],
    "Tuesday": [0, 1, 2, 3, 4, 5]
  },
  "max_periods_per_day": 5,
  "max_periods_per_week": 22
}
```

## Subject Example

```json
{
  "name": "Database Management System",
  "code": "DBMS-301",
  "department": "Computer Science",
  "year": 3,
  "semester": 5,
  "credit": 4,
  "room_type_required": "theory",
  "default_consecutive_slots": 1,
  "description": "Relational model, SQL, indexing, normalization, and transactions."
}
```

## Room Example

```json
{
  "name": "Lab-2",
  "code": "LAB-02",
  "capacity": 30,
  "room_type": "lab",
  "building": "Main Block",
  "availability": {}
}
```

## Section Example

```json
{
  "name": "CSE-5A",
  "code": "CSE5A",
  "program": "B.Tech CSE",
  "year": 3,
  "semester": 5,
  "strength": 45,
  "availability": {},
  "subject_requirements": [
    {
      "subject_id": "SUBJECT_ID",
      "teacher_ids": ["TEACHER_ID_1", "TEACHER_ID_2"],
      "weekly_hours": 3,
      "room_type": "theory",
      "consecutive_slots": 1,
      "preferred_days": ["Monday", "Wednesday"]
    }
  ]
}
```

---

# 29. Appendix C: Deployment Notes

## Local Backend

Run the backend using Uvicorn from the backend directory.

## Local Frontend

Run the frontend using Vite from the frontend directory.

## Database

Ensure MongoDB is available locally or via a remote connection string.

## Environment Variables

Set Mongo URI, database name, CORS origin list, and port values as needed.

## Important Operational Note

The backend checks MongoDB during startup. If MongoDB is unavailable, the API will not be fully usable.

---

# 30. Appendix D: Glossary

## Constraint
A rule that must be satisfied when placing a timetable entry.

## Hard Constraint
A rule that cannot be violated, such as teacher conflict or room clash.

## Soft Constraint
A preferred condition that improves quality but is not absolutely required.

## Backtracking
A search technique that tries assignments and undoes them when they fail.

## Timetable Entry
A scheduled class session with day, slot, teacher, room, subject, and section.

## Availability
The set of slots in which a teacher, room, or section can be scheduled.

## Shuffle Regeneration
A timetable rebuild that randomizes search order to produce a different layout.

---

## Final Note

This report is written in a format that can be opened in a markdown editor or copied into a Word document. When formatted in **Times New Roman, 12 pt, 1.5 line spacing, justified alignment, and normal margins**, the content is intended to expand into a long academic project report suitable for an extensive submission.
