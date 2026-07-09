[![Backend CI](https://github.com/SpandanBhoiIITM/docusense-ai/actions/workflows/backend-ci.yml/badge.svg)](https://github.com/SpandanBhoiIITM/docusense-ai/actions/workflows/backend-ci.yml)
[![Frontend CI](https://github.com/SpandanBhoiIITM/docusense-ai/actions/workflows/frontend-ci.yml/badge.svg)](https://github.com/SpandanBhoiIITM/docusense-ai/actions/workflows/frontend-ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-15-black?logo=next.js&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
# DocuSense AI — Enterprise Document Intelligence Platform

An internal platform that automates reading, classifying, and extracting structured data from
business documents (invoices, contracts, resumes) using OCR + LLM extraction, with a
human-review queue for anything the model isn't confident about.

Built as a 3-month, 4-intern-team-scoped project: a working vertical slice done properly,
rather than every conceivable feature done shallowly. See [Scope](#scope--future-enhancements)
for what's deliberately in vs. out of the MVP.

## Screenshots

**Dashboard** — live document counts and review queue status
<img width="945" height="913" alt="image" src="https://github.com/user-attachments/assets/d0d39745-1945-43b4-b55e-668ffca30ae8" />


**Semantic search** — AI-generated summary and relevance score, not just keyword matching
<img width="1568" height="756" alt="image" src="https://github.com/user-attachments/assets/e398fe0e-9aa9-40cd-bbc2-f705c91a1466" />


**Reports** — on-demand Excel/PDF export of processing history
<img width="936" height="902" alt="image" src="https://github.com/user-attachments/assets/f420f2f5-ff8d-4992-b77d-b5671263403c" />


---

## Table of contents

- [Architecture](#architecture)
- [Tech stack](#tech-stack)
- [Folder structure](#folder-structure)
- [Getting started (local development)](#getting-started-local-development)
- [Environment variables](#environment-variables)
- [Running tests](#running-tests)
- [API documentation](#api-documentation)
- [Deployment guide](#deployment-guide)
- [Security notes](#security-notes)
- [Scope & future enhancements](#scope--future-enhancements)

---

## Architecture

```mermaid
flowchart TB
    subgraph Client
        FE[Next.js 15 Frontend — Vercel]
    end
    subgraph API_Layer["API Layer — Railway/Render"]
        API[FastAPI App]
    end
    subgraph Workers["Celery Workers"]
        CEL[OCR + Classification + Extraction]
    end
    subgraph Data["Data Layer"]
        PG[(PostgreSQL — Neon)]
        REDIS[(Redis — Upstash)]
        FAISS[(FAISS index, persisted to S3)]
        S3[(AWS S3 — raw files)]
    end
    subgraph AI["AI / OCR"]
        OCR[Tesseract + PyMuPDF + pdfplumber]
        LLM[Gemini API]
    end

    FE -->|HTTPS + JWT| API
    API --> PG
    API -->|enqueue| REDIS
    REDIS --> CEL
    CEL --> OCR --> LLM --> FAISS
    CEL --> PG
    CEL --> S3
    API --> S3
    API --> FAISS
```

**Why this shape, briefly** (full rationale in each module's docstrings):
- Upload requests return immediately; OCR/LLM processing happens async via Celery, because a
  10-page scanned PDF can take 5–30 seconds and synchronous processing would kill API
  availability under load.
- FAISS (not a managed vector DB) at this scale — a documented, explicit tradeoff. Upgrade path
  to pgvector or a hosted vector DB is noted inline in `app/ai/vector_store.py` once index size
  or write concurrency outgrows a single-file load/mutate/save pattern.
- Low-confidence AI extractions route to a manual review queue rather than auto-populating
  business data with a guess — see `CONFIDENCE_THRESHOLD` in `classification_service.py`.

## Tech stack

| Layer | Choice |
|---|---|
| Frontend | Next.js 15, TypeScript, Tailwind CSS, React Query, Axios, Recharts |
| Backend | FastAPI, SQLAlchemy, Alembic, Celery, Redis |
| Database | PostgreSQL (Neon in production) |
| Auth | JWT access + rotating refresh tokens, RBAC (admin/manager/analyst/viewer) |
| AI | Gemini API (`google-genai` SDK) for classification, extraction, embeddings |
| OCR | Tesseract + PyMuPDF (scanned PDFs), pdfplumber (native-text PDFs), python-docx |
| Vector search | FAISS, persisted to S3 |
| Storage | AWS S3 |
| Deployment | Vercel (frontend), Railway/Render (backend + workers), Neon (Postgres), Upstash (Redis) |
| CI/CD | GitHub Actions |

## Folder structure

```
.
├── backend/
│   ├── app/
│   │   ├── api/v1/endpoints/     # HTTP routes
│   │   ├── controllers/          # HTTP <-> service translation
│   │   ├── services/             # business logic (framework-agnostic)
│   │   ├── repositories/         # DB access only
│   │   ├── schemas/              # Pydantic request/response models
│   │   ├── models/               # SQLAlchemy ORM models
│   │   ├── ai/                   # OCR pipeline, classifier, extractor, embeddings, FAISS
│   │   ├── workers/               # Celery app + tasks
│   │   ├── middlewares/           # auth, RBAC, rate limiting, error handling
│   │   ├── database/               # engine/session, seed script
│   │   ├── utils/                   # security, S3 client, validators
│   │   └── config/                   # settings, logging
│   ├── alembic/                        # migrations
│   └── tests/{unit,integration}/
├── frontend/
│   └── src/
│       ├── app/                  # Next.js App Router pages
│       ├── components/{ui,dashboard,documents,shared}/
│       ├── hooks/                # React Query hooks, one per resource
│       ├── lib/                  # API client, auth, utils
│       └── types/                # TypeScript types matching backend schemas exactly
├── .github/workflows/            # CI (test) and CD (deploy) pipelines
└── docker-compose.yml            # full local stack
```

## Getting started (local development)

**Prerequisites**: Docker & Docker Compose, or Python 3.12 + Node 20 installed locally.

### Option A — Docker Compose (recommended)

```bash
cp backend/.env.example backend/.env
# edit backend/.env: set JWT_SECRET_KEY, GEMINI_API_KEY, AWS credentials

docker compose up --build

# in a new terminal, once containers are healthy:
docker compose exec api alembic upgrade head
docker compose exec api python -m app.database.seed
```

- Frontend: http://localhost:3000
- API docs (Swagger): http://localhost:8000/docs

### Option B — running services natively

```bash
# Backend
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill in values
alembic upgrade head
python -m app.database.seed
uvicorn app.main:app --reload

# In separate terminals:
celery -A app.workers.celery_app worker --loglevel=info

# Frontend
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

## Environment variables

See `backend/.env.example` and `frontend/.env.example` for the full list. Notable ones:

| Variable | Purpose |
|---|---|
| `DATABASE_URL` | Postgres connection string (`postgresql+psycopg://...`) |
| `REDIS_URL` | Redis connection string (broker + rate-limiter backend) |
| `JWT_SECRET_KEY` | Sign with `python -c "import secrets; print(secrets.token_urlsafe(64))"` — never commit a real value |
| `GEMINI_API_KEY` | Google AI Studio API key |
| `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` / `S3_BUCKET_NAME` | Document storage |
| `NEXT_PUBLIC_API_URL` (frontend) | Base URL of the backend API |

## Running tests

```bash
# Backend unit tests (no external services needed)
cd backend && python -m pytest tests/unit -v

# Backend integration tests (needs a real Postgres — see tests/integration/conftest.py)
python -m pytest tests/integration -v

# Frontend
cd frontend && npx vitest run
```

CI runs both suites plus a full frontend production build on every push — see
`.github/workflows/backend-ci.yml` and `frontend-ci.yml`.

## API documentation

Interactive Swagger UI is auto-generated at `/docs` (disabled in production — see
`app/main.py`). Summary of route groups:

| Prefix | Purpose |
|---|---|
| `/api/v1/auth` | signup, login, refresh (rotating), logout, `/me` |
| `/api/v1/documents` | upload, list (paginated, role-scoped), get detail |
| `/api/v1/search` | full-text and semantic search |
| `/api/v1/dashboard` | status counts, category breakdown |
| `/api/v1/admin` | user management, review queue, audit logs (admin/manager only) |
| `/api/v1/reports` | generate/list XLSX or PDF reports |
| `/api/v1/notifications` | list, mark read |

All routes except `/auth/signup` and `/auth/login` require a `Bearer` access token.

## Deployment guide

1. **Database** — create a Neon Postgres project, copy the connection string into
   `DATABASE_URL`.
2. **Redis** — create an Upstash Redis database, copy the connection string into `REDIS_URL`.
3. **Storage** — create an S3 bucket; create an IAM user scoped to that bucket only
   (`s3:GetObject`, `s3:PutObject`, `s3:DeleteObject`).
4. **Backend** — deploy `backend/` to Railway or Render as a Docker service; add a second
   service running `celery -A app.workers.celery_app worker` from the same image. Set all env
   vars from `.env.example`. Run `alembic upgrade head` and the seed script once after first
   deploy (the `run-migrations` job in `.github/workflows/deploy.yml` automates this).
5. **Frontend** — import the repo into Vercel, set root directory to `frontend/`, set
   `NEXT_PUBLIC_API_URL` to the deployed backend URL.
6. **CI/CD** — add repository secrets: `RAILWAY_TOKEN`, `RAILWAY_SERVICE_ID` (or a Render deploy
   hook URL), `VERCEL_TOKEN`, `VERCEL_ORG_ID`, `VERCEL_PROJECT_ID`, `PRODUCTION_DATABASE_URL`.
   Every push to `main` that passes CI triggers `.github/workflows/deploy.yml` automatically.

## Security notes

- Refresh tokens rotate on every use and are stored server-side only as SHA-256 hashes.
- Rate limiting is IP-based via Redis, fixed-window, fails open (never takes the API down over
  a Redis blip) — documented tradeoff in `rate_limiter.py`.
- CORS uses an explicit origin allow-list, never `*` with credentials.
- The frontend stores tokens in `localStorage` (not cookies) — a deliberate MVP tradeoff since
  there's no server-rendered auth-dependent page. This is XSS-sensitive; production hardening
  should add a strict CSP header before handling real customer data.
- **Known accepted dev-tooling advisory**: `vitest`'s underlying `esbuild` dev server has a
  moderate advisory (GHSA-67mh-4wv8-2f99) that requires the local dev server to be network-
  exposed to exploit — it does not affect `vitest run` in CI or any production artifact.
  Re-evaluate when Vitest 4.x (breaking change) is adopted.

## Scope & future enhancements

**MVP-scoped document types** (full structured extraction): Invoice, Resume, Contract.
All other categories (Purchase Order, Insurance Claim, Bank Statement, Tax Document, Medical
Report, Legal Agreement) are classified and OCR'd but do not yet have a dedicated extraction
schema — a deliberate scope cut, not a missing feature (see Phase 1 planning doc).

Not yet built:
- Email delivery for notifications (SMTP client is stubbed; task/queue routing exists)
- Scheduled daily/monthly report generation via Celery Beat (task stub exists in
  `tasks_reports.py`)
- Forgot-password / email-verification flows (schemas exist; SMTP wiring pending)
- pgvector migration path once FAISS's single-file model stops scaling
