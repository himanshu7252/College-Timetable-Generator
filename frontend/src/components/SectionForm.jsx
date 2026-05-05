import { useState } from "react";

import AvailabilityEditor from "./AvailabilityEditor";

const EMPTY_REQUIREMENT = {
  subject_id: "",
  teacher_ids: [],
  weekly_hours: 3,
  room_type: "theory",
  consecutive_slots: 1,
  preferred_days: [],
};

const WEEK_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"];

function buildSubjectDefaults(subjects, subjectId) {
  const subject = subjects.find((item) => item.id === subjectId);
  if (!subject) {
    return null;
  }
  return {
    weekly_hours: subject.credit || 1,
    room_type: subject.room_type_required || "theory",
    consecutive_slots: subject.default_consecutive_slots || 1,
  };
}

export default function SectionForm({ subjects, teachers, slotLabels, onSubmit }) {
  const [form, setForm] = useState({
    name: "",
    code: "",
    program: "",
    year: 1,
    semester: 1,
    strength: 30,
    availability: {},
    subject_requirements: [{ ...EMPTY_REQUIREMENT }],
  });

  function updateRequirement(index, updates) {
    setForm((current) => {
      const subjectRequirements = [...current.subject_requirements];
      subjectRequirements[index] = { ...subjectRequirements[index], ...updates };
      return { ...current, subject_requirements: subjectRequirements };
    });
  }

  async function handleSubmit(event) {
    event.preventDefault();
    await onSubmit(form);
    setForm({
      name: "",
      code: "",
      program: "",
      year: 1,
      semester: 1,
      strength: 30,
      availability: {},
      subject_requirements: [{ ...EMPTY_REQUIREMENT }],
    });
  }

  return (
    <form className="panel card stack-form" onSubmit={handleSubmit}>
      <div className="section-heading">
        <h3>Section Setup</h3>
        <p>Each section defines the AI scheduler’s weekly demand: subject hours, valid teachers, and room type.</p>
      </div>
      <div className="form-grid">
        <label>
          Section Name
          <input value={form.name} onChange={(event) => setForm((current) => ({ ...current, name: event.target.value }))} />
        </label>
        <label>
          Code
          <input value={form.code} onChange={(event) => setForm((current) => ({ ...current, code: event.target.value }))} />
        </label>
        <label>
          Program
          <input value={form.program} onChange={(event) => setForm((current) => ({ ...current, program: event.target.value }))} />
        </label>
        <label>
          Year
          <select value={form.year} onChange={(event) => setForm((current) => ({ ...current, year: Number(event.target.value) }))}>
            {[1, 2, 3, 4].map((year) => (
              <option key={year} value={year}>
                {year} Year
              </option>
            ))}
          </select>
        </label>
        <label>
          Semester
          <input
            type="number"
            min="1"
            max="8"
            value={form.semester}
            onChange={(event) => setForm((current) => ({ ...current, semester: Number(event.target.value) }))}
          />
        </label>
        <label>
          Strength
          <input
            type="number"
            min="1"
            max="300"
            value={form.strength}
            onChange={(event) => setForm((current) => ({ ...current, strength: Number(event.target.value) }))}
          />
        </label>
      </div>

      <AvailabilityEditor
        value={form.availability}
        onChange={(availability) => setForm((current) => ({ ...current, availability }))}
        slotLabels={slotLabels}
        title="Use custom section availability"
      />

      <div className="requirements-block">
        <div className="section-heading section-heading--row">
          <h4>Subject Requirements</h4>
          <button
            type="button"
            className="button button--ghost"
            onClick={() =>
              setForm((current) => ({
                ...current,
                subject_requirements: [...current.subject_requirements, { ...EMPTY_REQUIREMENT }],
              }))
            }
          >
            Add Subject Rule
          </button>
        </div>
        {form.subject_requirements.map((requirement, index) => (
          <div key={`${requirement.subject_id}-${index}`} className="requirement-card">
            <label>
              Subject
              <select
                value={requirement.subject_id}
                onChange={(event) =>
                  updateRequirement(index, {
                    subject_id: event.target.value,
                    ...(buildSubjectDefaults(subjects, event.target.value) || {}),
                  })
                }
              >
                <option value="">Choose a subject</option>
                {subjects.map((subject) => (
                  <option key={subject.id} value={subject.id}>
                    {subject.name} ({subject.code}) - Year {subject.year}, {subject.credit} credit{subject.credit > 1 ? "s" : ""}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Teachers
              <select
                multiple
                value={requirement.teacher_ids}
                onChange={(event) =>
                  updateRequirement(index, {
                    teacher_ids: Array.from(event.target.selectedOptions).map((item) => item.value),
                  })
                }
              >
                {teachers.map((teacher) => (
                  <option key={teacher.id} value={teacher.id}>
                    {teacher.name}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Credit / Week
              <input
                type="number"
                min="1"
                max="12"
                value={requirement.weekly_hours}
                onChange={(event) => updateRequirement(index, { weekly_hours: Number(event.target.value) })}
              />
            </label>
            <label>
              Room Type
              <select
                value={requirement.room_type}
                onChange={(event) => updateRequirement(index, { room_type: event.target.value })}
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
                value={requirement.consecutive_slots}
                onChange={(event) =>
                  updateRequirement(index, { consecutive_slots: Number(event.target.value) })
                }
              />
            </label>
            <label>
              Preferred Days
              <select
                multiple
                value={requirement.preferred_days}
                onChange={(event) =>
                  updateRequirement(index, {
                    preferred_days: Array.from(event.target.selectedOptions).map((item) => item.value),
                  })
                }
              >
                {WEEK_DAYS.map((day) => (
                  <option key={day} value={day}>
                    {day}
                  </option>
                ))}
              </select>
            </label>
            <button
              type="button"
              className="button button--ghost button--danger"
              onClick={() =>
                setForm((current) => ({
                  ...current,
                  subject_requirements: current.subject_requirements.filter((_, itemIndex) => itemIndex !== index),
                }))
              }
              disabled={form.subject_requirements.length === 1}
            >
              Remove Rule
            </button>
          </div>
        ))}
      </div>
      <button type="submit" className="button button--primary">
        Save Section
      </button>
    </form>
  );
}
