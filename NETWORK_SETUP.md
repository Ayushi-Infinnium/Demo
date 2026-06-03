# Frontend to Backend API Connection Setup

## How It Works

**Frontend (Angular)** → **Backend (FastAPI)**

### 1. Frontend Connection (api.service.ts)
The frontend makes HTTP requests to the backend API using the `apiUrl`:
```typescript
private apiUrl = 'http://localhost:8000/api';
```

All HTTP calls go through this URL:
- `POST /api/upload` - Upload files
- `GET /api/jobs` - Get job list
- `POST /api/analyze/{jobId}` - Analyze a job
- `GET /api/export/csv/{jobId}` - Export CSV
- `GET /api/export/pdf/{jobId}` - Export PDF
- etc.

### 2. Backend CORS Configuration (main.py)
The backend allows frontend requests from specific origins:
```python
origins = os.getenv("CORS_ORIGINS", "http://localhost:4200,http://localhost:3000").split(",")
app.add_middleware(CORSMiddleware, allow_origins=origins, ...)
```

CORS (Cross-Origin Resource Sharing) is a security feature that controls which websites can access the API.

---

## Setup for Same Machine (Default)
**Frontend:** `http://localhost:4200`
**Backend:** `http://localhost:8000`

✅ Works out of the box - no configuration needed

---

## Setup for Different Machines (Network)

### Step 1: Find Backend Machine IP
On the machine running the backend, open Command Prompt and run:
```bash
ipconfig
```
Look for "IPv4 Address" (e.g., `192.168.1.100`)

### Step 2: Update Backend CORS Configuration
Create or edit `.env` in the `backend/` folder:
```
CORS_ORIGINS=http://{BACKEND_IP}:4200,http://localhost:4200
```
Example:
```
CORS_ORIGINS=http://192.168.1.100:4200,http://localhost:4200
```

### Step 3: Update Frontend API Service
Edit `frontend/src/app/services/api.service.ts`:

**Before (localhost):**
```typescript
private apiUrl = 'http://localhost:8000/api';
```

**After (network):**
```typescript
private apiUrl = 'http://{BACKEND_IP}:8000/api';
```

Example:
```typescript
private apiUrl = 'http://192.168.1.100:8000/api';
```

### Step 4: Restart Both Servers
**Backend:**
```bash
cd backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

**Frontend:**
```bash
cd frontend
ng serve --host 0.0.0.0 --port 4200 --poll=2000
```

### Step 5: Access from Other Machine
From another machine on the network, open browser and go to:
```
http://{BACKEND_IP}:4200
```

Example:
```
http://192.168.1.100:4200
```

---

## Common Issues & Fixes

### "Connection Refused" Error
- ✅ Check firewall allows port 4200 and 8000
- ✅ Verify backend IP is correct (use `ipconfig`)
- ✅ Ensure both servers are running

### CORS Error: "No 'Access-Control-Allow-Origin' header"
- ✅ Update `.env` CORS_ORIGINS with correct frontend URL
- ✅ Restart backend after changing `.env`
- ✅ Clear browser cache (Ctrl+Shift+Delete)

### Upload Fails with Network URL
- ✅ Ensure api.service.ts points to correct backend IP
- ✅ Check file size isn't too large
- ✅ Verify upload directory has write permissions

### Blank/Loading Page
- ✅ Check browser console (F12) for errors
- ✅ Verify backend is running and accessible
- ✅ Try `http://{BACKEND_IP}:8000` directly to test backend

---

## Example Configuration

**Machine A (Backend):**
- IP: `192.168.1.100`
- Backend running on: `http://192.168.1.100:8000`
- .env: `CORS_ORIGINS=http://192.168.1.100:4200,http://localhost:4200`

**Machine B (Frontend):**
- Access frontend at: `http://192.168.1.100:4200`
- api.service.ts: `private apiUrl = 'http://192.168.1.100:8000/api';`

---

## Testing Connection
From frontend machine, open browser console (F12) and check:
1. Backend accessible: Visit `http://{BACKEND_IP}:8000` - should show API message
2. No CORS errors when making API calls
3. Network tab shows successful API requests (200 status)
