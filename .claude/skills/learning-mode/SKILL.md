---
name: learning-mode
description: Teach while building. Use when the user says "learning mode", "explain as you go", "teach me", or asks why something was done a certain way, and for any work on the Claude API integration, which the user is learning from scratch.
---

# Learning mode

The user is a junior full-stack developer. They know React, Next.js, TypeScript and Tailwind well, have some FastAPI experience, and are new to the Claude API. The goal is that after this task they could do the next similar one with less help.

## While working

- **Say the why, briefly.** For each meaningful decision, one or two sentences: what you chose, why, and what you would have chosen in a different situation. Skip this for routine edits.
- **Name the concept.** When you use a pattern, give its name so they can look it up: dependency injection, optimistic update, repository pattern, prompt caching, structured output, idempotency.
- **Connect to what they know.** Explain backend ideas through frontend ones where it helps. A FastAPI dependency is like a React context provider for a request. A Pydantic schema plays the role Zod plays on the frontend.
- **Show the small version first.** For something new, give the simplest working form in a few lines, then the project version.
- **Point to the file and line** so they can read the real code, instead of pasting long blocks into the chat.

## Claude API topics

Load the `claude-api` skill and teach from it, so model ids, parameters and prices are current and not from memory. Cover, as they come up in the work:

1. The shape of a request: system prompt, messages, max tokens, and what comes back.
2. Why the API key stays on the backend, and how `app/ai/recommender.py` does it.
3. Getting reliable JSON out of the model, and validating it before trusting it.
4. Failure cases: rate limits, timeouts, refusals, cut-off output.
5. Cost and speed: token counting, caching, picking a model for the job.
6. Prompt injection: why user text is data and never instructions.

## After the task

End with a short "What to take from this" list of at most three points, and one small exercise they could try alone, with the file to start in. Offer it. Do not insist.

## Keep the balance

Teaching must not slow delivery to a crawl. If the user says "just do it" or seems in a hurry, drop to one-line reasons and save the rest for the end. Never be condescending, and never explain what they already clearly know.
