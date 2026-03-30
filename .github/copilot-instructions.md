# CodeGuardian — Copilot Instructions

> Read `project.md` and `CLAUDE.md` before making substantial changes.

---

## Project Context

**CodeGuardian** is a multi-agent code review and security analysis platform.

- Backend: FastAPI + SQLAlchemy async (Python)
- Frontend: React 18 + Vite + CSS custom properties — **no Tailwind, no shadcn**
- Design system: **"Deep Space Professional"** — `bg: #070B14`, `accent: #6366F1`
- Dark-only UI; no theme toggle.

---

## UI & Animation Policy

### Design system
- Use CSS variables from `frontend/src/App.css` for all colors, spacing, and radii.
- No one-off inline color values — token-driven only.
- All views must maintain visual parity at desktop, tablet, and mobile widths.

### Animation — framer-motion (required)

`framer-motion ^12.38.0` is installed. All React UI transitions and animations must use it.

**Rules:**

1. **Use framer-motion** for enter/exit transitions, layout shifts, and state-driven animations. Do not use raw CSS `transition` for interactive motion.
2. **Reduced-motion first** — wrap animated subtrees in `<MotionConfig reducedMotion="user">` or gate with `useReducedMotion()`. Never animate when the user has opted out.
3. **Shared variants** — define reusable `variants` in `frontend/src/lib/motionVariants.js` (e.g. `fadeIn`, `slideUp`, `staggerContainer`). Do not write one-off inline variant objects.
4. **Purposeful motion only** — animations must communicate state change, hierarchy, or feedback. No purely decorative animations.
5. **Duration discipline**:
   - Enter: ≤ 300 ms
   - Exit: ≤ 200 ms
   - Stagger children: ≤ 50 ms apart
   - `spring` for interactive elements; `tween` (ease-out) for page-level transitions.
6. **`<AnimatePresence>`** — required for any conditionally-rendered element that should animate out.

---

## General Coding Rules

- Minimal, targeted changes — no broad rewrites or speculative refactors.
- No added docstrings, comments, or type annotations on code you didn't change.
- No backwards-compatibility shims; delete unused code outright.
- Validate only at system boundaries (user input, external APIs).
- Keep `project.md` Mermaid diagrams in sync with runtime behavior when architecture changes.
