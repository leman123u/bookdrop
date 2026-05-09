# Bookdrop — Product Requirements Document

**Version:** 1.0  
**Status:** Draft  
**Last updated:** 2026-05-09

---

## 1. Executive Summary

Bookdrop is a web app that helps people discover books they'll actually love. Users build shelves of books they've read, rate them, and write short reviews. A dedicated AI-powered Discover page uses Claude to generate personalized recommendations with plain-language explanations — telling the user *why* each book was suggested for them specifically.

The core differentiator is the explanation. Every recommendation comes with a 1–2 sentence "why this for you" written by Claude, something no algorithmic engine can match.

---

## 2. Problem Statement

Reading discovery is broken:
- Goodreads recommendations feel like Amazon ads — popularity-driven, not taste-driven
- Algorithmic engines can't explain their suggestions, so users don't trust them
- Good readers who've "exhausted" a genre have no reliable way to discover books that cross genre lines intelligently
- Casual readers face decision fatigue and give up before picking anything

**The opportunity:** LLMs can reason about taste, not just pattern-match on genre or sales rank. A small amount of shelf data (3–10 rated books) is enough for Claude to make genuinely thoughtful recommendations.

---

## 3. User Personas

### Persona 1: The Lapsed Reader — "Amara"
- **Profile:** 32, used to read voraciously in her 20s, hasn't finished a book in 2 years
- **Behavior:** Browses Amazon, reads first chapters, abandons; follows book accounts on Instagram but never acts
- **Pain:** Too many choices, no trusted signal, low commitment energy
- **Need:** One confident recommendation she can start tonight, with a reason she trusts
- **Success:** She finishes a book and comes back to log it

### Persona 2: The Voracious Reader — "Marcus"
- **Profile:** 44, reads 40+ books/year, active Goodreads user
- **Behavior:** Reads widely across literary fiction, sci-fi, narrative nonfiction; frustrated that Goodreads keeps suggesting the same 20 authors
- **Pain:** Discovery plateau — algorithm doesn't know the difference between books he loved and books he merely finished
- **Need:** Cross-genre discovery, nuanced taste modeling, recs that surprise him in a good way
- **Success:** He discovers a book he wouldn't have found himself and rates it 5 stars

### Persona 3: The Gifter — "Sofia"
- **Profile:** 28, wants to buy a book for her father but doesn't read herself
- **Behavior:** Asks friends, Googles "best books for men who like history"
- **Pain:** Generic lists, no personalization, risk of buying something he already read
- **Need:** Input what her dad likes, get a confident specific recommendation
- **Success:** She buys the book, he loves it

---

## 4. Feature Matrix

### MVP (v1.0)

| Feature | Description | Priority |
|---------|-------------|----------|
| Email/password auth | Signup, login, logout | P0 |
| User profile | Display name, bio, avatar | P0 |
| Book search | Search via Open Library API | P0 |
| Add book to shelf | Shelves: Read / Currently Reading / Want to Read | P0 |
| Star ratings (1–5) | On any book in Read shelf | P0 |
| Short reviews | Optional text, max 500 chars | P1 |
| Discover page | AI-generated recs with explanation | P0 |
| Mood/context prompt | Optional free-text input before requesting recs | P1 |
| Recommendation history | Save past rec sessions for reference | P1 |

### V2 (post-launch)

| Feature | Notes |
|---------|-------|
| Friends / social feed | Follow other users, see their reading activity |
| Book clubs | Shared reading lists with discussion |
| Reading goals | Annual challenge, streak tracking |
| Goodreads import | CSV shelf import |
| PWA / mobile | Progressive web app offline support |

---

## 5. User Stories

### Auth
- As a new user, I can sign up with email and password so that I have a personal account
- As a returning user, I can log in and see my shelves exactly as I left them

### Shelf Management
- As a user, I can search for a book by title or author and get results from Open Library
- As a user, I can add a book to one of three shelves: Read, Currently Reading, Want to Read
- As a user, I can move a book between shelves (e.g., Currently Reading → Read)
- As a user, I can rate a book 1–5 stars once it's on my Read shelf
- As a user, I can write an optional short review (max 500 chars) for any book I've rated

### Discovery
- As a user, I can navigate to the Discover page to request AI recommendations
- As a user, I can optionally type a mood/context prompt before requesting recs (e.g., "I want something funny and under 300 pages")
- As a user, I receive 3–5 book recommendations from Claude, each with a 1–2 sentence explanation
- As a user, I can add a recommended book directly to my Want to Read shelf from the results
- As a user, I can view past recommendation sessions I've received

---

## 6. Success Metrics

| Metric | Target (3 months post-launch) | How to Measure |
|--------|-------------------------------|----------------|
| Registered users | 500 | Auth DB |
| Users with 3+ rated books | 40% of registered | Analytics query |
| Discover page visits per user/week | ≥ 1 | Analytics |
| Rec → shelf conversion rate | ≥ 25% (rec added to shelf) | Event tracking |
| 30-day retention | ≥ 30% | Analytics |

---

## 7. Out of Scope (MVP)

- Social features (following, activity feed, comments)
- Physical book tracking (loans, location, ownership)
- Book marketplace or purchasing
- Mobile native app
- Publisher or author partnerships
- AI-generated book summaries (copyright risk)
- Any form of sponsored or promoted recommendations

---

## 8. Constraints & Assumptions

- **Claude API costs:** Recommendations are the most expensive operation. Assume ~$0.002–0.005 per recommendation request at launch volume. Rate limit: max 5 rec requests per user per day in MVP.
- **Book metadata:** Open Library API is the sole source. If a book isn't in Open Library, it can't be added. This is acceptable for MVP.
- **Auth:** Email/password only for MVP. OAuth (Google) is a V2 consideration.
- **Minimum data for recs:** Claude needs at least 3 rated books on the Read shelf to generate meaningful recommendations. Show a prompt to add more books if the user has fewer.
- **No real-time:** Recommendation requests are not instant — Claude API calls may take 3–8 seconds. Show a loading state; do not time out the request.

---

## 9. Open Questions

- [ ] Should we cache recommendation results, or always re-generate on each visit to Discover page?
- [ ] What happens when the same book appears in both the user's shelf and the recommendation? (Filter it out, or show it as "you already have this"?)
- [ ] Do we store book data in our DB after first fetch from Open Library, or fetch fresh each time?
