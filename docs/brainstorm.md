# Bookdrop — Brainstorm

## The Core Idea

Bookdrop is a book discovery app where Claude AI acts as a personal reading advisor — not a chatbot, but a recommendation engine that understands your reading history, taste patterns, and current mood to surface books you'll actually want to read next.

## The Problem We're Solving

Goodreads has tens of millions of books but its recommendation engine is weak:
- Recommends books you already know (bestsellers / popular in your genre)
- Doesn't understand taste nuance (you liked *The Road* but not because it's post-apocalyptic — because of the prose style)
- No context awareness (recommendations don't shift based on what you're in the mood for)
- No explanation for why a book was recommended

**User pain points:**
1. Decision fatigue — too many choices, no trusted filter
2. Genre tunnel vision — hard to discover books that cross genre lines
3. "I've read everything good in this genre" feeling
4. Goodreads recs feel like Amazon ads, not real suggestions

## What Makes Bookdrop Different

Claude acts as the recommendation layer. It receives:
- A user's shelf data (read, reading, want-to-read)
- Their ratings + short reviews
- An optional mood/context prompt ("I want something short and funny", "I need a book I can't put down")

Claude outputs:
- 3–5 ranked book recommendations
- A 1–2 sentence explanation for each (why *this* book for *this* person)
- Confidence level (high match / interesting stretch / wild card)

This is something algorithmic engines can't do — the explanation is half the value.

## User Personas (Draft — to be refined in PRD)

**Persona 1: The Lapsed Reader**
- Used to read a lot, hasn't in years
- Intimidated by choice
- Needs: a trusted, low-friction way to find one next book

**Persona 2: The Voracious Reader**
- Reads 30–50 books/year
- Frustrated that Goodreads keeps suggesting the same authors
- Needs: cross-genre discovery, intelligent taste modeling

**Persona 3: The Gifter**
- Buying a book for someone else
- Knows what that person likes but doesn't read themselves
- Needs: input someone else's profile, get a confident recommendation

## MVP Feature Set

| Feature | In MVP? | Notes |
|---------|---------|-------|
| User signup/login | Yes | Email + password, JWT |
| User profile | Yes | Display name, bio |
| Shelves (read / reading / want-to-read) | Yes | Core data for AI |
| Add book to shelf | Yes | Search via Open Library API |
| Star ratings (1–5) | Yes | Input signal for Claude |
| Short reviews (optional) | Yes | Additional signal for Claude |
| AI recommendations | Yes | Core differentiator |
| Recommendation explanation | Yes | "Why this book" copy from Claude |
| Social feed / friends | No | V2 |
| Book clubs | No | V2 |
| Physical book tracking | No | Out of scope |
| Mobile app | No | Web first; PWA possible later |

## Questions to Resolve Before PRD

- [ ] Book metadata source: **Open Library API** (free, no key needed) vs **Google Books API** (richer data, key needed)?
- [ ] Do we store book data locally after first fetch, or always fetch from external API?
- [ ] How much shelf history does Claude need for a good rec? (Minimum: 3 rated books?)
- [ ] Should the mood/context prompt be required or optional?
- [ ] Do we show recommendations as a dedicated page or inline on the shelf?
- [ ] Rate limiting: how do we handle Claude API costs as user volume grows?

## Parking Lot (V2 / Future Ideas)

- Follow friends and see their shelves
- Book clubs with shared reading lists
- "Reading challenge" annual goals
- Publisher / author partnership (sponsored drops)
- Export shelf to CSV / Goodreads import
- Push notifications ("your friend just finished the book you recommended")
- Mobile app (React Native or PWA)
- Audiobook integration (Audible / Libro.fm)
