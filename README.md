<div align="center">

# 🏙️ CivicLens

**AI-powered civic issue reporting and accountability platform.**

Snap a photo of a pothole, a broken streetlight or overflowing garbage. AI identifies the problem,
routes it to the right department and tracks it until the citizen confirms it is actually fixed.

![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-3-06B6D4?logo=tailwindcss&logoColor=white)
![Python](https://img.shields.io/badge/Python-FastAPI-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)
![Gemini](https://img.shields.io/badge/AI-Gemini_Vision-8E75B2?logo=googlegemini&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)

</div>

---

## 📑 Table of contents

- [How it works](#how-it-works)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Architecture](#architecture)
- [Database Schema](#database-schema)
- [Project Structure](#project-structure)
- [Setup (native, without Docker)](#setup-native-without-docker)
- [Environment Variables](#environment-variables)
- [Testing](#testing)
- [Docker](#docker)
- [API Documentation](#api-documentation)
- [Deployment](#deployment)
- [Future Improvements](#future-improvements)

More docs: [User guide by role](INSTRUCTIONS.md) · [Architecture diagrams](ARCHITECTURE.md)

## How it works

```
📸 Report  →  🤖 AI triage  →  🏢 Department  →  🔧 Resolution  →  ✅ Citizen verification
```

Citizens report civic infrastructure problems (potholes, broken streetlights, garbage,
water leaks, blocked drains, damaged public infrastructure) with a photo and GPS
location. AI classifies the issue and estimates severity, the system routes it to the
right department, checks for duplicate reports nearby, and tracks it through a full
accountability lifecycle — assignment, acknowledgment, resolution, and citizen
verification — with SLA deadlines, notifications, and a public transparency dashboard
throughout.

## Features

- **Citizen reporting**: photo upload, GPS capture + reverse geocoding, AI-assisted
  classification with human confirmation
- **AI Triage**: category/severity/confidence classification via a swappable AI
  provider abstraction (Gemini by default, falls back to human review if AI fails)
- **Duplicate detection**: geo-proximity + perceptual image hashing + category
  matching, with citizen choice to link an additional report instead of creating a
  redundant one
- **Full issue lifecycle**: Reported → AI Triaged/Assigned → Acknowledged → In
  Progress → Resolved → Verified → Closed (or Reopened), with a complete status
  history and department assignment audit trail
- **SLA engine**: configurable per-priority deadlines with ON_TIME / AT_RISK /
  BREACHED status, computed live
- **Notifications**: in-app notifications on every lifecycle event, with an optional
  real email backend (SMTP) behind the same abstraction
- **Public transparency dashboard**: live statistics, charts, and an anonymized map —
  no login required
- **Admin console**: summary metrics, issue filtering/search, AI-classification
  override, department & user management, and a full audit log of every
  administrative action
- **Role-based access control**: Citizen / Department Officer / Admin, enforced
  server-side on every endpoint

## Tech Stack

**Frontend**: React, TypeScript, Vite, Tailwind CSS, React Router, Axios, React Hook
Form + Zod, Recharts, Leaflet/React-Leaflet

**Backend**: Python, FastAPI, SQLAlchemy, Alembic, PostgreSQL, JWT auth
(python-jose), passlib/bcrypt, Pillow + imagehash (perceptual hashing), Google
Gemini (AI vision), Cloudinary (image storage)

## Architecture

```mermaid
graph TD
    Citizen[Citizen / Officer / Admin] --> Frontend[React Frontend]
    Frontend -->|REST API| Backend[FastAPI Backend]
    Backend --> DB[(PostgreSQL)]
    Backend --> AI[AI Service Abstraction]
    Backend --> Storage[Storage Service Abstraction]
    Backend --> Email[Email Service Abstraction]
    AI --> Gemini[Gemini Vision]
    Storage --> Cloudinary[Cloudinary]
    Email --> Console[Console log — default]
    Email -.optional.-> SMTP[Real SMTP provider]
```

The AI, Storage, and Email layers are each a swappable interface
(`AIService`, `StorageService`, `EmailService`) — the rest of the app only talks to
the interface, so a provider can be swapped without touching business logic. Every AI
or email failure degrades gracefully (human review queue / logged-only) instead of
blocking the user.

## Database Schema

Core tables: `users`, `departments`, `civic_issues`, `issue_status_history`,
`issue_assignments`, `duplicate_reports`, `notifications`, `audit_logs`.

Key `civic_issues` fields: category/severity/priority/status (all enums), AI fields
(`ai_category`, `ai_severity`, `ai_confidence`, `ai_summary`), `image_phash` (duplicate
detection), `report_count` (linked duplicate reports), `resolution_notes` /
`resolution_image_url`, and full lifecycle timestamps
(`acknowledged_at`/`assigned_at`/`in_progress_at`/`resolved_at`/`verified_at`/`closed_at`).

## Project Structure

```
CivicLens/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config/          # settings, database session
│   │   ├── models/          # SQLAlchemy models
│   │   ├── schemas/         # Pydantic request/response schemas
│   │   ├── routes/          # API routers (auth, issues, ai, dashboard, departments, notifications, admin)
│   │   ├── services/        # business logic (triage, duplicate detection, SLA, priority, notifications, audit)
│   │   ├── repositories/    # data access
│   │   ├── middleware/      # JWT auth + role guards
│   │   ├── ai/              # AI service abstraction (Gemini / local fallback)
│   │   ├── notifications/   # email service abstraction (console / SMTP)
│   │   └── utils/           # security, file validation, geo helpers
│   ├── migrations/          # Alembic
│   ├── tests/               # pytest suite
│   ├── seed_data.py         # departments + demo admin/officer accounts
│   ├── Dockerfile
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   ├── components/
│   │   ├── context/
│   │   ├── services/
│   │   ├── lib/             # chart color theme
│   │   └── types/
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── package.json
│   └── .env.example
└── docker-compose.yml
```

## Setup (native, without Docker)

### 1. PostgreSQL database

```sql
CREATE DATABASE civiclens;
CREATE USER civiclens_user WITH PASSWORD 'changeme';
GRANT ALL PRIVILEGES ON DATABASE civiclens TO civiclens_user;
```

On PostgreSQL 15+, database-level privileges don't include schema-level ones — connect
to the `civiclens` database specifically (not `postgres`) and also run:

```sql
GRANT ALL ON SCHEMA public TO civiclens_user;
```

### 2. Backend

```bash
cd backend
python -m venv .venv

# Activate the virtual environment
.venv\Scripts\activate          # Windows
source .venv/bin/activate        # macOS / Linux

pip install -r requirements.txt
cp .env.example .env             # Windows: copy .env.example .env
```

Edit `.env`: set a real `JWT_SECRET`, your `DATABASE_URL`, and (optional) `GEMINI_API_KEY`
/ `CLOUDINARY_*` credentials — the app works without them (falls back to human review /
local disk storage), but real AI classification and cloud image hosting need them.

```bash
python -m alembic upgrade head
python -m app.seed_data
python -m uvicorn app.main:app --reload
```

`seed_data.py` creates the 5 departments plus demo staff accounts (development only):

| Role | Email | Password |
|---|---|---|
| Admin | admin@civiclens.gov | Admin@12345 |
| Roads Officer | officer.roads@civiclens.gov | Officer@12345 |
| Electrical Officer | officer.electrical@civiclens.gov | Officer@12345 |
| Sanitation Officer | officer.sanitation@civiclens.gov | Officer@12345 |
| Water Officer | officer.water@civiclens.gov | Officer@12345 |
| Public Works Officer | officer.publicworks@civiclens.gov | Officer@12345 |

### 3. Frontend

```bash
cd frontend
npm install
cp .env.example .env             # Windows: copy .env.example .env
npm run dev
```

Visit `http://localhost:5173`.

## Environment Variables

See `backend/.env.example` and `frontend/.env.example` for the full list. Key groups:

- `DATABASE_URL`, `JWT_SECRET` — required
- `AI_PROVIDER` / `GEMINI_API_KEY` / `AI_CONFIDENCE_THRESHOLD` — AI triage (optional; falls back to human review)
- `STORAGE_PROVIDER` / `CLOUDINARY_*` — image storage (optional; falls back to local disk)
- `EMAIL_PROVIDER` / `SMTP_*` — email notifications (optional; falls back to console logging)
- `SLA_HOURS_P1..P4`, `SLA_AT_RISK_THRESHOLD` — SLA engine, fully configurable

Never commit real `.env` files.

## Testing

```bash
cd backend
python -m pytest                 # with the virtual environment activated
```

Tests run against a **separate** database (never your dev data) — create it once:

```sql
CREATE DATABASE civiclens_test;
```

Then, connected to `civiclens_test` specifically:

```sql
GRANT ALL ON SCHEMA public TO civiclens_user;
```

The suite covers: password hashing & JWT, the priority engine (severity → priority,
duplicate-count escalation), the SLA engine (ON_TIME/AT_RISK/BREACHED under all
combinations, judged at resolution time for closed issues), duplicate detection
(geo + perceptual image hash + category scoring), AI-failure resilience (a raising AI
provider degrades to human review instead of blocking submission), authentication,
role-based authorization (citizens blocked from admin routes, officers blocked from
other departments' issues, only the original reporter can verify), and a full
API-level lifecycle test (create → assign → acknowledge → in progress → resolve →
citizen disputes → reopen → resume, and separately, verify → closed).

External services (Gemini, Cloudinary) are mocked in tests — no API keys or network
access needed to run the suite.

## Docker

Requires Docker Desktop (not required for native development above).

```bash
docker compose up --build
```

Starts PostgreSQL, the backend (auto-runs migrations on startup), and the frontend
(built and served via nginx, which reverse-proxies `/api` and `/uploads` to the
backend). Frontend: `http://localhost:5173`. Backend docs: `http://localhost:8000/docs`.

Note: `docker-compose.yml`'s Postgres credentials are for local/dev convenience only —
change them for any real deployment.

## API Documentation

FastAPI generates interactive docs automatically: `http://localhost:8000/docs`
(Swagger UI) or `/redoc`. Every endpoint's docstring describes its behavior,
authorization requirements, and error responses.

## Deployment

For a real deployment: set strong secrets (`JWT_SECRET`, DB password), configure real
`GEMINI_API_KEY` / `CLOUDINARY_*` / `SMTP_*` credentials, set `CORS_ORIGINS` to your
actual frontend domain, run behind HTTPS (a reverse proxy/load balancer terminating
TLS in front of the containers), and point `DATABASE_URL` at a managed PostgreSQL
instance rather than the bundled container.

## Future Improvements

WhatsApp/voice reporting, multilingual support, OCR, traffic-aware prioritization,
IoT sensor integration, predictive maintenance, a model fine-tuned on local civic
infrastructure, a native mobile app, push notifications, heat-map based city
planning, and government API integration.

---

<div align="center">

Made with ❤️ by [@roshinireddy454](https://github.com/roshinireddy454)

</div>
