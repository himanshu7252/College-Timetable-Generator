# Deployment Guide

## Local Development

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Use the virtual environment above instead of the global Python installation. The backend depends on the package versions pinned in `backend/requirements.txt`, including Pydantic v2.

### Frontend

```bash
cd frontend
npm install
copy .env.example .env
npm run dev
```

### MongoDB

Use a local MongoDB server or start one with Docker:

```bash
docker compose up -d
```

## Render

1. Create a MongoDB database using MongoDB Atlas.
2. Create a new Web Service for `backend`.
3. Set build command: `pip install -r requirements.txt`
4. Set start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Set environment variables:
   - `MONGO_URI`
   - `MONGO_DB`
   - `CORS_ORIGINS` pointing to the deployed frontend URL
6. Deploy the `frontend` directory as a Static Site:
   - Build command: `npm install && npm run build`
   - Publish directory: `dist`
   - Environment variable: `VITE_API_BASE_URL=https://your-backend.onrender.com/api`

## Railway

1. Create a new Railway project.
2. Add MongoDB from Railway or connect Atlas.
3. Deploy the `backend` directory as a Python service with the same start command:

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

4. Deploy the `frontend` directory as a separate service or static build.
5. Set `VITE_API_BASE_URL` to the public backend URL plus `/api`.

## Streamlit Cloud

Streamlit Cloud is best treated as a lightweight companion demo for this project rather than the primary deployment target, because the main UI is a React app.

1. Deploy the FastAPI backend to Render or Railway first.
2. Build a small Streamlit client that calls the deployed FastAPI API if you want a Python-only showcase.
3. Store the backend URL as an environment variable such as `API_BASE_URL`.
4. Reuse the same MongoDB instance that the backend already uses.

For the complete product experience with the React dashboard, use Render or Railway.

## Optional Frontend-Only Preview

If you want a quick shareable UI demo, you can deploy only the frontend to Netlify or Vercel and point it to a hosted backend API.

## Notes for Production

- Move MongoDB to a managed service such as Atlas.
- Add authentication for the admin dashboard.
- Add caching for analytics-heavy queries.
- Add background jobs if generation time becomes large for many sections.
