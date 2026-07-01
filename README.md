# Smart Reminder Calendar

AI-powered reminder calendar for one-time events and recurring routines.

This project is structured as a portfolio-ready full-stack web app:

- **Frontend:** Next.js + TypeScript
- **Backend:** FastAPI REST API
- **Database:** PostgreSQL with SQLAlchemy
- **AI:** Gemini or OpenAI generated routine email content
- **Email:** Gmail App Password based reminder delivery
- **Scheduler:** APScheduler background reminder checks
- **Demo:** Public frontend demo mode that works without exposing private API keys

## Features

- Month calendar view for events and routines
- One-time events with multiple reminders
- Event checklist items
- Recurring routines with daily, weekday, and weekly schedules
- Routine AI instruction field for personalized email copy
- Gmail reminder emails
- Settings page for email and AI provider configuration
- REST API endpoints for events, routines, settings, and calendar data
- Safe public demo mode using browser-local data

## Architecture

```mermaid
flowchart TD
  Browser["Browser / Vercel Demo"] --> Next["Next.js + TypeScript"]
  Next -->|"REST API when available"| FastAPI["FastAPI Backend"]
  Next -->|"Fallback for public demo"| DemoStore["Local Demo Store"]
  FastAPI --> SQLAlchemy["SQLAlchemy Models"]
  SQLAlchemy --> Postgres["PostgreSQL"]
  FastAPI --> Scheduler["APScheduler"]
  Scheduler --> Gmail["Gmail SMTP"]
  Scheduler --> AI["Gemini / OpenAI"]
```

## Repository Layout

```text
.
├── app/                 # FastAPI backend, scheduler, models, services
├── frontend/            # Next.js frontend
├── templates/           # Legacy server-rendered pages kept for compatibility
├── tests/               # Backend unit tests
├── docker-compose.yml   # Local PostgreSQL service
├── requirements.txt     # Python dependencies
└── .env.example         # Backend environment template
```

## Free Portfolio Demo

You can deploy only the `frontend/` folder to Vercel for a free public demo.

In Vercel:

- **Framework:** Next.js
- **Root Directory:** `frontend`
- **Environment Variable:** `NEXT_PUBLIC_DEMO_MODE=true`

With demo mode enabled, the app uses browser `localStorage` for demo events, routines, settings, and calendar data. Visitors can click around and create/edit/delete items without a paid backend or private email/API credentials.

## Local Full-Stack Setup

### 1. Start PostgreSQL

```bash
docker compose up -d
```

### 2. Configure backend environment

```bash
cp .env.example .env
```

Default local database URL:

```text
DATABASE_URL=postgresql://reminder_user:reminder_password@127.0.0.1:5432/reminder_db
```

### 3. Install backend dependencies

```bash
python3 -m pip install -r requirements.txt
```

### 4. Start FastAPI

```bash
python3 -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

Backend API:

```text
http://127.0.0.1:8001/api/calendar
```

### 5. Start Next.js

```bash
cd frontend
npm install
cp .env.local.example .env.local
npm run dev
```

Frontend:

```text
http://127.0.0.1:3000
```

For local full-stack mode, keep:

```text
NEXT_PUBLIC_DEMO_MODE=false
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8001
```

## AI and Email Configuration

Use the Settings page to configure:

- Gmail address
- Gmail app password
- AI provider: `gemini` or `openai`
- Gemini/OpenAI API key
- Model name

Do not commit real keys. `.env` and frontend local env files are ignored by Git.

## REST API

Main endpoints:

```text
GET    /api/calendar
GET    /api/events
POST   /api/events
GET    /api/events/{id}
PUT    /api/events/{id}
DELETE /api/events/{id}
GET    /api/routines
POST   /api/routines
GET    /api/routines/{id}
PUT    /api/routines/{id}
DELETE /api/routines/{id}
GET    /api/settings
PUT    /api/settings
```

## Tests

```bash
python3 -m unittest tests.test_api_serializers tests.test_ai_routine_email tests.test_scheduler tests.test_form_parsing -v
```

Frontend checks:

```bash
cd frontend
npm run typecheck
npm run build
```

## Resume Summary

Built an AI-powered reminder calendar with Next.js, FastAPI, SQLAlchemy, PostgreSQL, recurring scheduler logic, Gmail reminders, and Gemini/OpenAI-generated personalized routine emails. Designed REST APIs and a safe public demo mode for portfolio access without exposing private credentials.
