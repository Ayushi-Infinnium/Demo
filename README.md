# ClarityGuard - AI-Powered Harmful Speech Detection Dashboard

A comprehensive full-stack application for detecting harmful speech (hate speech, profanity, threats) and inappropriate content (nudity, violence) in audio and video files using AI models.

## Tech Stack

- **Frontend**: Angular 17 + Angular Material + Chart.js
- **Backend**: Python FastAPI
- **Database**: SQL Server
- **AI Models**: 
  - OpenAI Whisper (audio transcription)
  - YOLOv8n (video object detection)
  - NudeNet (explicit content detection)

## Features

### Upload Dashboard
- Drag-and-drop file upload (single & multiple)
- Progress bars for upload tracking
- Support for audio (MP3, WAV, M4A, FLAC) and video (MP4, AVI, MOV, MKV)
- Manual analysis trigger with real-time status polling

### Analysis Results
- Waveform visualization with Chart.js
- Detection timeline with timestamps
- Category-based alert badges (high/medium/low severity)
- Transcript snippets for audio detections
- Export to PDF and CSV

### Incident Reports
- Table view of all analyzed files
- Filters: date range, category, severity
- Bulk CSV export
- Detection statistics per file

### Insights Dashboard
- Summary statistics cards
- Bar chart: detections by category
- Line chart: detections over time (30 days)
- Pie chart: severity distribution
- Average confidence metrics

### Settings Panel
- Language preference selector
- Threshold sliders for each alert category (0.0-1.0)
- Real-time persistence to backend

## Project Structure

```
clarity-guard/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app entry point
│   │   ├── database.py          # SQLAlchemy models & connection
│   │   ├── models/
│   │   │   └── schemas.py       # Pydantic models
│   │   ├── routers/
│   │   │   ├── upload.py        # File upload handling
│   │   │   ├── jobs.py          # Job queries
│   │   │   ├── analysis.py      # Analysis orchestration
│   │   │   ├── reports.py       # Export endpoints
│   │   │   ├── insights.py      # Analytics
│   │   │   └── settings.py      # Configuration
│   │   └── services/
│   │       ├── audio_utils.py
│   │       ├── whisper_service.py
│   │       ├── yolo_service.py
│   │       ├── nudenet_service.py
│   │       └── speech_analyzer.py
│   ├── requirements.txt
│   ├── init_db.sql
│   └── .env
│
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── components/
│   │   │   ├── services/
│   │   │   ├── models/
│   │   │   ├── shared/
│   │   │   ├── app.routes.ts
│   │   │   ├── app.component.ts
│   │   │   └── app.component.html
│   │   ├── index.html
│   │   ├── styles.scss
│   │   └── main.ts
│   ├── package.json
│   ├── angular.json
│   └── tsconfig.json
│
└── README.md
```

## Setup Instructions

### Prerequisites
- Node.js 18+ (for Angular)
- Python 3.9+ (for FastAPI)
- SQL Server 2019+ (local or remote)
- CUDA-capable GPU (optional, for faster AI inference)

### Backend Setup

1. **Create SQL Server Database**
   ```bash
   # Run the SQL script (from SQL Server Management Studio or sqlcmd)
   sqlcmd -S localhost -i backend/init_db.sql
   ```

2. **Install Python Dependencies**
   ```bash
   cd backend
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On Linux/Mac:
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Configure Environment**
   - Edit `.env` file with your SQL Server connection string
   - Ensure `CORS_ORIGINS` includes your frontend URL

4. **Run Backend**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```
   - API docs: http://localhost:8000/docs

### Frontend Setup

1. **Install Dependencies**
   ```bash
   cd frontend
   npm install
   ```

2. **Run Development Server**
   ```bash
   npm start
   # or
   ng serve
   ```
   - Open: http://localhost:4200

## API Endpoints

### Upload
- `POST /api/upload` - Upload audio/video files

### Jobs
- `GET /api/jobs` - List all jobs
- `GET /api/jobs/{job_id}` - Get job details with detections
- `GET /api/jobs/{job_id}/waveform` - Get waveform data

### Analysis
- `POST /api/analyze/{job_id}` - Trigger analysis

### Reports
- `GET /api/export/csv/{job_id}` - Export detections as CSV
- `GET /api/export/pdf/{job_id}` - Generate PDF report

### Insights
- `GET /api/insights` - Get aggregated statistics

### Settings
- `GET /api/settings` - Get current settings
- `PUT /api/settings` - Update settings

## Alert Categories

1. **Hate Speech / Profanity** - Offensive language detected via Whisper + NLP
2. **Nudity / Adult Content** - Explicit visual content via NudeNet
3. **Violence / Weapons** - Violent scenes or weapons via YOLOv8n
4. **Threatening Language** - Aggressive/threatening verbal content

## Theme

- **Primary**: Blue (#1565C0)
- **Background**: Light Blue-White (#F5F8FF)
- **Alert High**: Red (#D32F2F)
- **Alert Medium**: Orange (#F57C00)
- **Alert Low**: Yellow (#FBC02D)

## Development Phases

- **Phase 1**: Project scaffolding ✅
- **Phase 2**: Upload & job management APIs
- **Phase 3**: AI analysis services
- **Phase 4**: Results page & export
- **Phase 5**: Insights dashboard & settings

## Performance Notes

- Whisper model loading: ~30s first run, cached after
- Video processing: 1-2 min per 10 min video
- Waveform visualization: ~1000 data points for 10 min audio
- Results cached in DB for fast retrieval

## Troubleshooting

**Database Connection Error**
- Verify SQL Server is running
- Check connection string in `.env`
- Ensure ODBC Driver 17 is installed

**CORS Issues**
- Verify frontend URL is in `CORS_ORIGINS` env var
- Restart backend after changes

**GPU Not Detected**
- Install CUDA toolkit
- Run: `pip install torch --index-url https://download.pytorch.org/whl/cu118`

## License

MIT
