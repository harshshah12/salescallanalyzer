# 📞 Sales Call Intelligence Platform

> **AI-powered transcription, analysis, and coaching insights for sales teams.**  
> Upload a call recording → get a full performance breakdown in seconds.

---

## Table of Contents

1. [Overview](#overview)
2. [Features](#features)
3. [Architecture](#architecture)
4. [Tech Stack](#tech-stack)
5. [Project Structure](#project-structure)
6. [Prerequisites](#prerequisites)
7. [Installation & Setup](#installation--setup)
8. [Environment Variables](#environment-variables)
9. [Running the Application](#running-the-application)
10. [API Reference](#api-reference)
11. [Application Workflow](#application-workflow)
12. [MongoDB Schema](#mongodb-schema)
13. [AI Analysis Pipeline](#ai-analysis-pipeline)
14. [Testing](#testing)
15. [Deployment](#deployment)
16. [Troubleshooting](#troubleshooting)

---

## Overview

Sales teams conduct hundreds of customer calls every week, yet most organizations have little to no visibility into how those conversations actually unfold. The **Sales Call Intelligence Platform** solves this by:

- **Transcribing** raw audio recordings using OpenAI Whisper
- **Analyzing** conversation quality, agent performance, and customer sentiment using GPT-4o
- **Surfacing** actionable insights through a structured dashboard

**Primary workflow:**
```
Upload Audio → Transcribe → AI Analyze → Generate Insights → Dashboard
```

---

## Features

### 🏠 Main Dashboard
| Feature | Description |
|---|---|
| Total Calls Processed | Running count of all recordings analyzed |
| Sentiment Split | Positive / Neutral / Negative breakdown across all calls |
| Average Call Score | Mean quality score (0–10) across all calls |
| Avg. Call Duration | Average call length in minutes |
| Top Keywords | Most frequently discussed topics across all calls |
| Action Items Total | Aggregate count of follow-up tasks identified |

### 📋 Individual Call Dashboard
| Feature | Description |
|---|---|
| Call Summary | AI-generated overview of purpose, topics, and outcome |
| Call Sentiment | Positive / Neutral / Negative classification |
| Recording Player | Audio playback with synchronized transcript |
| Talk Time Analysis | Agent vs. customer speaking time split (%) |
| Overall Call Score | 0–10 score based on sentiment, behavior, and communication quality |

### 🧑‍💼 Agent Performance Scoring (1–10 per dimension)
- **Communication Clarity** — Clear, concise, easy to understand
- **Politeness** — Respectful, empathetic, professional tone
- **Business Knowledge** — Product and industry expertise
- **Problem Handling** — Objection handling, calm and logical
- **Listening Ability** — Space given to the customer to speak

### 🔍 Business Questionnaire & Keyword Analysis
- Predefined discovery question checklist (customizable)
- Per-call detection of which questions were asked
- Top keywords extracted from transcript

### ✅ Follow-Up Actions & AI Notes
- Structured action items extracted from the conversation
- Positive and negative behavioral observations

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        CLIENT (Browser)                      │
│              HTML / CSS / JS  — Jinja2 Templates            │
└──────────────────────────┬──────────────────────────────────┘
                           │  HTTP / REST
┌──────────────────────────▼──────────────────────────────────┐
│                    FastAPI Application                       │
│                                                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │  /api/calls  │  │  /api/dash   │  │  /api/upload     │  │
│  └──────┬───────┘  └──────┬───────┘  └────────┬─────────┘  │
│         │                 │                    │            │
│  ┌──────▼─────────────────▼────────────────────▼─────────┐  │
│  │              Service Layer                            │  │
│  │  TranscriptionService │ AnalysisService │ CallService │  │
│  └──────┬───────────────────────────────────┬────────────┘  │
│         │                                   │               │
│  ┌──────▼──────┐                   ┌────────▼────────────┐  │
│  │  OpenAI API │                   │     MongoDB         │  │
│  │  Whisper    │                   │  (Motor / Beanie)   │  │
│  │  GPT-4o     │                   │                     │  │
│  └─────────────┘                   └─────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.10+ |
| Web Framework | FastAPI + Uvicorn |
| Database | MongoDB (Motor async driver + Beanie ODM) |
| AI — Transcription | OpenAI Whisper (`whisper-1`) |
| AI — Analysis | OpenAI GPT-4o |
| Audio Processing | PyDub, FFmpeg, Librosa |
| Data Validation | Pydantic v2 |
| Config Management | python-dotenv + pydantic-settings |
| Testing | Pytest + pytest-asyncio + mongomock-motor |

---

## Project Structure

```
sales-call-intelligence/
│
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI app entry point
│   ├── config.py                  # Settings / env var loader
│   │
│   ├── api/                       # Route handlers
│   │   ├── __init__.py
│   │   ├── calls.py               # Individual call endpoints
│   │   ├── dashboard.py           # Dashboard aggregation endpoints
│   │   └── upload.py              # Audio upload endpoint
│   │
│   ├── models/                    # Pydantic + Beanie document models
│   │   ├── __init__.py
│   │   ├── call.py                # Call document model
│   │   ├── analysis.py            # Analysis result model
│   │   └── dashboard.py           # Dashboard summary model
│   │
│   ├── services/                  # Business logic
│   │   ├── __init__.py
│   │   ├── transcription.py       # Whisper transcription service
│   │   ├── analysis.py            # GPT-4o analysis service
│   │   ├── audio.py               # Audio processing (duration, format)
│   │   └── calls.py               # CRUD operations for calls
│   │
│   ├── prompts/                   # GPT-4o prompt templates
│   │   ├── __init__.py
│   │   ├── sentiment.py
│   │   ├── agent_scoring.py
│   │   ├── keywords.py
│   │   ├── action_items.py
│   │   └── questionnaire.py
│   │
│   └── utils/
│       ├── __init__.py
│       ├── audio_chunker.py       # Split large audio files for Whisper
│       └── text_processing.py     # Transcript cleaning helpers
│
├── static/                        # CSS, JS, audio uploads
│   ├── css/
│   ├── js/
│   └── uploads/                   # Temp audio file storage
│
├── templates/                     # Jinja2 HTML templates
│   ├── base.html
│   ├── dashboard.html
│   └── call_detail.html
│
├── tests/
│   ├── __init__.py
│   ├── test_transcription.py
│   ├── test_analysis.py
│   ├── test_api_calls.py
│   └── test_dashboard.py
│
├── .env.example                   # Example environment variables
├── .gitignore
├── requirements.txt
├── Dockerfile
└── README.md
```

---

## Prerequisites

Before running the application, ensure the following are installed on your system:

### System Dependencies

1. **Python 3.10 or higher**
   ```bash
   python3 --version
   ```

2. **FFmpeg** (required by PyDub for audio conversion)
   ```bash
   # macOS
   brew install ffmpeg

   # Ubuntu / Debian
   sudo apt update && sudo apt install ffmpeg -y

   # Windows (via Chocolatey)
   choco install ffmpeg
   ```

3. **MongoDB 6.0+** (local instance or MongoDB Atlas)
   ```bash
   # Ubuntu
   sudo apt install mongodb -y
   sudo systemctl start mongod

   # macOS
   brew tap mongodb/brew && brew install mongodb-community
   brew services start mongodb-community
   ```

4. **Git**

### Accounts / API Keys Required
- **OpenAI API Key** — for Whisper (transcription) and GPT-4o (analysis)
- **MongoDB** — local instance or [MongoDB Atlas](https://www.mongodb.com/atlas) connection string

---

## Installation & Setup

### 1. Clone the Repository
```bash
git clone https://github.com/your-org/sales-call-intelligence.git
cd sales-call-intelligence
```

### 2. Create and Activate a Virtual Environment
```bash
python3 -m venv venv

# macOS / Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Install Python Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure Environment Variables
```bash
cp .env.example .env
```
Edit `.env` with your credentials (see [Environment Variables](#environment-variables)).

### 5. Verify FFmpeg Installation
```bash
ffmpeg -version
```

---

## Environment Variables

Create a `.env` file in the project root. All variables below are required unless marked optional.

```env
# ─────────────────────────────────────────
# Application
# ─────────────────────────────────────────
APP_NAME="Sales Call Intelligence Platform"
APP_ENV=development                          # development | production
APP_HOST=0.0.0.0
APP_PORT=8000
APP_DEBUG=true
SECRET_KEY=your-secret-key-here             # Used for JWT / session signing

# ─────────────────────────────────────────
# MongoDB
# ─────────────────────────────────────────
MONGODB_URL=mongodb://localhost:27017        # or MongoDB Atlas URI
MONGODB_DB_NAME=sales_call_intelligence

# ─────────────────────────────────────────
# OpenAI
# ─────────────────────────────────────────
OPENAI_API_KEY=sk-...your-key-here...
OPENAI_WHISPER_MODEL=whisper-1
OPENAI_CHAT_MODEL=gpt-4o
OPENAI_MAX_TOKENS=4096
OPENAI_TEMPERATURE=0.2

# ─────────────────────────────────────────
# Audio Upload
# ─────────────────────────────────────────
UPLOAD_DIR=static/uploads
MAX_UPLOAD_SIZE_MB=200                       # Maximum audio file size in MB
ALLOWED_AUDIO_FORMATS=mp3,mp4,wav,m4a,ogg,webm,flac

# ─────────────────────────────────────────
# Analysis
# ─────────────────────────────────────────
WHISPER_CHUNK_DURATION_MINUTES=10            # Split long audio into N-min chunks
ANALYSIS_RETRY_ATTEMPTS=3                    # Retry on OpenAI API failures
```

> **Security Note:** Never commit your `.env` file. It is already listed in `.gitignore`.

---

## Running the Application

### Development
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Production
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

The application will be available at:  
**http://localhost:8000**

API documentation (auto-generated by FastAPI) available at:  
**http://localhost:8000/docs**  
**http://localhost:8000/redoc**

---

## API Reference

### Upload & Process a Call

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/upload` | Upload audio file and trigger full analysis pipeline |
| `GET` | `/api/calls` | List all processed calls (paginated) |
| `GET` | `/api/calls/{call_id}` | Get full analysis for a single call |
| `DELETE` | `/api/calls/{call_id}` | Delete a call and its analysis |

### Dashboard

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/dashboard/summary` | Main dashboard aggregate stats |
| `GET` | `/api/dashboard/sentiment` | Sentiment distribution across all calls |
| `GET` | `/api/dashboard/keywords` | Top keywords across all calls |
| `GET` | `/api/dashboard/scores` | Score trends over time |

### Example: Upload a Call
```bash
curl -X POST http://localhost:8000/api/upload \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/path/to/sales_call.mp3" \
  -F "agent_name=John Smith" \
  -F "customer_name=Acme Corp"
```

### Example: Get Call Analysis
```bash
curl http://localhost:8000/api/calls/64f1c2a3b5e8d12345678901
```

---

## Application Workflow

```
┌─────────────────────────────────────────────────────────┐
│  1. UPLOAD                                               │
│     User uploads audio file via dashboard               │
│     Supported: MP3, MP4, WAV, M4A, OGG, WEBM, FLAC    │
└────────────────────────┬────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────┐
│  2. AUDIO PROCESSING                                     │
│     • Validate file format and size                      │
│     • Extract duration using Librosa                     │
│     • Convert to MP3 (if needed) via PyDub/FFmpeg       │
│     • Chunk into ≤10-minute segments for Whisper        │
└────────────────────────┬────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────┐
│  3. TRANSCRIPTION (OpenAI Whisper)                       │
│     • Send audio chunks to whisper-1                     │
│     • Reconstruct full transcript with timestamps        │
│     • Detect speaker turns (agent vs. customer)          │
│     • Calculate talk time percentages                    │
└────────────────────────┬────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────┐
│  4. AI ANALYSIS (OpenAI GPT-4o)                          │
│     • Generate call summary                              │
│     • Score overall call (0–10)                          │
│     • Classify sentiment (Positive / Neutral / Negative) │
│     • Score agent across 5 performance dimensions        │
│     • Identify top keywords                              │
│     • Map discovery questions to checklist               │
│     • Extract action items and follow-up tasks           │
│     • Generate positive/negative observations            │
└────────────────────────┬────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────┐
│  5. PERSIST TO MONGODB                                   │
│     • Save call metadata, transcript, and full analysis  │
│     • Update dashboard aggregate counters               │
└────────────────────────┬────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────┐
│  6. DASHBOARD                                            │
│     • Main dashboard refreshes with new call data        │
│     • Individual call detail page renders insights       │
└─────────────────────────────────────────────────────────┘
```

---

## MongoDB Schema

### `calls` Collection
```json
{
  "_id": "ObjectId",
  "created_at": "ISODate",
  "updated_at": "ISODate",
  "status": "pending | transcribing | analyzing | complete | failed",

  "metadata": {
    "agent_name": "string",
    "customer_name": "string",
    "duration_seconds": 312,
    "file_name": "call_20240601.mp3",
    "file_size_bytes": 4823200
  },

  "transcript": {
    "full_text": "string",
    "segments": [
      {
        "speaker": "agent | customer",
        "start_time": 0.0,
        "end_time": 4.5,
        "text": "string"
      }
    ],
    "agent_talk_time_pct": 60,
    "customer_talk_time_pct": 40
  },

  "analysis": {
    "summary": "string",
    "sentiment": "positive | neutral | negative",
    "overall_score": 7.4,

    "agent_scores": {
      "communication_clarity": 8,
      "politeness": 9,
      "business_knowledge": 7,
      "problem_handling": 6,
      "listening_ability": 7
    },

    "keywords": ["budget", "installation", "delivery", "warranty"],

    "questionnaire": [
      { "question": "Budget Discussion", "asked": true },
      { "question": "Competitor Comparison", "asked": true },
      { "question": "Kitchen Size / Scope", "asked": false }
    ],

    "action_items": [
      "Send updated quote to customer",
      "Share design options and catalog"
    ],

    "observations": {
      "positive": [
        "Agent remained calm during customer frustration",
        "Product features explained clearly"
      ],
      "negative": [
        "Pricing explanation was unclear",
        "Several discovery questions were not asked"
      ]
    }
  }
}
```

---

## AI Analysis Pipeline

The analysis uses a **structured GPT-4o prompt chain**. Each dimension is evaluated in a dedicated prompt to improve accuracy and reduce hallucination.

| Step | Model | Input | Output |
|---|---|---|---|
| Transcription | `whisper-1` | Audio chunks | Raw transcript |
| Summary | `gpt-4o` | Full transcript | 3–5 sentence summary |
| Sentiment | `gpt-4o` | Full transcript | `positive` / `neutral` / `negative` |
| Overall Score | `gpt-4o` | Transcript + sentiment | Score 0–10 + reasoning |
| Agent Scoring | `gpt-4o` | Transcript | 5 scores (1–10) + justification |
| Keywords | `gpt-4o` | Full transcript | Top 10 keywords |
| Questionnaire | `gpt-4o` | Transcript + question list | Checked / unchecked per question |
| Action Items | `gpt-4o` | Full transcript | List of follow-up tasks |
| Observations | `gpt-4o` | Full transcript | Positive + negative behavioral notes |

All GPT-4o responses are requested in **structured JSON** format using Pydantic model validation on the response, with automatic retry logic (via `tenacity`) on parse failures.

---

## Testing

### Run All Tests
```bash
pytest tests/ -v
```

### Run with Coverage Report
```bash
pytest tests/ --cov=app --cov-report=html
open htmlcov/index.html
```

### Run Specific Test Module
```bash
pytest tests/test_analysis.py -v
```

> Tests use `mongomock-motor` for in-memory MongoDB — no live database required for testing.

---

## Deployment

### Docker
```dockerfile
# Dockerfile included in project root
docker build -t sales-call-intelligence .
docker run -p 8000:8000 --env-file .env sales-call-intelligence
```

### Docker Compose (with MongoDB)
```bash
docker-compose up --build
```

### Production Checklist
- [ ] Set `APP_ENV=production` and `APP_DEBUG=false`
- [ ] Use a strong random `SECRET_KEY`
- [ ] Use MongoDB Atlas with TLS enabled
- [ ] Store audio files in cloud storage (S3 / GCS) instead of local `static/uploads/`
- [ ] Set up log aggregation (structlog output to JSON)
- [ ] Configure CORS origins appropriately in `app/main.py`

---

## Troubleshooting

| Issue | Solution |
|---|---|
| `ffmpeg not found` | Install FFmpeg and ensure it's in your system `PATH` |
| `openai.AuthenticationError` | Verify `OPENAI_API_KEY` in `.env` is correct |
| `pymongo.errors.ServerSelectionTimeoutError` | Ensure MongoDB is running and `MONGODB_URL` is correct |
| Audio file upload fails | Check `MAX_UPLOAD_SIZE_MB` and that the format is in `ALLOWED_AUDIO_FORMATS` |
| Transcription returns empty text | Audio may be too quiet or corrupt — test with FFmpeg directly |
| GPT-4o JSON parse error | Increase `ANALYSIS_RETRY_ATTEMPTS` in `.env`; model returned malformed JSON |
| `libsndfile` missing (soundfile error) | `sudo apt install libsndfile1` on Linux |

---

## License

MIT License — see `LICENSE` for details.

---

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit your changes: `git commit -m "feat: add your feature"`
4. Push and open a Pull Request

---

*Built with OpenAI Whisper + GPT-4o · FastAPI · MongoDB*
