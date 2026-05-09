# Bookdrop — UX User Flows

**Purpose:** Define all core user journeys before any frontend code is written. Every screen should trace back to a step in one of these flows.

---

## Flow 1: Onboarding (New User)

```
[Landing page]
  → Click "Get started" or "Sign up"
[/register page]
  → Enter email, password, display name
  → Submit → API POST /auth/register
  → Success → auto-login → redirect to /shelves
[/shelves — empty state]
  → Show "Your shelf is empty" message
  → CTA: "Search for your first book →"
  → Click → focus opens search bar
```

**Empty state copy:**  
"Start by adding a few books you've read. Once you have 3 or more, Claude can start recommending what to read next."

---

## Flow 2: Add a Book to Shelf

```
[Any page]
  → Click search bar in nav (or header CTA)
[Search overlay / inline results]
  → Type title or author name (debounced, 300ms)
  → Results appear: cover, title, author, year
  → Click a result
[Book detail modal or inline card]
  → See: cover, title, author, description, genres, page count
  → Choose shelf: "Read" | "Currently Reading" | "Want to Read"
  → If "Read": optionally add rating (1–5 stars) inline
  → Click "Add to shelf"
  → API POST /shelves → success toast
  → Modal closes, book appears on shelf
```

**Edge cases:**
- Book already on a shelf → show "Move to [other shelf]" instead
- No cover image → show placeholder with book icon

---

## Flow 3: Rate and Review a Book

```
[/shelves → Read tab]
  → Hover/tap a book card
  → Click star rating (1–5)
  → Inline rating saves: API POST /reviews
  → Optional: click "Add review" link below stars
[Review form (inline expand or modal)]
  → Textarea: max 500 chars, character counter
  → Submit → API PATCH /reviews/{id}
  → Success: review text appears under stars
```

**Constraint:** Rating and review only available for books on the Read shelf.

---

## Flow 4: Get AI Recommendations (Core Flow)

```
[Nav → "Discover" link]
[/discover page]

  CASE A: User has < 3 rated books
    → Show "Almost there" state
    → Copy: "Add ratings to 3 or more books you've read for Claude to get to know your taste."
    → Button: "Go to my shelves →"

  CASE B: Active session exists (< 24h old)
    → Show existing rec cards immediately (no API call)
    → Show "Generated X hours ago" timestamp
    → Button: "Refresh recommendations" (triggers new session, costs 1 daily use)

  CASE C: No active session
    → Show mood prompt input (optional)
    → Placeholder: "e.g. 'I want something short and funny' or leave blank"
    → Button: "Get recommendations from Claude"
    → Click → API POST /recommendations/sessions
    → Loading state: spinner + "Claude is reading your shelf..."
    → Results appear: 3–5 recommendation cards

[Recommendation card]
  → Book title + author
  → Confidence badge: "High match" | "Interesting stretch" | "Wild card"
  → Explanation text (1–2 sentences from Claude)
  → Button: "Add to Want to Read"

  CASE D: Daily limit hit (5/day)
    → Show: "You've used all 5 recommendations today. Come back tomorrow!"
```

---

## Flow 5: Move / Remove a Book from Shelf

```
[/shelves → any tab]
  → Click "..." menu on a book card
  → Options:
      - Move to [other shelves]
      - Remove from shelf
  → Move: API PATCH /shelves/{id} → book moves to new shelf tab
  → Remove: confirmation dialog → API DELETE /shelves/{id} → book disappears
```

---

## Information Architecture

```
/                     → Landing page (unauthenticated) or redirect to /shelves if logged in
/login                → Login form
/register             → Sign up form
/shelves              → Main shelf page (tabs: Read | Currently Reading | Want to Read)
/discover             → AI recommendations page
/profile              → User profile (display name, bio, avatar, reading stats)
/profile/edit         → Edit profile form
```

Navigation (authenticated):
```
[Logo] | Shelves | Discover | [Search bar] | [Avatar → Profile / Logout]
```

---

## Component Inventory

Components to build before Sprint 4:

| Component | Used in |
|-----------|---------|
| `BookCard` | Shelves, search results, rec cards |
| `StarRating` | Shelves (Read tab), book detail |
| `ShelfBadge` | BookCard, search result |
| `ConfidenceBadge` | Recommendation card |
| `SearchBar` | Nav, empty state |
| `SearchResultsDropdown` | Nav search |
| `ReviewForm` | Shelves (Read tab) |
| `RecommendationCard` | Discover page |
| `MoodPromptInput` | Discover page |
| `LoadingSpinner` | Discover page, any async |
| `EmptyState` | Shelves (per tab), Discover |
| `ConfirmDialog` | Remove from shelf |
| `Toast` | All success/error feedback |
