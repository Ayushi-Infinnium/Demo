# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**ClarityGuard** is an AI-powered harmful speech detection dashboard that analyzes audio and video files to detect:
- Hate speech & profanity
- Threats & aggressive language
- Nudity & explicit content
- Violence & weapons

Full-stack: Angular 17 frontend, FastAPI backend, SQLite database with mock AI services (real AI models can be integrated).

## Architecture

### Tech Stack
- **Frontend**: Angular 17 (standalone components), Angular Material, Chart.js, ng2-charts
- **Backend**: Python FastAPI, SQLAlchemy ORM, SQLite
- **AI Services**: Mock services (production: OpenAI Whisper, YOLOv8n, NudeNet)

### Directory Structure
```
backend/
├── app/
│   ├── main.py                    # FastAPI app entry, CORS setup, router registration
│   ├── database.py                # SQLAlchemy models (Job, Detection, Settings)
│   ├── routers/
│   │   ├── upload.py              # File upload with unique filename generation
│   │   ├── jobs.py                # Job list & details (FIXED: job_id as str, not UUID)
│   │   ├── analysis.py            # Analysis orchestration, background tasks, mock services
│   │   ├── reports.py             # CSV/PDF export (FIXED: job_id as str)
│   │   ├── insights.py            # Analytics aggregation
│   │   └── settings.py            # Configuration persistence
│   └── services/
│       ├── mock_services.py       # Mock AI services for testing (returns synthetic detections)
│       ├── audio_utils.py         # Waveform extraction with librosa
│       ├── whisper_service.py     # Audio transcription (requires openai-whisper)
│       ├── speech_analyzer.py     # Keyword-based NLP analysis
│       ├── yolo_service.py        # Video frame analysis (requires ultralytics)
│       └── nudenet_service.py     # Explicit content detection (requires nudenet)
├── requirements.txt               # Python dependencies (includes mock services)
└── .env                          # DB_URL, CORS_ORIGINS, upload directories

frontend/
├── src/app/
│   ├── components/
│   │   ├── upload-dashboard/      # Drag-drop, progress bars, analyze trigger
│   │   ├── analysis-results/      # Waveform (Chart.js), detection timeline, export
│   │   ├── incident-reports/      # Table with filtering, bulk export
│   │   ├── insights/              # Charts (bar/pie/line), statistics
│   │   └── settings/              # Language selector, threshold sliders
│   ├── services/
│   │   └── api.service.ts         # HTTP client for all endpoints
│   ├── models/
│   │   └── types.ts               # TypeScript interfaces (Job, Detection, etc.)
│   ├── app.component.ts           # Sidebar navigation
│   └── app.routes.ts              # Routing config
├── package.json                   # Angular 17 + Material + Chart.js
└── angular.json                   # Build configuration (notice: --poll=2000 for Windows dev)
```

### Database Schema

**jobs** table:
- `id` (String, PK): UUID stored as string for SQLite compatibility
- `filename`, `file_type`, `file_path`: Metadata
- `status`: pending → processing → completed (or failed)
- `duration_seconds`, `error_message`, `created_at`, `analyzed_at`

**detections** table:
- `job_id` (FK to jobs.id): Links to parent job
- `category`: hate_speech, nudity, violence, threat
- `confidence`: 0.0–1.0 (higher = more confident)
- `severity`: low, medium, high
- `timestamp_start/end`: When detected in seconds
- `transcript_snippet`: Text snippet for audio detections
- `frame_number`: Frame index for video detections

**settings** table:
- Singleton row (id=1)
- `language`: User preference
- `threshold_*`: Confidence thresholds per category (0.0–1.0)

### Key Design Patterns

**UUID Handling (Important Fix)**
- Job IDs stored as `String(36)` in SQLite for compatibility
- All API endpoints accepting `job_id` use `job_id: str`, NOT `UUID`
- Fixed files: `app/routers/analysis.py`, `jobs.py`, `reports.py`
- If adding new endpoints with job_id, use `str` type hint

**Mock Services Fallback**
- `app/services/mock_services.py` provides synthetic detections when real AI services unavailable
- `analysis.py:get_services()` tries real services first, falls back to mock
- Allows full workflow testing without heavy ML dependencies (Whisper, torch, ultralytics)
- Mock services generate realistic random detections for demo/testing

**Background Analysis**
- `POST /api/analyze/{job_id}` returns immediately with `status: processing`
- `run_analysis()` runs as background task via FastAPI's `BackgroundTasks`
- Frontend polls `/api/jobs` every 3 seconds to detect completion

**File Uploads**
- Unique filenames generated with `{timestamp}_{random_suffix}_{original_name}`
- Stored in `uploads/` directory (configurable via `.env`)
- Returns list of job IDs for tracking

## Common Development Tasks

### Backend

**Start dev server:**
```bash
cd backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
API available at `http://localhost:8000`, docs at `/docs`

**Run analysis on a job (manually):**
```bash
curl -X POST http://localhost:8000/api/analyze/{job_id} \
  -H "Content-Type: application/json" -d '{}'
```

**Check job status:**
```bash
curl http://localhost:8000/api/jobs/{job_id}
```

**Add a new API endpoint:**
1. Create router in `app/routers/`
2. Include in `app/main.py`: `app.include_router(router, prefix="/api")`
3. If endpoint accesses jobs by ID, use `job_id: str` parameter
4. Test with `curl` before frontend integration

### Frontend

**Start dev server:**
```bash
cd frontend
npm start
# or
ng serve --host 0.0.0.0 --port 4200 --poll=2000 --disable-host-check
```
App available at `http://localhost:4200`

**Run tests:**
```bash
ng test
```

**Build for production:**
```bash
ng build
```

**Add a new component:**
- Use Angular Material for UI consistency (mat-card, mat-button, mat-icon, etc.)
- Inject `ApiService` for HTTP calls
- Use standalone components (no NgModule needed)
- Example: `ng generate component components/my-feature --standalone`

### Testing the Workflow

1. **Upload a file**: Frontend drag-drop → `/api/upload` → job created with `status: pending`
2. **Analyze**: Click "Analyze" → `/api/analyze/{job_id}` → status → `processing`
3. **Poll**: Frontend polls `/api/jobs` every 3 seconds
4. **Complete**: Analysis finishes → status → `completed`, detections stored
5. **View**: `/api/jobs/{job_id}` returns job + detections, frontend renders in results page
6. **Export**: `/api/export/csv/{job_id}` or `/api/export/pdf/{job_id}`

## Important Notes

### UUID/String Conversion
SQLite stores UUIDs as TEXT (string). Always use `job_id: str` in FastAPI route parameters. FastAPI will accept UUID strings and convert them automatically.

### Dependency Installation
Real ML models (Whisper, YOLOv8n, NudeNet) require heavy packages (torch, cuda). By default, mock services activate when real imports fail. To install real services:
```bash
pip install openai-whisper ultralytics nudenet torch torchvision
```
This is optional for development/testing.

### CORS Configuration
Frontend and backend must be on same machine for dev. If running on different machines:
1. Update `.env`: `CORS_ORIGINS=http://{backend_ip}:4200`
2. Frontend `api.service.ts`: Change `apiUrl` to backend IP/port
3. Restart both servers

### Database
SQLite used for development (`clarity_guard.db`). For production, update `.env` `DATABASE_URL` to use SQL Server connection string. Models are dialect-agnostic (SQLAlchemy).

## Key Files to Know

| File | Purpose |
|------|---------|
| `backend/app/routers/analysis.py` | Analysis pipeline, service loading, background tasks |
| `backend/app/services/mock_services.py` | Demo detections for testing |
| `frontend/src/app/services/api.service.ts` | All HTTP calls centralized here |
| `frontend/src/app/components/upload-dashboard/` | Main entry point, file upload, job list |
| `frontend/src/app/components/analysis-results/` | Results display, waveform, export |
| `backend/app/database.py` | SQLAlchemy models (source of truth for DB schema) |

## Troubleshooting

**"Job not found" error when clicking View Results**
- Verify job_id is passed correctly (UUID string format)
- Confirm endpoint uses `job_id: str` parameter, not `UUID`
- Check browser console for actual job_id being sent

**CORS blocked requests**
- Verify `CORS_ORIGINS` in `.env` includes frontend URL
- Restart backend after changes
- Check `Access-Control-Allow-Origin` header in response

**Analysis doesn't complete**
- Check backend logs for errors in `run_analysis()`
- Verify mock services are loading (look for "Loaded mock AI services" in startup)
- If using real services, ensure dependencies installed

**Frontend not compiling**
- Clear Angular cache: `rm -rf .angular/cache` (or `rmdir /s .angular` on Windows)
- Reinstall node_modules: `rm -rf node_modules && npm install`
- Use polling for Windows: `ng serve --poll=2000`

**Database file corrupted**
- Delete `clarity_guard.db`, it will be recreated on next backend startup
- Database is re-initialized via `init_db()` in `main.py`