import { startTransition, useEffect, useState } from "react";
import { BrowserRouter as Router, Routes, Route, Link, useLocation } from "react-router-dom";
import { Database, LayoutDashboard, Calendar } from "lucide-react";

import { api } from "./api/client";
import AvailabilityEditor from "./components/AvailabilityEditor";
import EntryEditor from "./components/EntryEditor";
import StatCard from "./components/StatCard";
import TimetableGrid from "./components/TimetableGrid";

const DEFAULT_SLOT_LABELS = [
  "09:00-10:00",
  "10:00-11:00",
  "11:15-12:15",
  "12:15-13:15",
  "14:00-15:00",
  "15:00-16:00",
];
const DEFAULT_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"];

const EMPTY_TEACHER = {
  name: "",
  code: "",
  department: "",
  email: "",
  availability: {},
  max_periods_per_day: 5,
  max_periods_per_week: 24,
};

const EMPTY_SUBJECT = {
  name: "",
  code: "",
  department: "",
  year: 1,
  semester: 1,
  credit: 3,
  room_type_required: "theory",
  default_consecutive_slots: 1,
  description: "",
};

const EMPTY_ROOM = {
  name: "",
  code: "",
  capacity: 40,
  room_type: "theory",
  building: "",
  availability: {},
};

const Sidebar = () => {
  const location = useLocation();
  
  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <div style={{ background: 'var(--blue)', padding: '8px', borderRadius: '8px', display: 'flex' }}>
          <Calendar size={24} color="#fff" />
        </div>
        <h2 style={{ margin: 0, fontSize: '1.2rem', color: 'var(--text)' }}>Timetable Gen</h2>
      </div>
      <nav className="sidebar-nav">
        <Link to="/" className={`sidebar-link ${location.pathname === '/' ? 'active' : ''}`}>
          <Database size={20} /> Input (Home)
        </Link>
        <Link to="/output" className={`sidebar-link ${location.pathname === '/output' ? 'active' : ''}`}>
          <LayoutDashboard size={20} /> Output
        </Link>
      </nav>
    </aside>
  );
};

export default function App() {
  const [catalogue, setCatalogue] = useState({ teachers: [], subjects: [], rooms: [], sections: [] });
  const [activeYear, setActiveYear] = useState(1);
  const [outputViewMode, setOutputViewMode] = useState("week");
  const [yearTimetables, setYearTimetables] = useState({});
  const [yearImports, setYearImports] = useState({});
  const [teacherForm, setTeacherForm] = useState(EMPTY_TEACHER);
  const [subjectForm, setSubjectForm] = useState(EMPTY_SUBJECT);
  const [editingTeacherId, setEditingTeacherId] = useState("");
  const [editingSubjectId, setEditingSubjectId] = useState("");
  const [roomForm, setRoomForm] = useState(EMPTY_ROOM);
  const [latestTimetable, setLatestTimetable] = useState(null);
  const [viewMode, setViewMode] = useState("section");
  const [referenceId, setReferenceId] = useState("");
  const [viewData, setViewData] = useState({ entries: [], conflicts: [] });
  const [selectedEntry, setSelectedEntry] = useState(null);
  const [timetableName, setTimetableName] = useState("Weekly AI Timetable");
  const [optimizeSchedule, setOptimizeSchedule] = useState(true);
  const [statusMessage, setStatusMessage] = useState("Ready");
  const [busy, setBusy] = useState(false);

  const slotLabels = latestTimetable?.slot_labels || DEFAULT_SLOT_LABELS;
  const timetableDays = latestTimetable?.days || DEFAULT_DAYS;
  const catalogueMaps = {
    teachers: Object.fromEntries(catalogue.teachers.map((item) => [item.id, item])),
    subjects: Object.fromEntries(catalogue.subjects.map((item) => [item.id, item])),
    rooms: Object.fromEntries(catalogue.rooms.map((item) => [item.id, item])),
    sections: Object.fromEntries(catalogue.sections.map((item) => [item.id, item])),
  };

  const yearTabs = [
    { value: 1, label: "1st Year" },
    { value: 2, label: "2nd Year" },
    { value: 3, label: "3rd Year" },
    { value: 4, label: "4th Year" },
  ];

  const yearSections = catalogue.sections.filter((section) => section.year === activeYear);
  const activeTimetable = yearTimetables[activeYear] || latestTimetable || null;
  const activeTimetableSectionIds = activeTimetable?.scope_section_ids?.length
    ? activeTimetable.scope_section_ids
    : yearSections.map((section) => section.id);

  const referenceOptions =
    viewMode === "section"
      ? catalogue.sections.filter((section) => activeTimetableSectionIds.includes(section.id))
      : viewMode === "teacher"
        ? catalogue.teachers
        : catalogue.rooms;

  useEffect(() => {
    const pendingYear = Number(sessionStorage.getItem("pendingOutputYear"));
    const pendingTimetableId = sessionStorage.getItem("pendingOutputTimetableId") || "";
    if (pendingYear >= 1 && pendingYear <= 4) {
      setActiveYear(pendingYear);
      sessionStorage.removeItem("pendingOutputYear");
    }
    if (pendingTimetableId) {
      sessionStorage.removeItem("pendingOutputTimetableId");
    }
    refreshDashboard(pendingTimetableId);
  }, []);

  useEffect(() => {
    if (!referenceOptions.length) {
      setReferenceId("");
      return;
    }
    if (!referenceOptions.some((item) => item.id === referenceId)) {
      setReferenceId(referenceOptions[0].id);
    }
  }, [viewMode, activeYear, activeTimetable, catalogue.sections, catalogue.teachers, catalogue.rooms]);

  useEffect(() => {
    if (!activeTimetable || !referenceId) {
      setViewData({ entries: [], conflicts: [] });
      return;
    }
    api
      .getTimetableView(activeTimetable.id, viewMode, referenceId)
      .then((payload) => {
        startTransition(() => {
          setViewData(payload);
          const currentSelection = payload.entries.find((entry) => entry.id === selectedEntry?.id);
          setSelectedEntry(currentSelection || null);
        });
      })
      .catch((error) => setStatusMessage(error.message));
  }, [activeTimetable, viewMode, referenceId]);

  async function refreshDashboard(preferredTimetableId = "") {
    setBusy(true);
    try {
      const [teachers, subjects, rooms, sections, timetable] = await Promise.all([
        api.listTeachers(),
        api.listSubjects(),
        api.listRooms(),
        api.listSections(),
        preferredTimetableId ? api.getTimetable(preferredTimetableId).catch(() => null) : Promise.resolve(null),
      ]);
      startTransition(() => {
        setCatalogue({ teachers, subjects, rooms, sections });
        setLatestTimetable(timetable);
      });
    } catch (error) {
      setStatusMessage(error.message);
    } finally {
      setBusy(false);
    }
  }

  async function wrapAction(action, successMessage) {
    setBusy(true);
    try {
      await action();
      setStatusMessage(successMessage);
      await refreshDashboard();
    } catch (error) {
      setStatusMessage(error.message);
    } finally {
      setBusy(false);
    }
  }

  async function handleTeacherSubmit(event) {
    event.preventDefault();
    await wrapAction(async () => {
      if (editingTeacherId) {
        await api.updateTeacher(editingTeacherId, teacherForm);
      } else {
        await api.createTeacher(teacherForm);
      }
      setTeacherForm(EMPTY_TEACHER);
      setEditingTeacherId("");
    }, editingTeacherId ? "Teacher updated." : "Teacher saved.");
  }

  async function handleSubjectSubmit(event) {
    event.preventDefault();
    await wrapAction(async () => {
      if (editingSubjectId) {
        await api.updateSubject(editingSubjectId, subjectForm);
      } else {
        await api.createSubject(subjectForm);
      }
      setSubjectForm(EMPTY_SUBJECT);
      setEditingSubjectId("");
    }, editingSubjectId ? "Subject updated." : "Subject saved.");
  }

  async function handleRoomSubmit(event) {
    event.preventDefault();
    await wrapAction(async () => {
      await api.createRoom(roomForm);
      setRoomForm(EMPTY_ROOM);
    }, "Room saved.");
  }

  async function handleSectionSubmit(payload) {
    await wrapAction(async () => {
      await api.createSection(payload);
    }, "Section saved.");
  }

  async function handleLoadSampleData() {
    setBusy(true);
    try {
      const [teachers, subjects, rooms, sections] = await Promise.all([
        api.listTeachers(),
        api.listSubjects(),
        api.listRooms(),
        api.listSections(),
      ]);

      const yearsToGenerate = yearTabs
        .map((item) => ({
          year: item.value,
          sectionIds: sections.filter((section) => section.year === item.value).map((section) => section.id),
        }))
        .filter((item) => item.sectionIds.length > 0);

      const generatedPairs = await Promise.all(
        yearsToGenerate.map(async ({ year, sectionIds }) => {
          const timetable = await api.generateTimetable({
            name: `${yearTabs.find((item) => item.value === year)?.label || "Year"} Sample Timetable`,
            optimize: optimizeSchedule,
            section_ids: sectionIds,
            replace_existing: true,
          });
          return [year, timetable];
        }),
      );

      const generatedMap = Object.fromEntries(generatedPairs);
      const targetYear = generatedPairs[0]?.[0] || 1;
      const targetTimetable = generatedMap[targetYear] || null;

      startTransition(() => {
        setCatalogue({ teachers, subjects, rooms, sections });
        setYearImports({});
        setYearTimetables(generatedMap);
        setActiveYear(targetYear);
        setLatestTimetable(targetTimetable);
      });

      if (targetTimetable) {
        sessionStorage.setItem("pendingOutputYear", String(targetYear));
        sessionStorage.setItem("pendingOutputTimetableId", targetTimetable.id);
      }

      setStatusMessage("Saved data loaded and timetables generated.");
      window.location.assign("/output");
    } catch (error) {
      setStatusMessage(error.message);
    } finally {
      setBusy(false);
    }
  }

  async function handleYearImport(year, file) {
    if (!file) {
      return;
    }

    setBusy(true);
    try {
      const result = await api.importYearCsv(year, file);
      startTransition(() => {
        setYearImports((current) => ({
          ...current,
          [year]: result,
        }));
      });
      setStatusMessage(`${yearTabs.find((item) => item.value === year)?.label || `Year ${year}`} CSV imported.`);
      await refreshDashboard();
    } catch (error) {
      setYearImports((current) => ({
        ...current,
        [year]: {
          status: "Error — see details",
          imported_subjects: 0,
          rows: [],
          errors: [{ row: "-", message: error.message }],
        },
      }));
      setStatusMessage(error.message);
    } finally {
      setBusy(false);
    }
  }

  function canGenerateYear(year) {
    if (yearImports[year]?.section_id) {
      return true;
    }
    return catalogue.sections.some((section) => section.year === year);
  }

  async function handleGenerateYear(year) {
    const importedSectionId = yearImports[year]?.section_id || "";
    const sectionIds = importedSectionId
      ? [importedSectionId]
      : catalogue.sections.filter((section) => section.year === year).map((section) => section.id);

    if (!sectionIds.length) {
      setStatusMessage(`Add manual data or import a CSV for ${yearTabs.find((item) => item.value === year)?.label || `Year ${year}`} first.`);
      return;
    }

    setBusy(true);
    try {
      const timetable = await api.generateTimetable({
        name: `${yearTabs.find((item) => item.value === year)?.label || `Year ${year}`} CSV Timetable`,
        optimize: optimizeSchedule,
        section_ids: sectionIds,
        replace_existing: true,
      });
      startTransition(() => {
        setYearTimetables((current) => ({ ...current, [year]: timetable }));
        setLatestTimetable(timetable);
        setActiveYear(year);
      });
      setStatusMessage(`${yearTabs.find((item) => item.value === year)?.label || `Year ${year}`} timetable generated.`);
      sessionStorage.setItem("pendingOutputYear", String(year));
      sessionStorage.setItem("pendingOutputTimetableId", timetable.id);
      window.location.assign("/output");
      await refreshDashboard();
    } catch (error) {
      setStatusMessage(error.message);
    } finally {
      setBusy(false);
    }
  }

  function loadTeacherForEdit(teacher) {
    setTeacherForm({
      name: teacher.name || "",
      code: teacher.code || "",
      department: teacher.department || "",
      email: teacher.email || "",
      availability: { ...(teacher.availability || {}) },
      max_periods_per_day: teacher.max_periods_per_day || 5,
      max_periods_per_week: teacher.max_periods_per_week || 24,
    });
    setEditingTeacherId(teacher.id);
  }

  function loadSubjectForEdit(subject) {
    setSubjectForm({
      name: subject.name || "",
      code: subject.code || "",
      department: subject.department || "",
      year: subject.year || 1,
      semester: subject.semester || 1,
      credit: subject.credit || 3,
      room_type_required: subject.room_type_required || "theory",
      default_consecutive_slots: subject.default_consecutive_slots || 1,
      description: subject.description || "",
    });
    setEditingSubjectId(subject.id);
  }

  function resetTeacherEdit() {
    setTeacherForm(EMPTY_TEACHER);
    setEditingTeacherId("");
  }

  function resetSubjectEdit() {
    setSubjectForm(EMPTY_SUBJECT);
    setEditingSubjectId("");
  }

  async function handleGenerateTimetable() {
    const yearsToGenerate = yearTabs
      .map((item) => ({
        year: item.value,
        sectionIds: catalogue.sections.filter((section) => section.year === item.value).map((section) => section.id),
      }))
      .filter((item) => item.sectionIds.length > 0);

    if (!yearsToGenerate.length) {
      setStatusMessage("Add at least one section before generating timetables.");
      return;
    }

    setBusy(true);
    try {
      const generatedPairs = await Promise.all(
        yearsToGenerate.map(async ({ year, sectionIds }) => {
          const timetable = await api.generateTimetable({
            name: `${yearTabs.find((item) => item.value === year)?.label || "Year"} Timetable`,
            optimize: optimizeSchedule,
            section_ids: sectionIds,
            replace_existing: true,
          });
          return [year, timetable];
        }),
      );

      const generatedMap = Object.fromEntries(generatedPairs);
      startTransition(() => {
        setYearTimetables(generatedMap);
        setLatestTimetable(generatedMap[activeYear] || generatedPairs[0]?.[1] || null);
      });
      setStatusMessage("Year-wise timetables generated.");
    } catch (error) {
      setStatusMessage(error.message);
    } finally {
      setBusy(false);
    }
  }

  async function handleRegenerateSection() {
    if (!activeTimetable || viewMode !== "section" || !referenceId) {
      setStatusMessage("Choose a section view before running partial regeneration.");
      return;
    }

    await wrapAction(async () => {
      const timetable = await api.regenerateTimetable(activeTimetable.id, {
        name: `${activeTimetable.name} - Partial Refresh`,
        optimize: optimizeSchedule,
        section_ids: [referenceId],
      });
      setLatestTimetable(timetable);
      setYearTimetables((current) => ({ ...current, [activeYear]: timetable }));
    }, "Selected section regenerated.");
  }

  async function handleShuffleTimetable() {
    if (!activeTimetable) {
      setStatusMessage("Generate a timetable before shuffling.");
      return;
    }

    await wrapAction(async () => {
      const timetable = await api.regenerateTimetable(activeTimetable.id, {
        name: `${activeTimetable.name} - Shuffled`,
        optimize: optimizeSchedule,
        shuffle: true,
      });
      setLatestTimetable(timetable);
      setYearTimetables((current) => ({ ...current, [activeYear]: timetable }));
      setSelectedEntry(null);
    }, "Timetable shuffled.");
  }

  async function handleMoveEntry(entryId, day, slotIndex) {
    if (!activeTimetable) {
      return;
    }
    await wrapAction(async () => {
      const updated = await api.updateEntry(activeTimetable.id, entryId, { day, slot_index: slotIndex });
      setLatestTimetable(updated);
      setYearTimetables((current) => ({ ...current, [activeYear]: updated }));
      const nextEntry = updated.entries.find((entry) => entry.id === entryId);
      setSelectedEntry(nextEntry || null);
    }, `Moved class to ${day}, slot ${slotIndex + 1}.`);
  }

  return (
    <Router>
      <div className="app-layout">
        <Sidebar />
        <main className="main-content">
          <div className="app-shell">
            <header className="hero">
        <div>
          <span className="eyebrow">FastAPI + React + MongoDB + CSP</span>
          <h1>Semester-aware College Timetable Generator</h1>
          <p>
            Build master data, use saved or import year-wise CSV inputs, generate schedules with a constraint solver, and switch
            between even or odd semester timetables without losing conflict checks.
          </p>
        </div>
        <div className="hero-actions">
          <button type="button" className="button button--secondary" onClick={handleLoadSampleData} disabled={busy}>
            Generate From Saved Data
          </button>
          <button type="button" className="button button--primary" onClick={handleGenerateTimetable} disabled={busy}>
            All Years Timetable
          </button>
          <button
            type="button"
            className="button button--primary button--soft"
            onClick={handleGenerateTimetable}
            disabled={busy}
          >
            Generate Timetable
          </button>
        </div>
      </header>

      <section className="stats-row">
        <StatCard label="Teachers" value={catalogue.teachers.length} />
        <StatCard label="Subjects" value={catalogue.subjects.length} tone="amber" />
        <StatCard label="Rooms" value={catalogue.rooms.length} tone="green" />
        <StatCard label="Active Year" value={yearTabs.find((item) => item.value === activeYear)?.label || "1st"} tone="rose" />
      </section>

      <Routes>
        <Route path="/" element={
      <section className="input-studio input-studio--dashboard card panel">
        <div className="section-heading section-heading--row">
          <div>
            <h2>Input Studio</h2>
            <p>Enter year-wise teachers, subjects, rooms, and section data in a horizontal dashboard before generating timetables.</p>
          </div>
          <span className="pill pill--warning">Inputs arranged row-wise</span>
        </div>
        <div className="year-tabs" role="tablist" aria-label="Academic year selector">
          {yearTabs.map((item) => (
            <button
              key={item.value}
              type="button"
              role="tab"
              aria-selected={activeYear === item.value}
              className={`year-tab ${activeYear === item.value ? "year-tab--active" : ""}`}
              onClick={() => setActiveYear(item.value)}
            >
              {item.label}
            </button>
          ))}
        </div>
        <div className="input-studio-summary">
          <span className="input-studio-summary__label">Selected Year</span>
          <strong>{yearTabs.find((item) => item.value === activeYear)?.label}</strong>
          <p>Use this year as the main context for section and subject planning.</p>
        </div>
        <div className="input-studio-grid">
          <form className="panel card stack-form" onSubmit={handleTeacherSubmit}>
            <div className="section-heading">
              <h3>Add Teacher</h3>
              <p>Availability and teaching limits become hard constraints in the generator.</p>
            </div>
            <div className="form-grid">
              <label>
                Name
                <input value={teacherForm.name} onChange={(event) => setTeacherForm((current) => ({ ...current, name: event.target.value }))} />
              </label>
              <label>
                Code
                <input value={teacherForm.code} onChange={(event) => setTeacherForm((current) => ({ ...current, code: event.target.value }))} />
              </label>
              <label>
                Department
                <input
                  value={teacherForm.department}
                  onChange={(event) => setTeacherForm((current) => ({ ...current, department: event.target.value }))}
                />
              </label>
              <label>
                Email
                <input value={teacherForm.email} onChange={(event) => setTeacherForm((current) => ({ ...current, email: event.target.value }))} />
              </label>
              <label>
                Max / Day
                <input
                  type="number"
                  min="1"
                  max="8"
                  value={teacherForm.max_periods_per_day}
                  onChange={(event) =>
                    setTeacherForm((current) => ({ ...current, max_periods_per_day: Number(event.target.value) }))
                  }
                />
              </label>
              <label>
                Max / Week
                <input
                  type="number"
                  min="1"
                  max="40"
                  value={teacherForm.max_periods_per_week}
                  onChange={(event) =>
                    setTeacherForm((current) => ({ ...current, max_periods_per_week: Number(event.target.value) }))
                  }
                />
              </label>
            </div>
            <AvailabilityEditor
              value={teacherForm.availability}
              onChange={(availability) => setTeacherForm((current) => ({ ...current, availability }))}
              slotLabels={slotLabels}
              title="Use custom teacher availability"
            />
            <button type="submit" className="button button--primary" disabled={busy}>
              {editingTeacherId ? "Update Teacher" : "Save Teacher"}
            </button>
            {editingTeacherId ? (
              <button type="button" className="button button--ghost" onClick={resetTeacherEdit} disabled={busy}>
                Cancel Edit
              </button>
            ) : null}
            <div className="entity-picker">
              <label>
                Load Existing Teacher
                <select onChange={(event) => {
                  const teacher = catalogue.teachers.find((item) => item.id === event.target.value);
                  if (teacher) {
                    loadTeacherForEdit(teacher);
                  }
                }} value={editingTeacherId || ""}>
                  <option value="">Select a teacher to edit</option>
                  {catalogue.teachers.map((teacher) => (
                    <option key={teacher.id} value={teacher.id}>
                      {teacher.name} ({teacher.code})
                    </option>
                  ))}
                </select>
              </label>
            </div>
          </form>

          <form className="panel card stack-form" onSubmit={handleSubjectSubmit}>
            <div className="section-heading">
              <h3>Add Subject</h3>
              <p>Subjects are entered year-wise with weekly credit and semester details for placement.</p>
            </div>
            <div className="form-grid">
              <label>
                Name
                <input value={subjectForm.name} onChange={(event) => setSubjectForm((current) => ({ ...current, name: event.target.value }))} />
              </label>
              <label>
                Code
                <input value={subjectForm.code} onChange={(event) => setSubjectForm((current) => ({ ...current, code: event.target.value }))} />
              </label>
              <label>
                Department
                <input
                  value={subjectForm.department}
                  onChange={(event) => setSubjectForm((current) => ({ ...current, department: event.target.value }))}
                />
              </label>
              <label>
                Year
                <select value={subjectForm.year} onChange={(event) => setSubjectForm((current) => ({ ...current, year: Number(event.target.value) }))}>
                  {[1, 2, 3, 4].map((year) => (
                    <option key={year} value={year}>
                      {year} Year
                    </option>
                  ))}
                </select>
              </label>
              <label>
                Credit / Week
                <input
                  type="number"
                  min="1"
                  max="4"
                  value={subjectForm.credit}
                  onChange={(event) => setSubjectForm((current) => ({ ...current, credit: Number(event.target.value) }))}
                />
              </label>
              <label>
                Room Type
                <select
                  value={subjectForm.room_type_required}
                  onChange={(event) =>
                    setSubjectForm((current) => {
                      const roomType = event.target.value;
                      return {
                        ...current,
                        room_type_required: roomType,
                        credit: roomType === "lab" ? 1 : current.credit,
                        default_consecutive_slots: roomType === "lab" ? 2 : 1,
                      };
                    })
                  }
                >
                  <option value="theory">Theory</option>
                  <option value="lab">Lab</option>
                  <option value="any">Any</option>
                </select>
              </label>
              <label>
                Consecutive Slots
                <input
                  type="number"
                  min="1"
                  max="2"
                  value={subjectForm.default_consecutive_slots}
                  onChange={(event) =>
                    setSubjectForm((current) => ({
                      ...current,
                      default_consecutive_slots: Number(event.target.value),
                    }))
                  }
                />
              </label>
            </div>
            <label>
              Description
              <textarea
                rows="3"
                value={subjectForm.description}
                onChange={(event) => setSubjectForm((current) => ({ ...current, description: event.target.value }))}
              />
            </label>
            <button type="submit" className="button button--primary" disabled={busy}>
              {editingSubjectId ? "Update Subject" : "Save Subject"}
            </button>
            {editingSubjectId ? (
              <button type="button" className="button button--ghost" onClick={resetSubjectEdit} disabled={busy}>
                Cancel Edit
              </button>
            ) : null}
            <div className="entity-picker">
              <label>
                Load Existing Subject
                <select onChange={(event) => {
                  const subject = catalogue.subjects.find((item) => item.id === event.target.value);
                  if (subject) {
                    loadSubjectForEdit(subject);
                  }
                }} value={editingSubjectId || ""}>
                  <option value="">Select a subject to edit</option>
                  {catalogue.subjects.map((subject) => (
                    <option key={subject.id} value={subject.id}>
                      {subject.name} ({subject.code})
                    </option>
                  ))}
                </select>
              </label>
            </div>
          </form>

          <form className="panel card stack-form" onSubmit={handleRoomSubmit}>
            <div className="section-heading">
              <h3>Add Room</h3>
              <p>Room type and capacity help the solver place labs and avoid undersized rooms.</p>
            </div>
            <div className="form-grid">
              <label>
                Name
                <input value={roomForm.name} onChange={(event) => setRoomForm((current) => ({ ...current, name: event.target.value }))} />
              </label>
              <label>
                Code
                <input value={roomForm.code} onChange={(event) => setRoomForm((current) => ({ ...current, code: event.target.value }))} />
              </label>
              <label>
                Capacity
                <input
                  type="number"
                  min="1"
                  max="500"
                  value={roomForm.capacity}
                  onChange={(event) => setRoomForm((current) => ({ ...current, capacity: Number(event.target.value) }))}
                />
              </label>
              <label>
                Room Type
                <select
                  value={roomForm.room_type}
                  onChange={(event) => setRoomForm((current) => ({ ...current, room_type: event.target.value }))}
                >
                  <option value="theory">Theory</option>
                  <option value="lab">Lab</option>
                  <option value="any">Any</option>
                </select>
              </label>
            </div>
            <label>
              Building
              <input
                value={roomForm.building}
                onChange={(event) => setRoomForm((current) => ({ ...current, building: event.target.value }))}
              />
            </label>
            <AvailabilityEditor
              value={roomForm.availability}
              onChange={(availability) => setRoomForm((current) => ({ ...current, availability }))}
              slotLabels={slotLabels}
              title="Use custom room availability"
            />
            <button type="submit" className="button button--primary" disabled={busy}>
              Save Room
            </button>
          </form>

        </div>
      </section>
        } />
        <Route path="/output" element={
      <section className="output-page">
        <article className="output-hero card panel">
          <div className="output-hero__top section-heading section-heading--row">
            <div>
              <h2>Timetable Output</h2>
              <p>{yearTabs.find((item) => item.value === activeYear)?.label} generated timetable is shown here.</p>
            </div>
            <span className={`pill ${activeTimetable?.summary?.success ? "pill--success" : "pill--warning"}`}>
              {activeTimetable ? activeTimetable.summary.message : "No timetable yet"}
            </span>
          </div>

          <div className="year-tabs year-tabs--output">
            {yearTabs.map((item) => (
              <button
                key={item.value}
                type="button"
                className={`year-tab ${activeYear === item.value ? "year-tab--active" : ""}`}
                onClick={() => setActiveYear(item.value)}
              >
                {item.label}
              </button>
            ))}
          </div>

          <div className="output-action-row">
            <span className="output-saved-chip">
              Saved view to {latestTimetable ? new Date(latestTimetable.generated_at).toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "short" }) : "current view"}
            </span>
            <div className="output-view-switch">
              <button
                type="button"
                className={`button button--ghost ${outputViewMode === "week" ? "button--active" : ""}`}
                onClick={() => setOutputViewMode("week")}
              >
                Week View
              </button>
              <button
                type="button"
                className={`button button--ghost ${outputViewMode === "day" ? "button--active" : ""}`}
                onClick={() => setOutputViewMode("day")}
              >
                Day View
              </button>
            </div>
          </div>
        </article>

        <article className="output-grid card panel">
          {viewData.conflicts?.length ? (
            <div className="conflict-banner">
              {viewData.conflicts.map((conflict) => (
                <p key={`${conflict.entry_id}-${conflict.message}`}>{conflict.message}</p>
              ))}
            </div>
          ) : null}

          <TimetableGrid
            timetable={activeTimetable}
            entries={viewData.entries}
            viewMode={viewMode}
            catalogue={catalogueMaps}
            onMoveEntry={handleMoveEntry}
            onSelectEntry={setSelectedEntry}
            selectedEntryId={selectedEntry?.id}
          />
        </article>

        <article className="output-footer card panel">
          <EntryEditor
            hasTimetable={Boolean(activeTimetable)}
            busy={busy}
            onShuffle={handleShuffleTimetable}
          />
        </article>
      </section>
        } />
      </Routes>
          </div>
        </main>
      </div>
    </Router>
  );
}
