const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api";

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      ...(options.body instanceof FormData ? {} : { "Content-Type": "application/json" }),
      ...(options.headers || {}),
    },
    ...options,
  });

  if (!response.ok) {
    let detail = `Request failed with status ${response.status}`;
    try {
      const errorPayload = await response.json();
      detail = errorPayload.detail?.message || errorPayload.detail || detail;
      if (errorPayload.detail?.conflicts) {
        detail = `${detail}: ${errorPayload.detail.conflicts.map((item) => item.message).join("; ")}`;
      }
    } catch (error) {
      // Ignore JSON parsing failures and use the generic message above.
    }
    throw new Error(detail);
  }

  if (response.status === 204) {
    return null;
  }
  return response.json();
}

export const api = {
  listTeachers: () => request("/teachers/"),
  createTeacher: (payload) => request("/teachers/", { method: "POST", body: JSON.stringify(payload) }),
  updateTeacher: (teacherId, payload) =>
    request(`/teachers/${teacherId}`, { method: "PUT", body: JSON.stringify(payload) }),
  listSubjects: () => request("/subjects/"),
  createSubject: (payload) => request("/subjects/", { method: "POST", body: JSON.stringify(payload) }),
  updateSubject: (subjectId, payload) =>
    request(`/subjects/${subjectId}`, { method: "PUT", body: JSON.stringify(payload) }),
  listRooms: () => request("/rooms/"),
  createRoom: (payload) => request("/rooms/", { method: "POST", body: JSON.stringify(payload) }),
  listSections: () => request("/sections/"),
  createSection: (payload) => request("/sections/", { method: "POST", body: JSON.stringify(payload) }),
  loadSampleData: () => request("/demo/load-sample-data", { method: "POST" }),
  importCsv: (entityType, file) => {
    const formData = new FormData();
    formData.append("file", file);
    return request(`/imports/${entityType}`, { method: "POST", body: formData });
  },
  generateTimetable: (payload) => request("/timetables/generate", { method: "POST", body: JSON.stringify(payload) }),
  regenerateTimetable: (timetableId, payload) =>
    request(`/timetables/${timetableId}/regenerate`, { method: "POST", body: JSON.stringify(payload) }),
  getLatestTimetable: () => request("/timetables/latest"),
  getTimetableView: (timetableId, mode, referenceId) =>
    request(`/timetables/${timetableId}/view?mode=${mode}&reference_id=${referenceId}`),
  updateEntry: (timetableId, entryId, payload) =>
    request(`/timetables/${timetableId}/entries/${entryId}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    }),
  getConflicts: (timetableId) => request(`/timetables/${timetableId}/conflicts`),
  getExcelExportUrl: (timetableId) => `${API_BASE}/timetables/${timetableId}/export/excel`,
  getPdfExportUrl: (timetableId, mode, referenceId) =>
    `${API_BASE}/timetables/${timetableId}/export/pdf?mode=${mode}&reference_id=${referenceId}`,
};
