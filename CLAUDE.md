# Bookdrop — Claude Code Project Guide

## What This Project Is

Bookdrop is an AI-powered book discovery app. Users build shelves, rate books, and get Claude AI-generated recommendations based on their reading history and mood context.

## Stack

| Layer | Tech |
|-------|------|
| Frontend | Next.js 16 (App Router), React 19, TypeScript, Tailwind CSS v4, shadcn/ui |
| Backend | Python 3.14 locally (3.11 in CI), FastAPI, SQLAlchemy async, Pydantic v2, Alembic |
| Database | PostgreSQL 16, psycopg 3 async driver (`postgresql+psycopg_async://`) |
| AI | Anthropic Claude API. Take model ids from the `claude-api` skill, not from memory |
| Auth | JWT bearer token from the backend. The frontend keeps it in `localStorage` plus a readable cookie (`lib/token.ts`); the httpOnly cookie in the plan is not built yet. Firebase auth is being added. Check the code before changing auth |
| State | React Query (server state) |
| Validation | Zod 4 (frontend mirrors backend Pydantic schemas) |
| Testing | pytest + real test DB (backend). No frontend test runner yet; Playwright E2E is planned |
| Deploy | Vercel (frontend), Railway or Render (backend + DB) |

## Commands

| Task | Where | Command |
|------|-------|---------|
| Start databases | repo root | `docker compose up -d` (dev on 5432, test on 5433) |
| Backend dev server | `backend/` | `.venv/Scripts/uvicorn app.main:app --reload` |
| Backend tests | `backend/` | `DATABASE_URL=postgresql+psycopg_async://bookdrop:bookdrop@localhost:5433/bookdrop_test .venv/Scripts/python -m pytest tests/ -q` |
| New migration | `backend/` | `.venv/Scripts/alembic revision --autogenerate -m "..."` then `.venv/Scripts/alembic upgrade head` |
| Frontend dev server | `frontend/` | `npm run dev` |
| Type-check | `frontend/` | `node node_modules/typescript/bin/tsc --noEmit` |
| Lint | `frontend/` | `npm run lint` |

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
  .claude/
    agents/              # the team (one file per role)
    rules/               # backend and frontend standards, loaded by path
    skills/              # build-feature, ship-check, learning-mode
    hooks/               # scripts that enforce the gates
    settings.json        # shared permissions and hooks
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

- No secrets in the repo — `backend/.env` and `backend/firebase-admin.json` stay untracked and are never read or printed
- No work directly on `main` — use a feature branch

Detailed standards load automatically from `.claude/rules/backend.md` and `.claude/rules/frontend.md` when files in those folders are opened.

## The Team

The main session is the orchestrator. It delegates to the agents in `.claude/agents/`:

| Agent | Job | Can edit |
|-------|-----|----------|
| `architect` | Plan, API contract, data model | No |
| `backend-engineer` | Everything in `backend/` | `backend/` |
| `frontend-engineer` | Everything in `frontend/` | `frontend/` |
| `designer` | Screen specs, visual review against the design system | No |
| `qa-engineer` | Tests and edge cases | Test files only |
| `security-reviewer` | Auth, secrets, data access, prompts | No |
| `supervisor` | Independent final review, runs on a different model | No |
| `devops` | Docker, CI, deploy preparation | Infra files |

## Claude Code Workflow

| Situation | What to do |
|-----------|------------|
| Feature across backend and frontend, or 3+ files | `/build-feature <description>` |
| Small fix in one folder | The builder agent for that folder, plus a regression test |
| Before any code commit, PR, or saying "done" | `/ship-check` (required: a hook blocks code commits without supervisor approval) |
| Claude API integration work | `/claude-api` skill |
| Want explanations while building | `/learning-mode` |
| Large or risky change | `/code-review` as an extra pass |
| Before launch | `/security-review` |

## What Is Enforced by Hooks

These run automatically from `.claude/settings.json`. They apply to Claude's actions, not to commands you type yourself.

- Edits to `.env` files, service-account keys, `components/ui/`, and existing migrations are blocked
- Every edited file is linted (frontend) or syntax-checked (backend) straight away
- Claude cannot end a turn while changed code fails type-check, lint, or tests
- Code commits need a supervisor approval for exactly the current changes; secrets cannot be committed; force-push is blocked

## Current Sprint Goal

See `docs/execution-plan.md` for current sprint details.
