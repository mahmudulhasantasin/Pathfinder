# PathFinder BD — AI-Powered Student Career Guidance Platform

> **Built at Build with AI — Google Developer Group (GDG)**

**PathFinder BD** is an ethical, privacy-first, AI-powered student career guidance platform built to help students understand their academic qualifications, verify OCR-extracted records, explore realistic career paths, identify missing skills, and follow a personalized career roadmap.

It is engineered with a **Next.js (TypeScript + Tailwind CSS)** frontend, a **FastAPI (Python + SQLAlchemy + Alembic)** backend, a local **SQLite** database (PostgreSQL migration-ready), a provider-independent **OCR pipeline**, and **Google Gemini** (`google-genai`).

---

## Table of Contents

1. [Product Vision & Principles](#product-vision--principles)
2. [Key Features](#key-features)
3. [System Architecture](#system-architecture)
4. [Technology Stack](#technology-stack)
5. [OCR & AI Engineering Design](#ocr--ai-engineering-design)
6. [Database Schema Overview](#database-schema-overview)
7. [API v1 Endpoints](#api-v1-endpoints)
8. [Local Development Setup](#local-development-setup)
9. [Running Automated Tests](#running-automated-tests)
10. [Development Database Reset](#development-database-reset)
11. [Manual End-to-End Verification Checklist](#manual-end-to-end-verification-checklist)
12. [Future Cloud Migration Path](#future-cloud-migration-path)
13. [Troubleshooting](#troubleshooting)

---

## Product Vision & Principles

Students—especially in Bangladesh navigating SSC, HSC, Dakhil, Alim, Polytechnic Diplomas, university admissions, and early-career job markets—often lack structured guidance connecting their real academic records to practical career options.

PathFinder BD is designed around ten core principles:
1. **Student-first experience** with clear progress indicators and zero clutter.
2. **Explainable AI recommendations** citing verified qualifications, strengths, missing skills, and limitations.
3. **Evidence-based guidance**—never claiming guaranteed admissions, scholarships, salaries, or job offers.
4. **Student control & provenance tracking**—clearly distinguishing `OCR + Student Confirmed`, `Student Entered`, and AI-generated guidance.
5. **Privacy-first document storage**—uploaded certificates and transcripts are never exposed via public static URLs.
6. **Honest handling of AI & OCR uncertainty**—low-confidence OCR extractions always require manual review and confirmation.
7. **Bangladesh-aware & globally adaptable**—supports local education boards, GPA (`5.00` scale) and CGPA (`4.00` scale), DUET/Polytechnic pathways, and international tracks.

---

## Key Features

- **Polished Landing Page & Legal Pages (`/`, `/legal/privacy`, `/legal/terms`)**: Product preview, 4-step workflow, illustrative sample post-HSC roadmap, privacy overview, and interactive FAQ.
- **Authentication & Privacy Consent (`/auth/register`, `/auth/login`, `/auth/forgot-password`)**: Secure `bcrypt` password hashing, JWT Bearer authentication, email verification, password reset flow, and explicit consent management.
- **Progressive 5-Step Onboarding (`/onboarding`)**: Collects education level, board/institution, academic group/major, country, language, interests, favorite subjects, initial skills, career goals, study/work location, weekly study hours, learning style, and optional budget constraints—with save-and-continue and skip controls.
- **Document Upload & Side-by-Side OCR Verification (`/documents`)**:
  - Drag-and-drop and mobile camera upload for `PDF`, `JPG`, `JPEG`, and `PNG` files.
  - Magic-byte file validation, file size/page limits, corruption checks, and SHA-256 duplicate detection.
  - Background OCR processing with live status polling (`queued` → `processing` → `needs_review` → `verified`).
  - Side-by-side private document preview and editable extraction form with field-level confidence scores and subject-wise grade rows.
  - Retry and replace/delete flows for blurry or unreadable scans.
- **Verified Academic Profile & Export (`/profile`)**: Manage personal details, verified academic qualifications, manual qualifications, privacy/AI consent toggles, HTML/JSON career report export (excluding raw document summaries unless opted in), and permanent account deletion.
- **Explainable Career Recommendations (`/recommendations`)**: Gemini-powered multi-pathway suggestions (`technical`, `academic`, `professional`, `entrepreneurship`, `creative`) with evidence levels, missing skills, limitations, refinement prompts, and target goal selection.
- **Career Exploration & Comparison (`/careers`, `/careers/[slug]`)**: Modular, searchable catalog filterable by category and education level, bookmarking, and side-by-side comparison of up to 3 careers.
- **Skill-Gap Analysis & Tracker (`/skills`)**: Compare verified profile and skills against any career target; track skills through `not_started`, `learning`, `practiced`, and `completed`.
- **Personalized Career Roadmap (`/roadmap`)**: Stage-by-stage milestones adapted to education level, weekly hours, budget, and learning style—with completion toggles, custom milestone creation, stage regeneration, and curated official learning resources.
- **AI Career Copilot (`/copilot`)**: Persistent multi-turn career assistant grounded in the student's verified profile, displaying referenced profile facts and one-click target goal updates.
- **Student Dashboard (`/dashboard`)**: Profile completion meter, active roadmap progress, Recharts skill distribution chart, document processing summary, notifications, and quick actions.

---

## System Architecture

```text
Browser (Next.js 16 + TypeScript + Tailwind CSS v4)
   │  REST API over HTTP + JWT Bearer Auth (/api/v1/*)
   ▼
FastAPI Backend (backend/app)
   ├── API v1 Routers (auth, profile, documents, ocr, careers, skills, roadmaps, chat, progress, reports)
   ├── Service Layer (StorageProvider, BaseOCRProvider, AIService, CareerCatalog, ReportExport)
   ├── Background Tasks (Asynchronous OCR & structured extraction pipeline)
   ├── SQLAlchemy 2.0 ORM + Alembic Migrations
   └── Private Local Storage (backend/storage/documents/ — authenticated preview endpoint only)
   │
   ▼
SQLite Database (backend/data/career_guidance.db)
```

For full architectural notes, see [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

---

## Technology Stack

| Layer | Technology |
| --- | --- |
| **Frontend** | Next.js 16 (App Router), React 19, TypeScript, Tailwind CSS v4, React Hook Form, Zod, Recharts, Lucide Icons |
| **Backend** | FastAPI, Python 3.14, Pydantic v2, SQLAlchemy 2.0, Alembic, PyJWT, bcrypt, pypdf, Pillow |
| **Database** | SQLite (local-first MVP, portable schema ready for PostgreSQL) |
| **AI & OCR** | Official `google-genai` SDK (`gemini-2.5-flash` for multimodal OCR, `gemini-3-flash-preview` for structured JSON), `pypdf`, Windows WinRT OCR |
| **Testing** | `pytest` with isolated temporary SQLite DB, `MockAIService`, and `MockOCRProvider` |

---

## OCR & AI Engineering Design

### Chrome Lens OCR Investigation
Google does **not** provide an official public developer API for Google Lens or Chrome Lens OCR; community wrappers rely on reverse-engineered internal Chrome endpoints that violate Google's Terms of Service and break unpredictably. PathFinder BD therefore implements a provider-independent `BaseOCRProvider` interface configurable via `OCR_PROVIDER`:
- `gemini_vision`: Official Gemini multimodal transcription via `google-genai` (`GEMINI_MODEL`).
- `local_hybrid`: `pypdf` for digital PDFs + Pillow quality validation & Windows WinRT OCR (`Windows.Media.Ocr`) for local images, automatically flagging unreadable scans for manual review.
- `mock_ocr`: Deterministic provider for automated tests.

### Dedicated AI Service Layer (`backend/app/services/ai/`)
- **Configurable Models**: `GEMINI_MODEL` (`gemini-2.5-flash`) handles multimodal OCR; `GEMINI_JSON_MODEL` (`gemini-3-flash-preview`) handles structured JSON outputs for recommendations, skill gaps, roadmaps, extraction structuring, and Career Copilot chat via `v1beta` JSON mode.
- **Safety & Reliability**: Pydantic schema validation on all JSON responses, retry handling, token usage tracking (`ai_usage_logs`), rate limiting, and prompt-injection guardrails treating uploaded document text strictly as untrusted data.

---

## Database Schema Overview

Normalized relational tables managed via Alembic (`backend/alembic/versions/`):
- **Identity & Privacy**: `users`, `consent_records`, `password_reset_tokens`, `email_verification_tokens`
- **Student Profile**: `student_profiles`, `user_preferences`
- **Documents & OCR**: `uploaded_documents`, `ocr_processing_jobs`, `extracted_academic_records`, `verified_academic_records`
- **Careers & Skills**: `skills`, `student_skills`, `career_categories`, `career_profiles`, `saved_careers`, `career_recommendations`, `skill_gap_analyses`
- **Roadmaps & Guidance**: `career_roadmaps`, `roadmap_milestones`, `learning_resources`, `chat_conversations`, `chat_messages`, `notifications`, `ai_usage_logs`

---

## API v1 Endpoints

All endpoints are versioned under `/api/v1` (interactive Swagger docs at `http://127.0.0.1:8000/docs`):
- `/api/v1/auth` — Registration, login, current user, email verification, password reset, consents, account deletion
- `/api/v1/profile` — Onboarding/profile updates, preferences, verified academic records CRUD
- `/api/v1/documents` — Secure upload, list, detail, authenticated private file preview, delete
- `/api/v1/ocr` — Retry OCR job, review & verify extracted academic record
- `/api/v1/careers` — Categories, browse/filter catalog, side-by-side compare, saved bookmarks, AI recommendations, goal selection
- `/api/v1/skills` — Student skill tracker CRUD, AI skill-gap analysis
- `/api/v1/roadmaps` — Generate roadmap, milestone status updates, custom milestones, section regeneration, schedule adjustment, curated resources
- `/api/v1/chat` — Career Copilot conversations & messaging
- `/api/v1/progress` — Dashboard summary & notifications
- `/api/v1/reports` — Exportable HTML & JSON career guidance reports

---

## Local Development Setup

### 1. Environment Configuration

Copy the template files (never commit `backend/.env` or `frontend/.env.local`):

```powershell
copy backend\.env.example backend\.env
copy frontend\.env.example frontend\.env.local
```

Edit `backend/.env` and set your Gemini API key:

```env
GEMINI_API_KEY=your_google_ai_or_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash
GEMINI_JSON_MODEL=gemini-3-flash-preview
OCR_PROVIDER=gemini_vision   # or local_hybrid
```

### 2. Backend Setup & Database Migrations

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Run Alembic migrations to initialize backend/data/career_guidance.db
alembic upgrade head

# Start FastAPI server on http://127.0.0.1:8000
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### 3. Frontend Setup

In a separate terminal:

```powershell
cd frontend
npm install
npm run dev
```

Visit **`http://localhost:3000`**.

---

## Running Automated Tests

Backend tests run against an isolated temporary SQLite DB with `AI_PROVIDER=mock` and `OCR_PROVIDER=mock_ocr` (no paid API calls required):

```powershell
cd backend
.\.venv\Scripts\pytest.exe -v
```

Frontend typecheck and production build verification:

```powershell
cd frontend
npm run typecheck
npm run build
```

---

## Development Database Reset

**Warning:** Permanently deletes local SQLite data and uploaded documents in `backend/storage/documents/`:

```powershell
cd backend
.\.venv\Scripts\python.exe scripts\reset_dev_db.py --yes-delete-local-data
```

---

## Manual End-to-End Verification Checklist

1. **Landing & Registration**: Open `/`, click **Start My Career Journey**, register an account, and confirm Terms consent validation.
2. **Onboarding**: Complete or skip steps in `/onboarding` (SSC/HSC/Diploma/Undergraduate, Dhaka/other boards, interests, weekly hours, budget).
3. **Document Upload & OCR**: On `/documents`, upload a PDF/JPG/PNG certificate or transcript, verify private preview rendering, edit extracted fields, and click **Confirm & Save to Verified Profile**.
4. **Academic Profile & Export**: On `/profile`, verify provenance badges (`OCR + Student Confirmed` vs `Student Entered`), add a manual qualification, toggle AI consent, and export an HTML/JSON report.
5. **Career Exploration**: On `/careers`, filter by category/education level, bookmark careers, and compare multiple pathways side by side.
6. **AI Guidance**:
   - Generate personalized career pathways on `/recommendations` and select a target goal.
   - Track skills (`not_started` → `learning` → `practiced` → `completed`) and run a skill-gap comparison on `/skills`.
   - Generate a roadmap on `/roadmap`, update milestone statuses, add a custom milestone, and refresh a stage.
   - Chat with the Career Copilot on `/copilot` and verify persistence after reloading.
7. **Deletion**: Delete a document on `/documents` or delete the entire account from `/profile`.

---

## Future Cloud Migration Path

- **Database**: Switch `DATABASE_URL` from SQLite to `postgresql+psycopg://...` and run `alembic upgrade head`.
- **Storage**: Implement an S3/Supabase Storage adapter behind `StorageProvider` (`backend/app/services/storage.py`) returning short-lived signed URLs.
- **Jobs & Email**: Move `process_document_ocr_job` to Celery/ARQ/Cloud Tasks using `ocr_processing_jobs`, and wire SMTP/Resend for email verification and password reset delivery.

---

## Troubleshooting

- **AI endpoints return `503`**: Verify `GEMINI_API_KEY` is set in `backend/.env` and restart `uvicorn`.
- **Frontend cannot reach backend**: Ensure `uvicorn` is running on port `8000` and `frontend/.env.local` has `NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1`.
- **JSON mode error with `AQ.` keys**: Ensure `http_options=types.HttpOptions(api_version="v1beta")` is active (already configured in `gemini_service.py` and `extraction.py`) and `GEMINI_JSON_MODEL` points to a supported model such as `gemini-3-flash-preview` or `gemini-2.5-flash`.

---

*Created at **Build with AI — Google Developer Group (GDG)**.*
