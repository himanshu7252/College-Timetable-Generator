# Project Setup Guide - Run Without Errors

## Prerequisites

1. **Python 3.11+** (already installed)
2. **Node.js 18+** (for frontend)
3. **MongoDB** (local or cloud)

---

## Step 1: Install MongoDB

### Option A: Local MongoDB (Recommended for development)

**Windows:**
1. Download [MongoDB Community Server](https://www.mongodb.com/try/download/community)
2. Run installer, select "Install MongoDB as a Service"
3. MongoDB will auto-start at `localhost:27017`

**Verify MongoDB is running:**
```powershell
# Should return "ok": 1
Invoke-RestMethod -Uri "mongodb://localhost:27017/admin" -Method Get
```

### Option B: MongoDB Atlas (Cloud - No local setup needed)

1. Go to [mongodb.com/cloud/atlas](https://www.mongodb.com/cloud/atlas)
2. Create free account → Create cluster → Get connection string
3. Update `.env` file:
   ```
   MONGO_URI=mongodb+srv://username:password@cluster.mongodb.net/college_timetable
   ```

---

## Step 2: Backend Setup

**1. Navigate to backend:**
```powershell
cd "c:\Users\himan\OneDrive\Documents\New project\backend"
```

**2. Activate virtual environment:**
```powershell
.\.venv\Scripts\Activate.ps1
```

**3. Install dependencies (if not already installed):**
```powershell
pip install -r requirements.txt
```

**4. Start backend server:**
```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

**Expected output:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000
Press CTRL+C to quit
```

**Verify backend is running:**
```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/health"
# Should return: "status": "ok"
```

---

## Step 3: Frontend Setup

**In a new terminal:**

**1. Navigate to frontend:**
```powershell
cd "c:\Users\himan\OneDrive\Documents\New project\frontend"
```

**2. Install dependencies (first time only):**
```powershell
npm install
```

**3. Start frontend dev server:**
```powershell
npm run dev
```

**Expected output:**
```
Local:   http://localhost:5173/
```

---

## Step 4: Load Sample Data (Optional)

Once both servers are running:

```powershell
Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8000/api/demo/load-sample-data?replace_existing=true"
```

This will seed:
- 9 teachers
- 52 subjects (12 library + 40 regular)
- 5 rooms
- 4 sections

---

## Complete Startup Checklist

- [ ] MongoDB running on `localhost:27017`
- [ ] Backend running on `http://127.0.0.1:8000` (check `/health`)
- [ ] Frontend running on `http://localhost:5173`
- [ ] Can access UI at `http://localhost:5173`
- [ ] Sample data loaded (optional)

---

## Troubleshooting

### Backend won't start
```powershell
# Check if port 8000 is in use
Get-NetTCPConnection -LocalPort 8000

# If in use, kill the process
Stop-Process -Id <PID> -Force

# Then restart backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

### MongoDB connection refused
```powershell
# Check MongoDB is running
Get-Service -Name "MongoDB" | Start-Service

# Or start mongod manually if not installed as service
# (Install MongoDB Community first)
```

### Frontend can't connect to backend
- Check backend is running on `http://127.0.0.1:8000`
- Check CORS in backend config allows `http://localhost:5173`
- Clear browser cache and reload

### Port 5173 already in use
```powershell
# Use different port
npm run dev -- --port 5174
```

---

## Quick Commands Reference

```powershell
# Terminal 1: Backend
cd backend
.\.venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000

# Terminal 2: Frontend
cd frontend
npm run dev

# Terminal 3 (Optional): Load sample data
Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8000/api/demo/load-sample-data?replace_existing=true"
```

---

## Environment Variables (.env)

Create `.env` file in `backend/` directory:

```
MONGO_URI=mongodb://localhost:27017
MONGO_DB=college_timetable
APP_ENV=development
API_HOST=127.0.0.1
API_PORT=8000
```

---

Done! Your project should now run without errors.
