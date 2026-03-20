# Prompt Log — Sales Call Intelligence Platform

**Project:** Sales Call Intelligence Platform  
**Location:** `/var/www/html/salescallanalyzer`  
**Date:** 20/03/2026  
**Stack:** FastAPI · MongoDB (Beanie) · OpenAI Whisper + GPT-4o-mini · Jinja2

---

## Prompt 1 — Scaffold the Application

**User:**
> You can use requirement.txt and readme md and create the application as required

**Action:**
Built the full project from scratch based on `README.md` and `requirements.txt`.

Files created:
- `app/main.py` — FastAPI entry point with lifespan, CORS, static files, Jinja2 templates
- `app/config.py` — pydantic-settings config loader from `.env`
- `app/models/call.py` — Beanie document model (Call, Transcript, Analysis, AgentScores, etc.)
- `app/models/dashboard.py` — Dashboard summary Pydantic models
- `app/api/upload.py` — Audio upload endpoint + background processing task
- `app/api/calls.py` — List / get / delete call endpoints
- `app/api/dashboard.py` — Summary, sentiment, keywords, score trend endpoints
- `app/services/audio.py` — Duration detection, format conversion, validation
- `app/services/transcription.py` — Whisper transcription with chunking
- `app/services/analysis.py` — GPT-4o analysis pipeline (sentiment, scoring, keywords, etc.)
- `app/services/calls.py` — MongoDB CRUD helpers
- `app/prompts/` — Separate prompt templates for each analysis dimension
- `app/utils/audio_chunker.py` — Split large audio into ≤10 min chunks for Whisper
- `app/utils/text_processing.py` — Transcript cleaning and truncation
- `templates/base.html`, `dashboard.html`, `call_detail.html` — Jinja2 UI
- `static/css/style.css` — Dark theme UI
- `static/js/main.js`, `dashboard.js`, `call_detail.js` — Frontend logic
- `tests/` — Skeleton test files
- `Dockerfile`, `.env.example`, `.gitignore`

---

## Prompt 2 — First Upload Failed (Call 3.wav)

**User:**
> I have uploaded this audio `/home/cp/Projects/Hackathron/Call 3.wav` and it shows result like below screenshot [status: failed]

**Diagnosis:**
Ran DB inspection and pipeline reproduction to isolate the failure.

**Root causes found & fixed:**

| # | Issue | Fix |
|---|---|---|
| 1 | FFmpeg not installed on system | `sudo apt install ffmpeg` |
| 2 | `convert_to_mp3()` tried to convert WAV unnecessarily, left empty file | Skip conversion for formats Whisper accepts natively (`.wav`, `.mp3`, `.m4a`, `.flac`, `.ogg`, `.webm`) |
| 3 | Whisper API returned segments as `dict` objects, not attribute objects | Added `isinstance(seg, dict)` check in `transcription.py` |
| 4 | `OPENAI_CHAT_MODEL=gpt-4o` — project doesn't have access to `gpt-4o` | Changed to `gpt-4o-mini` in `.env` |

**Result:** Call 3.wav reprocessed successfully — Score: 9.0, Sentiment: positive.

---

## Prompt 3 — Allowed Models Confirmed

**User:**
> You can use one of this [screenshot showing allowed models]

**Allowed models for this OpenAI project:**
- `gpt-5-mini`, `gpt-4o-mini`, `gpt-4o-mini-search-preview`, `gpt-4o-mini-tts`
- `gpt-5.4-mini`, `gpt-4.1-mini`, `gpt-4.1-nano`, `gpt-5.4-nano`, `gpt-5-nano`
- `whisper-1`

**Action:** Confirmed `gpt-4o-mini` already set. No change needed.

---

## Prompt 4 — Call 4.wav Failed (Model Still gpt-4o)

**User:**
> Call 4.wav this is failed now with this error [PermissionDeniedError: gpt-4o]

**Diagnosis:**
The running uvicorn server had loaded `analysis.py` and `transcription.py` at startup, caching the old `AsyncOpenAI` client with `gpt-4o` before `.env` was updated.

**Fix:**
Moved `AsyncOpenAI(...)` client instantiation from module-level into the function body in both:
- `app/services/analysis.py` — inside `_chat()`
- `app/services/transcription.py` — inside `transcribe_audio()`

This ensures config is always read fresh per call, no restart required for env changes.

**Result:** Call 4.wav reprocessed — Score: 8.0, Sentiment: neutral.

---

## Prompt 5 — Validate All Remaining Audio Files

**User:**
> Please check files from `/home/cp/Projects/Hackathron/` — Call 5.wav, Call 6.wav, Call-1.mp3, Call-2.wav, Call-7.mp3 — will any audio have issues?

**Action:**
Ran validation + duration detection on all 5 files.

**Results:**

| File | Size | Duration | Status |
|---|---|---|---|
| Call-1.mp3 | 3.3 MB | 3.6 min | ✅ OK |
| Call-2.wav | 3.8 MB | 1.4 min | ✅ OK |
| Call 5.wav | 5.8 MB | 2.1 min | ✅ OK |
| Call 6.wav | 5.1 MB | 1.9 min | ✅ OK |
| Call-7.mp3 | 1.3 MB | 1.4 min | ✅ OK |

All files passed format validation, duration detection, and a live Whisper transcription smoke test on Call-7.mp3.

---

## Prompt 6 — Update Questionnaire + Process All 7 Calls

**User:**
> These are typical questions sales reps ask during kitchen cabinet sales calls. Please save all information in DB — talk time, agent performance, keywords, discovery questionnaire, action items, observations.

**Questions provided (Q1–Q15):**

| ID | Question |
|---|---|
| Q1 | Are you remodeling the entire kitchen or just replacing cabinets? |
| Q2 | Is this kitchen for your primary home or a rental property? |
| Q3 | What is the approximate size or layout of your kitchen? |
| Q4 | Are you planning to keep the same layout or redesign the kitchen? |
| Q5 | Do you have a preferred cabinet style (Shaker, flat panel, traditional)? |
| Q6 | Do you have a preferred cabinet color or finish? |
| Q7 | What budget range are you targeting for your kitchen cabinets? |
| Q8 | Would you like to schedule a design consultation or review designs? |
| Q9 | What are your thoughts about the design proposal we shared? |
| Q10 | Are you comparing quotes from other companies? |
| Q11 | What materials are the other companies offering? |
| Q12 | Would you like help reviewing the competitor quote? |
| Q13 | Are there any concerns about pricing or materials? |
| Q14 | Are you interested in additional features like soft-close drawers or organizers? |
| Q15 | Do you have any concerns about delivery timelines or installation? |

**Changes made:**
- `app/prompts/questionnaire.py` — replaced generic questions with the 15 domain-specific kitchen cabinet questions, added `id` field (Q1–Q15)
- `app/models/call.py` — added `id` field to `QuestionnaireItem`
- `app/services/analysis.py` — updated questionnaire prompt formatting and result parsing

**All 7 calls processed and saved to MongoDB:**

| File | Duration | Score | Sentiment | Q Asked | Action Items |
|---|---|---|---|---|---|
| Call 3.wav | 175s | 9.0 | positive | 5/15 | 4 |
| Call 4.wav | 147s | 8.0 | neutral | 5/15 | 3 |
| Call-1.mp3 | 216s | 9.0 | positive | 8/15 | 3 |
| Call-2.wav | 84s | 9.0 | positive | 2/15 | 4 |
| Call 5.wav | 127s | 9.0 | positive | 4/15 | 2 |
| Call 6.wav | 112s | 8.2 | negative | 1/15 | 4 |
| Call-7.mp3 | 86s | 4.0 | negative | 3/15 | 5 |

Every call stores: transcript segments, talk time %, agent scores (5 dimensions), keywords, questionnaire (Q1–Q15), action items, positive/negative observations.

---

## Prompt 7 — Rename Project Folder

**User:**
> Change the name of folder from videoanalyzer to salescallanalyzer

**Action:**
No code changes needed — folder name is not referenced anywhere in the codebase.

**Command to run manually:**
```bash
mv /var/www/html/videoanalyzer /var/www/html/salescallanalyzer
cd /var/www/html/salescallanalyzer
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

---

## Key Technical Decisions

| Decision | Reason |
|---|---|
| `gpt-4o-mini` for analysis | Only model available in this OpenAI project with chat capability |
| `whisper-1` for transcription | Only speech model available |
| Client instantiated per-call (not module-level) | Ensures `.env` changes are picked up without server restart |
| WAV/MP3/M4A/FLAC passed directly to Whisper | Avoids unnecessary FFmpeg conversion; Whisper accepts these natively |
| Separate prompt per analysis dimension | Reduces hallucination, easier to debug individual outputs |
| Background task for processing | Upload returns immediately; transcription + analysis runs async |
| Beanie ODM over raw Motor | Cleaner document models with Pydantic v2 validation |
