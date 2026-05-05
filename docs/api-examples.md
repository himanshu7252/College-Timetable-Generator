# API Examples

These examples assume:

- Backend runs at `http://localhost:8000`
- Frontend runs at `http://localhost:5173`
- API base path is `/api`

## 1. Load sample data

```bash
curl -X POST http://localhost:8000/api/demo/load-sample-data
```

## 2. Create a teacher

```bash
curl -X POST http://localhost:8000/api/teachers/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Dr. Ritu Sharma",
    "code": "T-AI-01",
    "department": "Artificial Intelligence",
    "email": "ritu.sharma@college.edu",
    "availability": {
      "Monday": [0, 1, 2, 3, 4],
      "Tuesday": [0, 1, 2, 3, 4, 5],
      "Wednesday": [0, 1, 2, 3, 4],
      "Thursday": [0, 1, 2, 3, 4, 5],
      "Friday": [0, 1, 2, 3]
    },
    "max_periods_per_day": 5,
    "max_periods_per_week": 22
  }'
```

## 3. Generate a full timetable

```bash
curl -X POST http://localhost:8000/api/timetables/generate \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Semester 1 Master Timetable",
    "optimize": true
  }'
```

## 4. Get the latest timetable

```bash
curl http://localhost:8000/api/timetables/latest
```

## 5. Get a section view

Replace `TIMETABLE_ID` and `SECTION_ID` with values from the latest timetable response.

```bash
curl "http://localhost:8000/api/timetables/TIMETABLE_ID/view?mode=section&reference_id=SECTION_ID"
```

## 6. Drag/drop or manual edit equivalent

```bash
curl -X PATCH http://localhost:8000/api/timetables/TIMETABLE_ID/entries/ENTRY_ID \
  -H "Content-Type: application/json" \
  -d '{
    "day": "Thursday",
    "slot_index": 2,
    "room_id": "ROOM_ID"
  }'
```

## 7. Partially regenerate one section

```bash
curl -X POST http://localhost:8000/api/timetables/TIMETABLE_ID/regenerate \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Semester 1 Master Timetable - Refresh",
    "optimize": true,
    "section_ids": ["SECTION_ID"]
  }'
```

## 8. Import CSV

```bash
curl -X POST http://localhost:8000/api/imports/teachers \
  -F "file=@sample_data/teachers.csv"
```

## 9. Export Excel / PDF

```bash
curl -L http://localhost:8000/api/timetables/TIMETABLE_ID/export/excel --output timetable.xlsx
curl -L "http://localhost:8000/api/timetables/TIMETABLE_ID/export/pdf?mode=section&reference_id=SECTION_ID" --output section.pdf
```

