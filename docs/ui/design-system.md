# Bookdrop — UI Design System

**Visual direction:** Warm & literary — feels like a cozy independent bookshop or reading nook.  
**Base:** shadcn/ui components + Tailwind CSS. Customize via CSS variables in `globals.css`. Never edit shadcn files directly.

---

## Color Tokens

Define in `frontend/app/globals.css` as CSS variables.

```css
:root {
  /* Backgrounds */
  --background:          #FAF7F2;   /* warm cream — page background */
  --surface:             #FFFFFF;   /* card/modal background */
  --surface-muted:       #F3EDE4;   /* subtle panel, empty state bg */

  /* Brand */
  --primary:             #8B5E3C;   /* warm brown — primary buttons, links */
  --primary-hover:       #7A4F2F;   /* darker brown on hover */
  --primary-foreground:  #FFFFFF;   /* text on primary bg */

  /* Accent */
  --accent:              #C9913D;   /* amber — badges, highlights, star ratings */
  --accent-foreground:   #FFFFFF;

  /* Text */
  --foreground:          #2C1F0E;   /* dark brown — body text */
  --muted-foreground:    #6B5744;   /* secondary text, labels */
  --subtle-foreground:   #A08068;   /* placeholder, disabled */

  /* Borders */
  --border:              #E8DDD0;   /* subtle warm border */
  --border-strong:       #C8B8A0;   /* more visible border */

  /* Semantic */
  --success:             #4A7C59;   /* muted green */
  --success-bg:          #EEF5F0;
  --error:               #9B3A2C;   /* muted red */
  --error-bg:            #FDF0EE;

  /* Confidence badges */
  --badge-high-match:    #3D6B4A;   /* dark green */
  --badge-high-match-bg: #EBF5EE;
  --badge-stretch:       #7B5C20;   /* amber/brown */
  --badge-stretch-bg:    #FBF3E2;
  --badge-wildcard:      #5C3A7A;   /* purple */
  --badge-wildcard-bg:   #F3EDFB;

  /* shadcn/ui required tokens */
  --card:                var(--surface);
  --card-foreground:     var(--foreground);
  --popover:             var(--surface);
  --popover-foreground:  var(--foreground);
  --secondary:           #F3EDE4;
  --secondary-foreground:#2C1F0E;
  --muted:               var(--surface-muted);
  --destructive:         #9B3A2C;
  --destructive-foreground: #FFFFFF;
  --ring:                #C9913D;
  --radius:              0.5rem;
  --input:               var(--border);
}

/* Dark mode — keep warm but invert */
.dark {
  --background:          #1C140D;
  --surface:             #261A10;
  --surface-muted:       #3A2A1A;
  --foreground:          #F0E8DC;
  --muted-foreground:    #B8967A;
  --subtle-foreground:   #7A6050;
  --border:              #4A3020;
  --border-strong:       #6A5040;
  --primary:             #C9913D;
  --primary-hover:       #E0A84D;
  --primary-foreground:  #1C140D;
}
```

---

## Typography

```css
/* In globals.css */
@import url('https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,400;0,600;1,400&family=Inter:wght@400;500;600&display=swap');

:root {
  --font-serif: 'Lora', Georgia, serif;   /* headings, book titles */
  --font-sans:  'Inter', system-ui, sans-serif;  /* body, UI */
}
```

**Usage:**
- `font-sans` (Inter): body text, labels, buttons, navigation
- `font-serif` (Lora): page headings, book titles on detail view, editorial copy
- Italic Lora: book titles inline in body text, recommendation explanations

**Scale (Tailwind defaults):**
| Token | Size | Usage |
|-------|------|-------|
| `text-xs` | 12px | Labels, badges, metadata |
| `text-sm` | 14px | Secondary text, UI labels |
| `text-base` | 16px | Body text |
| `text-lg` | 18px | Sub-headings |
| `text-xl` | 20px | Section headings |
| `text-2xl` | 24px | Page headings |
| `text-3xl` | 30px | Hero headings |

---

## Spacing Scale

Use Tailwind's default 4px base scale. Key breakpoints:
- Component internal padding: `p-4` (16px) or `p-6` (24px)
- Card gap in grid: `gap-4` or `gap-6`
- Page horizontal padding: `px-4 md:px-8 lg:px-12`
- Section vertical spacing: `py-8 md:py-12`

---

## Component Specifications

### BookCard
```
┌─────────────────────────────┐
│  [Cover Image]              │
│  48px × 72px, rounded-sm    │
│  fallback: book icon on     │
│  surface-muted bg           │
├─────────────────────────────┤
│  Book Title (font-serif,    │
│  text-sm font-semibold)     │
│  Author (text-xs muted)     │
│  ★★★★☆ (if rated)          │
│  [Shelf badge]              │
└─────────────────────────────┘
```

### RecommendationCard
```
┌─────────────────────────────────────────┐
│  [Cover]  Title (font-serif, text-base) │
│           Author (text-sm muted)        │
│           [High match ●] badge          │
├─────────────────────────────────────────┤
│  "Explanation text from Claude in       │
│   italic Lora at text-sm..."            │
├─────────────────────────────────────────┤
│  [+ Add to Want to Read]  (text-sm btn) │
└─────────────────────────────────────────┘
```

### ConfidenceBadge
```
High match    → green bg, dark green text
Interesting stretch → amber bg, brown text
Wild card     → purple bg, purple text
```

### StarRating
- 5 star icons (filled = amber `--accent`, empty = `--border`)
- Clickable when on Read shelf
- Display-only otherwise

### EmptyState
```
┌────────────────────────────────┐
│          [Icon: open book]     │
│   "Your shelf is empty"        │
│   Secondary text explaining    │
│   what to do next              │
│   [CTA Button]                 │
└────────────────────────────────┘
```
Background: `--surface-muted`, rounded-lg, p-12, centered

---

## shadcn/ui Component Config

Run once to initialize:
```bash
npx shadcn@latest init
# Style: Default
# Base color: Stone (closest to warm palette — then override with CSS vars)
# CSS variables: Yes
```

Components to install:
```bash
npx shadcn@latest add button card badge input textarea dialog toast avatar skeleton tabs
```

**Override rule:** All color customization goes in `globals.css` CSS variables only. Never edit files in `components/ui/` — shadcn may regenerate them.

---

## Layout Grid

Desktop (`lg:`): 12-column grid  
Tablet (`md:`): 8-column grid  
Mobile: 4-column grid (single column for shelves)

**Shelf page layout:**
- Desktop: 3 tabs visible side by side, books in a 4-column card grid
- Mobile: tabs stack, books in 2-column grid

**Nav height:** 64px fixed  
**Max content width:** `max-w-6xl` centered

---

## Motion & Interaction

- Hover on interactive cards: `transition-shadow duration-150` + subtle lift
- Button press: scale-95 briefly
- Toast notifications: slide in from top-right
- Loading skeleton: `animate-pulse` with `--surface-muted` background
- Page transitions: none for MVP (add fade in V2)

---

## Accessibility Checklist

Before each sprint ships frontend:
- [ ] All interactive elements reachable by keyboard
- [ ] Color contrast: minimum 4.5:1 for body text (WCAG AA)
- [ ] Star rating has `aria-label="Rate this book X out of 5 stars"`
- [ ] Images have `alt` text (book title as alt for covers)
- [ ] Focus ring visible on all interactive elements (use `--ring` token)
- [ ] Modals trap focus and restore on close
