---
paths:
  - "backend/**"
---

# Backend standards (FastAPI)

These load whenever a file under `backend/` is opened.

## Layers

| Layer | Folder | May do | Must not do |
|---|---|---|---|
| Route | `app/api/v1/routes/` | Declare path, auth dependency, rate limit, `response_model`; call one service | Query the database, hold business logic |
| Service | `app/services/` | Business rules, limits, orchestration, raise `HTTPException` | Build SQL. Ask a repository instead |
| Repository | `app/repositories/` | Every `select`, `insert`, `update`, `delete` | Business rules, HTTP errors |
| Schema | `app/schemas/` | Pydantic v2 request and response models | Import ORM models into responses untyped |
| Model | `app/models/` | SQLAlchemy ORM tables | Validation logic for requests |
| AI | `app/ai/` | Claude API client, prompts, parsing model output | Database access |

Known drift: `services/recommendation_service.py` runs `select(...)` directly. Do not copy that pattern. When you touch that code, move the queries into a repository.

## Endpoints

- Paths live under `/api/v1/<resource>`. One route file per resource.
- Every endpoint sets `response_model` and an explicit `status_code` for creates (201) and deletes (204).
- Anything user-specific depends on `get_current_user` from `app/core/deps.py` and filters by `current_user.id`. Never trust a user id from the request body or URL.
- Auth and expensive endpoints carry a `slowapi` limit, like `routes/auth.py`.
- Errors are `HTTPException` with a clear `detail` string. The frontend shows `detail` to the user, so write it for a person.

## Database

- Driver is psycopg 3 async. URLs start with `postgresql+psycopg_async://`. asyncpg is not installed.
- All sessions are `AsyncSession`. Always `await`. Load relationships with `selectinload`, never rely on lazy loading in async code.
- Any model change needs a migration: `.venv/Scripts/alembic revision --autogenerate -m "what changed"`, then read the generated file before applying it. Existing migration files are never edited.

## Claude API

- Load the `claude-api` skill before changing anything in `app/ai/`. Take model ids and parameters from it, not from memory.
- The key is read from `settings.anthropic_api_key` and never leaves the backend.
- User text (mood prompt, review text) goes in the user message as data. It is never concatenated into the system prompt.
- Model output is untrusted. Parse it, validate the shape, and handle bad JSON, a refusal, a timeout, and an API error without returning a 500.
- Keep the daily limit and the 24 hour cache. They control cost.

## Tests

- pytest with `asyncio_mode = auto`. Use the `client` and `db` fixtures from `tests/conftest.py`.
- Tests hit the real test database on port 5433. Mock only outside services (Open Library, Claude API).
- Use unique emails and ids per test (`uuid.uuid4().hex`), as the existing tests do, so tests do not collide.
- Each new endpoint gets at least: the happy path, unauthenticated (401), another user's data (403 or 404), and invalid input (422).
- Run from `backend/`:
  `DATABASE_URL=postgresql+psycopg_async://bookdrop:bookdrop@localhost:5433/bookdrop_test .venv/Scripts/python -m pytest tests/ -q`

## Style

- Type hints on every function. `str | None`, not `Optional[str]`.
- `httpx.AsyncClient` for outbound HTTP, with a timeout.
- Settings come from `app/core/config.py`. No `os.environ` reads scattered in the code. New settings are added to `.env.example` with a placeholder value.
- Log with `logging.getLogger(__name__)`. Never log tokens, passwords, or full request bodies.
