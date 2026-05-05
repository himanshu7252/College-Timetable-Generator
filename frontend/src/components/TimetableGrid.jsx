import { Fragment, useRef, useState } from "react";

function describeEntry(entry, viewMode, catalogue) {
  const subject = catalogue.subjects[entry.subject_id]?.name || "Unknown Subject";
  const teacher = catalogue.teachers[entry.teacher_id]?.name || "Unknown Teacher";
  const room = catalogue.rooms[entry.room_id]?.name || "Unknown Room";
  const section = catalogue.sections[entry.section_id]?.name || "Unknown Section";

  if (viewMode === "teacher") {
    return { title: subject, meta: `${section} | ${room}` };
  }
  if (viewMode === "room") {
    return { title: subject, meta: `${section} | ${teacher}` };
  }
  return { title: subject, meta: `${teacher} | ${room}` };
}

export default function TimetableGrid({
  timetable,
  entries,
  viewMode,
  catalogue,
  onMoveEntry,
  onSelectEntry,
  selectedEntryId,
}) {
  const draggedEntryRef = useRef(null);
  const [draggedEntryId, setDraggedEntryId] = useState(null);

  if (!timetable) {
    return (
      <div className="card grid-empty">
        <h3>No Timetable Yet</h3>
        <p>Generate a timetable or load sample data to see the weekly grid.</p>
      </div>
    );
  }

  function handleDrop(event, day, slotIndex) {
    event.preventDefault();
    const entryId = event.dataTransfer.getData("text/plain");
    const payload = event.dataTransfer.getData("application/json");
    if (entryId && payload) {
      const draggedPayload = JSON.parse(payload);
      const fitsInTarget =
        slotIndex + draggedPayload.duration <= timetable.slot_labels.length &&
        !entries.some((entry) => {
          if (entry.day !== day) {
            return false;
          }
          const draggedStart = slotIndex;
          const draggedEnd = slotIndex + draggedPayload.duration - 1;
          const entryStart = entry.slot_index;
          const entryEnd = entry.slot_index + entry.duration - 1;
          return !(draggedEnd < entryStart || draggedStart > entryEnd);
        });

      if (fitsInTarget) {
        onMoveEntry(entryId, day, slotIndex);
      }
    } else if (entryId) {
      onMoveEntry(entryId, day, slotIndex);
    }
  }

  function handleDragStart(event, entry) {
    event.dataTransfer.setData("text/plain", entry.id);
    event.dataTransfer.setData(
      "application/json",
      JSON.stringify({ id: entry.id, duration: entry.duration })
    );
    draggedEntryRef.current = { id: entry.id, duration: entry.duration };
    setDraggedEntryId(entry.id);
  }

  function handleDragEnd() {
    draggedEntryRef.current = null;
    setDraggedEntryId(null);
  }

  function isSlotOccupied(day, slotIndex) {
    return entries.some(
      (entry) => entry.day === day && entry.slot_index <= slotIndex && entry.slot_index + entry.duration > slotIndex
    );
  }

  function canDropHere(day, slotIndex) {
    const draggedEntry = draggedEntryRef.current;
    if (!draggedEntry) {
      return false;
    }
    if (slotIndex + draggedEntry.duration > timetable.slot_labels.length) {
      return false;
    }
    for (let offset = 0; offset < draggedEntry.duration; offset += 1) {
      if (isSlotOccupied(day, slotIndex + offset)) {
        return false;
      }
    }
    return true;
  }

  return (
    <div className="timetable-wrapper card">
      <div className="timetable-grid">
        <div className="timetable-cell timetable-cell--header">Slot</div>
        {timetable.days.map((day) => (
          <div key={day} className="timetable-cell timetable-cell--header">
            {day}
          </div>
        ))}

        {timetable.slot_labels.map((slotLabel, slotIndex) => (
          <Fragment key={slotLabel}>
            <div key={`${slotLabel}-label`} className="timetable-cell timetable-cell--slot">
              {slotLabel}
            </div>
            {timetable.days.map((day) => {
              const startingEntry = entries.find(
                (entry) => entry.day === day && entry.slot_index === slotIndex
              );
              const spanningEntry = entries.find(
                (entry) =>
                  entry.day === day &&
                  entry.slot_index < slotIndex &&
                  entry.slot_index + entry.duration > slotIndex
              );
              const dropAllowed = !startingEntry && !spanningEntry;

              return (
                <div
                  key={`${day}-${slotLabel}`}
                  className={`timetable-cell ${spanningEntry ? "timetable-cell--ghost" : ""} ${
                    dropAllowed && canDropHere(day, slotIndex) ? "timetable-cell--dropzone" : ""
                  }`}
                  onDragOver={dropAllowed ? (event) => event.preventDefault() : undefined}
                  onDrop={dropAllowed ? (event) => handleDrop(event, day, slotIndex) : undefined}
                >
                  {startingEntry ? (
                    <button
                      type="button"
                      className={`entry-card ${selectedEntryId === startingEntry.id ? "entry-card--selected" : ""} ${
                        draggedEntryId === startingEntry.id ? "entry-card--dragging" : ""
                      }`}
                      draggable
                      onClick={() => onSelectEntry(startingEntry)}
                      onDragStart={(event) => handleDragStart(event, startingEntry)}
                      onDragEnd={handleDragEnd}
                    >
                      <strong>{describeEntry(startingEntry, viewMode, catalogue).title}</strong>
                      <span>{describeEntry(startingEntry, viewMode, catalogue).meta}</span>
                      {startingEntry.duration > 1 ? <small>{startingEntry.duration} consecutive slots</small> : null}
                    </button>
                  ) : spanningEntry ? (
                    <span className="ghost-label">Continues</span>
                  ) : null}
                </div>
              );
            })}
          </Fragment>
        ))}
      </div>
    </div>
  );
}
