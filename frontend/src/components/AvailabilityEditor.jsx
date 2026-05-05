const WEEK_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"];

function buildFullAvailability(slotLabels) {
  return WEEK_DAYS.reduce((accumulator, day) => {
    accumulator[day] = slotLabels.map((_, index) => index);
    return accumulator;
  }, {});
}

export default function AvailabilityEditor({ value, onChange, slotLabels, title }) {
  const enabled = Object.keys(value || {}).length > 0;

  function toggleAvailabilityEditor() {
    if (enabled) {
      onChange({});
      return;
    }
    onChange(buildFullAvailability(slotLabels));
  }

  function toggleSlot(day, slotIndex) {
    const next = { ...(value || {}) };
    const current = new Set(next[day] || []);
    if (current.has(slotIndex)) {
      current.delete(slotIndex);
    } else {
      current.add(slotIndex);
    }
    next[day] = Array.from(current).sort((left, right) => left - right);
    onChange(next);
  }

  return (
    <div className="availability-editor">
      <label className="toggle-row">
        <input type="checkbox" checked={enabled} onChange={toggleAvailabilityEditor} />
        <span>{title}</span>
      </label>
      <p className="muted">Leave this off to allow all weekly slots. Turn it on to mark only the allowed slots.</p>
      {enabled ? (
        <div className="availability-grid">
          {WEEK_DAYS.map((day) => (
            <div key={day} className="availability-column">
              <strong>{day}</strong>
              {slotLabels.map((slotLabel, slotIndex) => {
                const active = (value[day] || []).includes(slotIndex);
                return (
                  <button
                    key={`${day}-${slotLabel}`}
                    type="button"
                    className={`chip ${active ? "chip--active" : ""}`}
                    onClick={() => toggleSlot(day, slotIndex)}
                  >
                    {slotLabel}
                  </button>
                );
              })}
            </div>
          ))}
        </div>
      ) : null}
    </div>
  );
}

