export default function EntryEditor({ hasTimetable, busy, onShuffle }) {
  return (
    <aside className="panel card">
      <div className="section-heading">
        <h3>Shuffle Timetable</h3>
        <p>Rebuild the current timetable with a new placement order so subjects move to different slots.</p>
      </div>
      <p className="muted">
        {hasTimetable
          ? "This keeps the timetable conflict-checked while randomizing the subject positions."
          : "Generate a timetable first, then use shuffle to reshuffle subject positions."}
      </p>
      <button type="button" className="button button--primary" onClick={onShuffle} disabled={!hasTimetable || busy}>
        Shuffle Timetable
      </button>
    </aside>
  );
}
