import { useState } from "react";

const YEAR_OPTIONS = [
  { year: 1, label: "1st Year" },
  { year: 2, label: "2nd Year" },
  { year: 3, label: "3rd Year" },
  { year: 4, label: "4th Year" },
];

function getStatusLabel(importState) {
  if (!importState) {
    return "Not Imported";
  }
  if (importState.errors?.length && !importState.rows?.length) {
    return "Error — see details";
  }
  if (importState.rows?.length) {
    return `Imported — ${importState.rows.length} subjects`;
  }
  return importState.status || "Imported";
}

function YearPreview({ importState }) {
  if (!importState?.rows?.length && !importState?.errors?.length) {
    return null;
  }

  return (
    <div className="csv-preview-stack">
      {importState.errors?.length ? (
        <div className="csv-error-list">
          <h4>Row Errors</h4>
          <ul>
            {importState.errors.map((error, index) => (
              <li key={`${error.row || index}-${error.message}`}>Row {error.row}: {error.message}</li>
            ))}
          </ul>
        </div>
      ) : null}

      {importState.rows?.length ? (
        <div className="csv-preview-table-wrap">
          <table className="csv-preview-table">
            <thead>
              <tr>
                <th>Subject Code</th>
                <th>Subject Name</th>
                <th>Lectures</th>
                <th>Tutorials</th>
                <th>Labs</th>
                <th>Faculty</th>
                <th>Abbrev.</th>
              </tr>
            </thead>
            <tbody>
              {importState.rows.map((row) => (
                <tr key={row.subject_code}>
                  <td>{row.subject_code}</td>
                  <td>{row.subject_name}</td>
                  <td>{row.no_of_lectures}</td>
                  <td>{row.no_of_tutorials}</td>
                  <td>{row.no_of_practical_labs}</td>
                  <td>{row.faculty_name}</td>
                  <td>{row.abbreviation}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : null}
    </div>
  );
}

export default function CsvImportPanel({ yearImports, onImportYear, onGenerateYear, canGenerateYear, busy }) {
  const [files, setFiles] = useState({});

  function handleFileChange(year, file) {
    setFiles((current) => ({ ...current, [year]: file }));
  }

  return (
    <section className="panel card csv-import-panel">
      <div className="section-heading section-heading--row">
        <div>
          <h3>Year-wise CSV Import</h3>
          <p>Upload one CSV per year, preview the parsed rows, then generate that year&apos;s timetable.</p>
        </div>
        <span className="pill pill--warning">CSV source of truth</span>
      </div>

      <div className="csv-import-grid">
        {YEAR_OPTIONS.map(({ year, label }) => {
          const importState = yearImports[year];
          const file = files[year] || null;
          const sectionLabel = `${label} — Import CSV`;

          return (
            <article key={year} className="csv-year-card card panel">
              <div className="section-heading">
                <h4>{sectionLabel}</h4>
                <p>
                  {year === 3
                    ? "Upload the 3rd Year CSV to generate the timetable shown in the 3rd Year output tab."
                    : "This import only updates its own year context and does not overwrite other years."}
                </p>
              </div>

              <label className="csv-file-input">
                CSV File
                <input type="file" accept=".csv" onChange={(event) => handleFileChange(year, event.target.files?.[0] || null)} />
              </label>

              <div className="csv-year-actions">
                <button
                  type="button"
                  className="button button--secondary"
                  disabled={!file || busy}
                  onClick={() => onImportYear(year, file)}
                >
                  Import CSV
                </button>
                <button
                  type="button"
                  className="button button--primary"
                  disabled={!canGenerateYear(year) || busy}
                  onClick={() => onGenerateYear(year)}
                >
                  Generate Timetable
                </button>
              </div>

              <div className="csv-status-row">
                <span className={`pill ${importState?.errors?.length && !importState?.rows?.length ? "pill--warning" : "pill--success"}`}>
                  {getStatusLabel(importState)}
                </span>
                {importState?.section_id ? <span className="muted">Section ready</span> : <span className="muted">Awaiting import</span>}
              </div>

              <p className="csv-note">
                Accepted columns: subject_code, subject_name, no_of_lectures, no_of_tutorials, no_of_practical_labs,
                faculty_name, abbreviation. Legacy subject sheets with name/code/department/room_type_required are
                also converted automatically.
              </p>

              <YearPreview importState={importState} />
            </article>
          );
        })}
      </div>
    </section>
  );
}