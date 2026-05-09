# Bookdrop — Software Requirements Specification

**Version:** 1.0  
**Status:** Draft  
**Last updated:** 2026-05-09

---

## 1. System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENT BROWSER                          │
│                   Next.js (App Router, SSR)                     │
└────────────────────────────┬────────────────────────────────────┘
                             │ HTTPS / JSON
┌────────────────────────────▼────────────────────────────────────┐
│                    BACKEND (FastAPI / Python)                    │
│                                                                 │
│  ┌────────────┐  ┌─────────────┐  ┌──────────────────────────┐ │
│  │  API Routes │  │  Services   │  │   AI Layer (app/ai/)     │ │
│  │  /api/v1/  │→ │  (logic)    │→ │   Claude API calls       │ │
│  └────────────┘  └──────┬──────┘  └──────────────────────────┘ │
│                         │                                       │
│                  ┌──────▼──────┐                                │
│                  │ Repositories│ (all DB queries)               │
│                  └──────┬──────┘                                │
└─────────────────────────┼───────────────────────────────────────┘
                          │
        ┌─────────────────┼─────────────────┐
        │                 │                 │
┌───────▼──────┐  ┌───────▼──────┐  ┌──────▼───────────┐
│  PostgreSQL  │  │  Open Library │  │  Anthropic       │
│  (our DB)   │  │  API          │  │  Claude API      │
└─────────────┘  └──────────────┘  └──────────────────┘
```

---

## 2. Data Models (ERD)

### User
```
users
├── id              UUID         PK
├── email           VARCHAR(255) UNIQUE NOT NULL
├── password_hash   TEXT         NOT NULL
├── display_name    VARCHAR(100) NOT NULL
├── bio             TEXT         NULLABLE
├── avatar_url      TEXT         NULLABLE
├── created_at      TIMESTAMPTZ  DEFAULT now()
└── updated_at      TIMESTAMPTZ  DEFAULT now()
```

### Book (cached from Open Library after first fetch)
```
books
├── id              UUID         PK
├── open_library_id VARCHAR(50)  UNIQUE NOT NULL  -- e.g., "OL1234W"
├── title           VARCHAR(500) NOT NULL
├── author          VARCHAR(500) NOT NULL          -- "Last, First" or primary author
├── cover_url       TEXT         NULLABLE
├── description     TEXT         NULLABLE
├── published_year  INTEGER      NULLABLE
├── page_count      INTEGER      NULLABLE
├── genres          JSONB        NULLABLE          -- ["fiction", "literary"]
├── created_at      TIMESTAMPTZ  DEFAULT now()
└── updated_at      TIMESTAMPTZ  DEFAULT now()
```

### ShelfEntry (user ↔ book relationship)
```
shelf_entries
├── id              UUID         PK
├── user_id         UUID         FK → users.id ON DELETE CASCADE
├── book_id         UUID         FK → books.id ON DELETE CASCADE
├── shelf           VARCHAR(20)  NOT NULL  -- 'read' | 'currently_reading' | 'want_to_read'
├── added_at        TIMESTAMPTZ  DEFAULT now()
└── updated_at      TIMESTAMPTZ  DEFAULT now()

UNIQUE(user_id, book_id)  -- one entry per user per book
```

### Review
```
reviews
├── id              UUID         PK
├── user_id         UUID         FK → users.id ON DELETE CASCADE
├── book_id         UUID         FK → books.id ON DELETE CASCADE
├── rating          SMALLINT     NOT NULL  -- 1–5
├── text            VARCHAR(500) NULLABLE
├── created_at      TIMESTAMPTZ  DEFAULT now()
└── updated_at      TIMESTAMPTZ  DEFAULT now()

UNIQUE(user_id, book_id)  -- one review per user per book
```

### RecommendationSession
```
recommendation_sessions
├── id              UUID         PK
├── user_id         UUID         FK → users.id ON DELETE CASCADE
├── mood_prompt     TEXT         NULLABLE
├── created_at      TIMESTAMPTZ  DEFAULT now()
└── expires_at      TIMESTAMPTZ  DEFAULT (now() + interval '24 hours')
```

### RecommendationItem
```
recommendation_items
├── id              UUID         PK
├── session_id      UUID         FK → recommendation_sessions.id ON DELETE CASCADE
├── book_id         UUID         FK → books.id ON DELETE SET NULL  -- NULLABLE: book may not be in our DB
├── title           VARCHAR(500) NOT NULL   -- stored directly in case book isn't in our DB
├── author          VARCHAR(500) NOT NULL
├── explanation     TEXT         NOT NULL   -- Claude's explanation text
├── confidence      VARCHAR(20)  NOT NULL   -- 'high_match' | 'interesting_stretch' | 'wild_card'
└── rank            SMALLINT     NOT NULL   -- 1 = top rec
```

---

## 3. API Contracts

Base URL: `/api/v1`

### Auth

#### `POST /auth/register`
```
Request:
  { "email": str, "password": str, "display_name": str }

Response 201:
  { "id": uuid, "email": str, "display_name": str, "created_at": datetime }

Errors:
  400 — email already registered
  422 — validation error (weak password, invalid email)
```

#### `POST /auth/login`
```
Request:
  { "email": str, "password": str }

Response 200:
  { "access_token": str, "token_type": "bearer", "user": { id, email, display_name } }

Errors:
  401 — invalid credentials
```

#### `GET /auth/me`
```
Auth: Bearer token required

Response 200:
  { "id": uuid, "email": str, "display_name": str, "bio": str|null, "avatar_url": str|null, "created_at": datetime }
```

---

### Books

#### `GET /books/search?q={query}&limit=10`
```
Auth: Bearer token required

Description: Searches Open Library API, caches results in our books table, returns results.

Response 200:
  {
    "results": [
      { "id": uuid, "open_library_id": str, "title": str, "author": str,
        "cover_url": str|null, "published_year": int|null, "page_count": int|null }
    ]
  }
```

#### `GET /books/{book_id}`
```
Auth: Bearer token required

Response 200:
  { full Book object }

Errors:
  404 — not found
```

---

### Shelves

#### `GET /shelves/me`
```
Auth: Bearer token required

Response 200:
  {
    "read": [ { ShelfEntry + Book + Review } ],
    "currently_reading": [ { ShelfEntry + Book } ],
    "want_to_read": [ { ShelfEntry + Book } ]
  }
```

#### `POST /shelves`
```
Auth: Bearer token required

Request:
  { "book_id": uuid, "shelf": "read" | "currently_reading" | "want_to_read" }

Response 201:
  { ShelfEntry object }

Errors:
  409 — book already on a shelf (use PATCH to move it)
```

#### `PATCH /shelves/{entry_id}`
```
Auth: Bearer token required

Request:
  { "shelf": "read" | "currently_reading" | "want_to_read" }

Response 200:
  { updated ShelfEntry }

Errors:
  403 — not the owner
  404 — not found
```

#### `DELETE /shelves/{entry_id}`
```
Auth: Bearer token required

Response 204: no content

Errors:
  403 — not the owner
  404 — not found
```

---

### Reviews

#### `POST /reviews`
```
Auth: Bearer token required

Request:
  { "book_id": uuid, "rating": int (1–5), "text": str|null (max 500) }

Response 201:
  { Review object }

Errors:
  409 — review already exists (use PATCH)
  422 — rating out of range or book not on Read shelf
```

#### `PATCH /reviews/{review_id}`
```
Auth: Bearer token required

Request:
  { "rating": int|null, "text": str|null }

Response 200:
  { updated Review }
```

#### `DELETE /reviews/{review_id}`
```
Auth: Bearer token required
Response 204: no content
```

---

### Recommendations

#### `GET /recommendations/sessions`
```
Auth: Bearer token required

Response 200:
  { "sessions": [ { id, mood_prompt, created_at, items: [ RecommendationItem ] } ] }
```

#### `GET /recommendations/sessions/active`
```
Auth: Bearer token required

Description: Returns the most recent non-expired session (within 24h), or null.

Response 200:
  { session with items } or { "session": null }
```

#### `POST /recommendations/sessions`
```
Auth: Bearer token required

Request:
  { "mood_prompt": str|null }

Description:
  Creates a new session. Calls Claude API synchronously (may take 3–8 seconds).
  Requires at least 3 rated books on Read shelf — returns 422 otherwise.
  Rate limited: max 5 sessions per user per day.

Response 201:
  { session with items }

Errors:
  422 — fewer than 3 rated books on Read shelf
  429 — daily limit reached (5 sessions/day)
```

---

## 4. Auth Flow

```
1. User submits login form
2. POST /auth/login → backend validates credentials → returns JWT (1-hour expiry)
3. Frontend stores JWT in memory (not localStorage) — refresh via httpOnly cookie
4. All authenticated requests include: Authorization: Bearer <token>
5. Backend FastAPI dependency: Depends(get_current_user) validates JWT on every request
6. Token refresh: silent refresh using httpOnly refresh token (7-day expiry)
```

JWT payload:
```json
{ "sub": "<user_id>", "exp": <unix_timestamp>, "iat": <unix_timestamp> }
```

---

## 5. Claude API Integration

**Location:** `backend/app/ai/recommender.py`

**When it's called:** `POST /recommendations/sessions` triggers `RecommenderService.generate(user_id, mood_prompt)`

**Call pattern:** Synchronous (blocking), called from the service layer, not from a route directly.

**Minimum input:** At least 3 books from the user's Read shelf with ratings.

**Prompt structure:**
```
You are a personal book advisor.

The user has read and rated the following books:
{for each Read book: "- {title} by {author} — {rating}/5 stars{if review: ': "{review_text}"'}"}

{if mood_prompt: 'Today they are looking for: "{mood_prompt}"'}

Books already on their shelves to EXCLUDE from recommendations:
{comma-separated list of all shelf book titles}

Recommend 3–5 books this person would genuinely love. Requirements:
- Do NOT recommend any book already on their shelves
- For each book, explain in 1–2 sentences specifically why it suits THIS person's taste
- Assign confidence: "high_match" (very similar to loved books), "interesting_stretch" (different genre but confident), or "wild_card" (a surprise)

Respond ONLY with valid JSON:
{
  "recommendations": [
    {
      "title": "string",
      "author": "string",
      "explanation": "string",
      "confidence": "high_match|interesting_stretch|wild_card"
    }
  ]
}
```

**Model:** `claude-sonnet-4-6` (or latest available at time of Sprint 5)

**Prompt caching:** Enable caching for the system prompt block to reduce token costs.

**After Claude responds:**
1. Parse JSON response
2. For each recommendation: search `books` table for existing match, or create stub entry
3. Persist `RecommendationSession` + `RecommendationItem` records
4. Return to caller

**Error handling:**
- If Claude returns malformed JSON: retry once, then return 502 to client
- If Claude API times out (>15s): return 504 to client

---

## 6. External API: Open Library

**Base URL:** `https://openlibrary.org`

**Search endpoint:** `GET /search.json?q={query}&limit=10`

**After fetching:**
- Check if `open_library_id` already exists in our `books` table
- If yes: return cached record
- If no: insert into `books` table, return new record

**Cover images:** `https://covers.openlibrary.org/b/id/{cover_id}-M.jpg`

---

## 7. Non-Functional Requirements

| Requirement | Target |
|-------------|--------|
| API response time (non-Claude) | < 200ms p95 |
| Claude recommendation response | < 10s p95 |
| Uptime | 99.5% |
| Auth token security | httpOnly cookie for refresh token; access token in memory only |
| Password storage | bcrypt, min cost factor 12 |
| HTTPS | Required everywhere, no HTTP |
| Rate limiting | 5 rec sessions/user/day; 100 API req/min general |
| Input validation | Pydantic v2 on all endpoints; no raw SQL |
| DB connection pooling | SQLAlchemy connection pool, max 20 connections |

---

## 8. Environment Variables

```
# Backend
DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/bookdrop
ANTHROPIC_API_KEY=sk-ant-...
JWT_SECRET_KEY=<random 64-char string>
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_DAYS=7
OPEN_LIBRARY_BASE_URL=https://openlibrary.org
CORS_ORIGINS=http://localhost:3000,https://bookdrop.vercel.app

# Frontend
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
```
