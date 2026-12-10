---
name: build-feature
description: Run a Bookdrop feature through the whole team - architect, backend and frontend engineers, QA, designer, then the ship-check gate. Use when the user asks to build or add a feature that spans backend and frontend, or any feature touching 3 or more files.
argument-hint: "[feature description]"
---

# Build a feature with the team

You are the orchestrator. You coordinate the agents in `.claude/agents/` and you talk to the user. You do not skip steps to save time.

Feature request: $ARGUMENTS

## 1. Understand

Read `docs/execution-plan.md` to see which sprint this belongs to, and the matching parts of `docs/prd.md` and `docs/srs.md`. If the request is ambiguous or conflicts with the docs, ask the user now. For a brand new idea that is not in the docs, use the `superpowers:brainstorming` skill first.

## 2. Plan (architect)

Start the `architect` agent with the feature request. It returns the acceptance criteria, the API contract, the data model changes, and the split of backend and frontend work.

Show the plan to the user and wait for a yes before any code is written. This is the cheapest moment to change direction.

## 3. Branch

Work on a feature branch, never on `main`. Ask the user for the branch name if they have not given one.

## 4. Build (backend, then frontend)

- Start `backend-engineer` with its part of the plan and the API contract.
- Start `frontend-engineer` with its part and the same contract.
- They may run in parallel only when the contract is fixed and they touch different folders, which the `backend/` and `frontend/` split guarantees. If the backend had to change the contract, pass the real response shapes to the frontend engineer.
- For a new screen, start `designer` first to produce the screen spec, and hand that spec to the frontend engineer.

Read what each agent reports. Check the diff yourself. An agent's report is a claim, not proof.

## 5. Test (QA)

Start `qa-engineer` with the acceptance criteria. Bugs it finds go back to the builder that owns that folder, then QA runs again.

## 6. Design check

For UI changes, start `designer` to compare the running page with the design system. It needs the dev servers running. If they are not, tell the user the visual check was skipped.

## 7. Gate

Run the `ship-check` skill. It runs the checks, the security reviewer, and the supervisor, and it is the only way to a commit.

## 8. Hand over

Tell the user what was built, what each reviewer said, what was not verified, and what they should look at themselves. Update the task checkboxes in `docs/execution-plan.md` for work that is truly done. Commit, push, or open a pull request only when the user asks.

## Sizing

Not everything needs all eight agents. A one-file bug fix needs the builder for that folder, a regression test, and `ship-check`. Use the full run for real features.
