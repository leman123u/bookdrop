---
name: ship-check
description: The Bookdrop review gate. Run before committing code, before opening a pull request, and before telling the user a feature is finished. Runs the automated checks, then the independent security-reviewer and supervisor agents, and records the approval that the commit hook requires.
---

# Ship check

This is the only route to a code commit in this project. The `commit-guard` hook refuses `git commit` for code changes until step 5 has been done for the exact current set of changes.

## Steps

1. **Scope.** Run `git status --short` and `git diff HEAD --stat`. Write down, in two or three sentences, what the change is meant to do and its acceptance criteria. If you cannot state them, ask the user before going further.

2. **Automated checks.** Run the ones that match what changed, and read the output.
   - Frontend changed, from `frontend/`: `node node_modules/typescript/bin/tsc --noEmit`, then `npm run lint`
   - Backend changed, from `backend/`: `DATABASE_URL=postgresql+psycopg_async://bookdrop:bookdrop@localhost:5433/bookdrop_test .venv/Scripts/python -m pytest tests/ -q`
   - If the test database is not running, ask the user to start it with `docker compose up -d`. Do not skip backend tests silently.
   Fix failures before moving on. Reviewers should not spend time on code that does not pass.

3. **Security review.** If the change touches auth, tokens, Firebase, endpoints, user data, Claude API prompts, config, or dependencies, start the `security-reviewer` agent. Give it the requirements and the list of changed files. Do not give it your explanation of why the code is safe.

4. **Supervisor review.** Start the `supervisor` agent with exactly this and nothing more:
   - the requirements and acceptance criteria from step 1
   - the instruction to review the uncommitted changes against `HEAD`
   - the security verdict, if there was one
   Do not include your reasoning, your summary of the implementation, or reassurance that it works. The supervisor must form its own view.

5. **Act on the verdict.**
   - `CHANGES REQUIRED` or `SECURITY VERDICT: FAIL`: fix every blocking finding, then go back to step 2. A new review is required, because the approval is tied to the exact change set.
   - `BLOCKED`: give the supervisor what it asked for, or ask the user.
   - `APPROVED`: run `node .claude/hooks/review-pass.mjs` from the project root. Change no files after this, or the approval is void.
   Never run `review-pass.mjs` without an `APPROVED` verdict from the supervisor in this session. Never argue the supervisor out of a finding. If you believe a finding is wrong, show the user both views and let them decide.

6. **Report to the user.** Give the verdicts, the checks that ran with their real results, what was fixed along the way, and anything listed under "Not verified". Then ask whether to commit. Do not commit or push unless the user says so.

## What this does not replace

- The user reading the diff for anything touching auth, payments, or data deletion.
- CI on GitHub, which is the final authority.
- `/code-review` for a deeper pass on large changes.
