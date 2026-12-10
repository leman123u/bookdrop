---
paths:
  - "frontend/**"
---

# Frontend standards (Next.js 16, React 19, Tailwind v4)

These load whenever a file under `frontend/` is opened.

## Versions matter

Next.js 16, React 19, Tailwind v4 and Zod 4 all changed APIs from the versions most examples use. Before using a routing, caching, metadata, or server feature, read the matching guide in `frontend/node_modules/next/dist/docs/`. Do not write these from memory.

## Structure

| What | Where | Rule |
|---|---|---|
| Pages and layouts | `app/(app)/`, `app/(auth)/` | Route groups: `(app)` needs a session, `(auth)` is login and signup |
| Feature components | `components/` | One component per file, PascalCase file name |
| shadcn primitives | `components/ui/` | Generated. Never edit. Add with `npx shadcn@latest add <name>` |
| Server data | `hooks/use<Resource>.ts` | React Query. One file per resource |
| API calls | `lib/api.ts` | The only place that calls `fetch` |
| Types and validation | `lib/schemas/<resource>.ts` | Zod schema plus the inferred type |

## Data fetching

- Components never call `fetch` or `api` directly. They use a hook from `hooks/`.
- Query keys are arrays that start with the resource name: `['shelves']`, `['books', id]`.
- Mutations invalidate the affected query keys in `onSuccess` and show a `sonner` toast. Errors show `err.message` from `ApiError`, following `hooks/useShelf.ts`.
- API paths are `/api/v1/...` and match the backend route exactly.

## Types

- No `any`, no `as` casts to silence an error, no `// @ts-ignore`.
- Every request and response shape has a Zod schema in `lib/schemas/` that mirrors the backend Pydantic schema field for field (snake_case field names, as the API sends them). When the backend schema changes, the Zod schema changes in the same piece of work.
- Export the type with `z.infer`. Do not hand-write a duplicate interface.

## Components

- Default to Server Components. Add `'use client'` only for state, effects, event handlers, or React Query hooks.
- Every data-driven view handles four states: loading (`Skeleton`), empty (a friendly message and a next step), error (a message and a way to retry), and success.
- Forms validate with the Zod schema and show the error next to the field.
- Buttons that start a request are disabled and show progress while it is pending.

## Styling

- Tailwind utility classes with the design tokens from `app/globals.css`. Use `bg-background`, `text-foreground`, `text-muted-foreground`, `bg-primary`, `border-border` and so on. No hex colours and no arbitrary values like `text-[#8B5E3C]` in components.
- Headings use Lora, body text uses Inter, as configured in `app/layout.tsx`.
- The full spec is `docs/ui/design-system.md`. Follow its component specs for cards, buttons and badges.
- Mobile first. Check 375px wide, then desktop.
- Merge class names with `cn()` from `lib/utils.ts`.

## Accessibility

- Real elements: `button` for actions, `a` or `Link` for navigation, one `h1` per page.
- Every input has a label. Every image has `alt`. Icon-only buttons have `aria-label`.
- Everything works with the keyboard and shows a visible focus ring.

## Auth

- The token helpers are in `lib/token.ts`. Today the token is kept in `localStorage` and a readable cookie, which is weaker than the httpOnly cookie the project plan calls for. Do not spread token handling into other files. Go through `lib/token.ts` and `hooks/useAuth.ts` only.
- Never put secrets in `NEXT_PUBLIC_*` variables. Those are shipped to the browser.

## Checks

From `frontend/`: `node node_modules/typescript/bin/tsc --noEmit` and `npm run lint`. Both must pass before the work is called done.
