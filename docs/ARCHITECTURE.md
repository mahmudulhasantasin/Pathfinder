# Architecture & Implementation Plan — PathFinder BD Career Guidance

## 1. Repository Inspection & Current State

At project start, the workspace contained only environment templates and Python dependency definitions:
- `.env.example` (root configuration reference)
- `backend/.env.example` & `backend/requirements.txt` (FastAPI, SQLAlchemy 2.0, Alembic, Pydantic v2, PyJWT, bcrypt, pypdf, Pillow, `google-genai`, httpx, pytest)
- `frontend/.env.example` (`NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1`)

No application code, migrations, or frontend packages were yet implemented.

## 2. Technical Investigation: OCR & AI

### Chrome Lens OCR Investigation
- **Finding:** Google does **not** offer an official public developer API for Google Lens or Chrome Lens OCR. Community wrappers rely on undocumented internal Chrome/Lens web endpoints, which violate Google's Terms of Service and can break or rate-limit without notice.
- **Architectural Decision:** Implement a provider-independent `OCRProvider` interface (`backend/app/services/ocr/base.py`) with configurable providers via `OCR_PROVIDER`:
  1. `gemini_vision`: Official Gemini 2.5 multimodal structured OCR via `google-genai` (active when `GEMINI_API_KEY` is configured and student consents to AI processing).
  2. `local_hybrid`: Local-first pipeline using `pypdf` for digital PDFs and local image OCR (Windows WinRT OCR when available on Windows, or structured quality/text fallback) without requiring paid cloud APIs.
  3. `mock_ocr`: Deterministic test provider for automated tests.

### AI Engineering (Gemini 2.5)
- Uses the official `google-genai` SDK (`GEMINI_MODEL`, default `gemini-2.5-flash`), never called from the frontend.
- Dedicated `AIService` layer (`backend/app/services/ai/`) handling:
  - Prompt templates separated by concern (extraction, career recommendations, skill-gap analysis, roadmap generation, Career Copilot chat).
  - Strict Pydantic schema validation of JSON outputs.
  - Timeouts, retries, sensitive-data log redaction, prompt-injection defense (treating document text strictly as untrusted user data), and token usage tracking.
  - Graceful fallback/error reporting when `GEMINI_API_KEY` is absent or a provider outage occurs—never fabricating fake AI recommendations.

## 3. Local-First System Architecture

```
Browser (Next.js 15/16 + TypeScript + Tailwind CSS + shadcn-style UI)
   │  HTTP/REST + Bearer JWT (via /api/v1/*)
   ▼
FastAPI Backend (backend/app)
   ├── API v1 Routers (auth, profile, documents, ocr, careers, skills, roadmaps, chat, progress, reports)
   ├── Service Layer (Auth, Storage, OCR, Extraction, AI/Gemini, Career Catalog, Export)
   ├── Background Tasks (async document OCR + extraction pipeline)
   ├── SQLAlchemy 2.0 ORM + Alembic Migrations
   └── Local Storage (backend/storage/documents/ — private, non-static, authenticated access only)
   │
   ▼
SQLite Database (backend/data/career_guidance.db)
```

## 4. Relational Database Schema (SQLite -> PostgreSQL Ready)

All models use portable SQLAlchemy types (avoiding SQLite-only quirks) and Alembic migrations:
- `users`, `consent_records`, `password_reset_tokens`
- `student_profiles` (education level, board/institution, group/subject, country, language, interests, favorite subjects, career goals, preferred fields, study/work location, budget constraints, onboarding step)
- `uploaded_documents` (private storage key, sha256 checksum for duplicate detection, mime type, size, page count, processing status, error message)
- `ocr_processing_jobs` (provider, status, attempts, started/finished timestamps, error details)
- `extracted_academic_records` (structured JSON fields with `{value, confidence, source_document_id, page_number}` + flattened searchable fields, review status)
- `verified_academic_records` (student-confirmed/corrected or manually entered qualifications, source provenance: `ocr_extracted` | `student_confirmed` | `student_entered`)
- `skills`, `student_skills` (source provenance, status: `not_started` | `learning` | `practiced` | `completed`, proficiency)
- `career_categories`, `career_profiles` (seeded modular catalog with Bangladesh + international pathways), `saved_careers`
- `career_recommendations` (persisted Gemini structured recommendations with evidence links, limitations, confidence/evidence level)
- `skill_gap_analyses` (persisted gap breakdowns per career)
- `career_roadmaps`, `roadmap_milestones` (stages, activities, resources, prerequisites, completion criteria, status)
- `chat_conversations`, `chat_messages` (Career Copilot history)
- `notifications`, `ai_usage_logs`

## 5. Phased Implementation Roadmap

1. **Phase 1 — Foundation:** Config, SQLite + Alembic setup, Auth (register, login, password reset, consent, profile/onboarding), responsive design system, polished landing page.
2. **Phase 2 — Document Intelligence:** Private local upload (`PDF`, `JPG`, `JPEG`, `PNG`), validation (magic bytes, size, page count, corruption, duplicate SHA-256), background OCR job runner, `OCRProvider` implementations, structured academic extraction, side-by-side Document Review & Verification UI, Academic Profile management.
3. **Phase 3 — Career Intelligence:** Modular Career Catalog (BD pathways: SSC/HSC/Diploma/BSc/BBA/MBBS/Govt & Tech tracks), Gemini 2.5 structured recommendation engine, Explainable Career Recommendations, Career Exploration & Side-by-Side Comparison, Skill-Gap Analysis with interactive tracking.
4. **Phase 4 — Personalized Guidance:** Personalized Career Roadmap generator & milestone tracker (edit, regenerate sections, custom milestones), AI Career Copilot with profile/goal context & conversation history, Student Dashboard, Notifications, Exportable Career Report (HTML/Markdown/JSON print-ready).
5. **Phase 5 — Production Readiness & QA:** Security review (cross-user isolation, prompt-injection guardrails, file download auth, account/document deletion), comprehensive `pytest` suite with mocked AI/OCR, frontend build/typecheck verification, setup & migration docs.

## 6. Future Cloud Migration Path

- **Database:** Switch `DATABASE_URL` from `sqlite:///./data/career_guidance.db` to `postgresql+psycopg://...` and run `alembic upgrade head`.
- **Object Storage:** Implement `S3StorageProvider` / `SupabaseStorageProvider` behind `StorageProvider` (`backend/app/services/storage.py`) returning short-lived signed URLs instead of local filesystem streaming.
- **Background Jobs:** Swap FastAPI `BackgroundTasks` for Celery/ARQ/Cloud Tasks using the existing `ocr_processing_jobs` table for idempotency and retries.
- **Auth & Email:** Connect SMTP/Resend for live email verification & password reset tokens, and optionally enable Google OAuth.
