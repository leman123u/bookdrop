# Bookdrop — Claude Code Project Guide

## What This Project Is

Bookdrop is an AI-powered book discovery app. Users build shelves, rate books, and get Claude AI-generated recommendations based on their reading history and mood context.

## Stack

| Layer | Tech |
|-------|------|
| Frontend | Next.js 14+ (App Router), TypeScript, Tailwind CSS, shadcn/ui |
| Backend | Python 3.11+, FastAPI, SQLAlchemy, Pydantic v2, Alembic |
| Database | PostgreSQL |
| AI | Anthropic Claude API (claude-sonnet-4-6 or newer) |
| Auth | JWT (backend) + httpOnly cookie (frontend) |
| State | React Query (server state), Zustand (client state) |
| Validation | Zod (frontend mirrors backend Pydantic schemas) |
| Testing | pytest + real test DB (backend), Playwright (frontend E2E) |
| Deploy | Vercel (frontend), Railway or Render (backend + DB) |

## Folder Conventions

```
bookdrop/
  backend/
    app/
      api/v1/routes/     # one file per resource (books.py, shelves.py, etc.)
      core/              # config.py, security.py, deps.py
      models/            # SQLAlchemy ORM models only
      schemas/           # Pydantic request/response schemas only
      services/          # business logic — no DB calls
      repositories/      # all DB queries live here
      ai/                # Claude API integration
    alembic/
    tests/
  frontend/
    app/                 # App Router pages & layouts
    components/ui/       # shadcn/ui primitives (do not edit manually)
    components/          # feature components
    hooks/               # React Query hooks (one per resource)
    lib/
      api.ts             # typed fetch wrapper
      schemas/           # Zod schemas (mirroring backend Pydantic)
    types/               # shared TypeScript interfaces
  docs/
    brainstorm.md
    prd.md
    srs.md
    execution-plan.md
    ux/
    ui/
```

## Rules — Never Do

- No direct DB queries in route files — use repositories
- No `any` in TypeScript — strict mode is enforced
- No synchronous Claude API calls that block HTTP responses — use background tasks
- No editing files in `components/ui/` — customize via `globals.css` CSS variables
- No mixing SQLAlchemy models and Pydantic schemas — they are separate layers
- No skipping Alembic — every schema change gets a migration

## Preferred Libraries

- `httpx` for async HTTP in Python (not `requests`)
- `python-jose` for JWT
- `passlib[bcrypt]` for password hashing
- `react-query` (TanStack Query v5) for server state
- `zod` for frontend validation
- `shadcn/ui` for UI components

## Claude Code Workflow

| Situation | What to do |
|-----------|------------|
| Planning a feature (3+ files) | `/plan` before writing any code |
| Before merging a PR | `/review` skill |
| Before launch | `/security-review` skill |
| After completing a feature | `/simplify` skill to clean up |
| Claude API integration work | `/claude-api` skill |

## Session Startup

Read this file at the start of every session to restore context before writing code.

## Current Sprint Goal

See `docs/execution-plan.md` for current sprint details.
