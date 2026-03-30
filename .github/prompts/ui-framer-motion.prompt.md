---
name: ui-framer-motion
description: >
  Standard prompt for any CodeGuardian UI task that adds or modifies animations,
  transitions, or motion using framer-motion. Enforces the project design system,
  reduced-motion accessibility, shared variant conventions, and verification discipline.
mode: agent
---

Read `project.md` and `CLAUDE.md` before making any changes, then follow these rules exactly.

## Context

You are working on **CodeGuardian** — a React + Vite frontend with the "Deep Space Professional" design system (`bg: #070B14`, `accent: #6366F1`, CSS vars in `App.css`). Dark-only. No Tailwind, no shadcn.

`framer-motion ^12.38.0` is the project animation library.

## Required workflow

1. Run `claude-mem:mem-search` for prior work on this UI area.
2. Run `ui-ux-pro-max:ui-ux-pro-max` to establish design intent before touching code.
3. Make minimal, targeted edits only — do not touch unrelated files.
4. Run `superpowers:verification-before-completion` before claiming done.

## Animation rules (non-negotiable)

- **Use framer-motion** for all React transitions and state-driven motion. No raw CSS `transition` for interactive elements.
- **Reduced-motion first** — use `<MotionConfig reducedMotion="user">` on the animated subtree, or gate with `useReducedMotion()`. Never animate when the user has opted out.
- **Shared variants** — add or reuse variants from `frontend/src/lib/motionVariants.js`. Do not write one-off inline variant objects in component files.
- **Duration discipline**:
  - Enter ≤ 300 ms · Exit ≤ 200 ms · Stagger ≤ 50 ms
  - `spring` for interactive elements; `tween` (ease-out) for page-level transitions
- **`<AnimatePresence>`** — required around any element that conditionally mounts/unmounts and should animate out.
- **Purposeful motion only** — every animation must serve a UX purpose (communicate state change, hierarchy, or feedback). No decorative-only motion.

## Quality constraints

- Token-driven styling only — no one-off inline color values.
- Preserve responsive behavior at desktop / tablet / mobile.
- Do not modify unrelated components, CSS, or backend files.
- Loading/running indicators animate only in running states.
- Respect `prefers-reduced-motion` — this is an accessibility requirement, not optional.

## Verification checklist

Before marking work complete:
- [ ] `npm run lint` passes in `frontend/`
- [ ] `npm run build` succeeds in `frontend/`
- [ ] Visually confirmed animations work in running state
- [ ] Confirmed animations are suppressed when `prefers-reduced-motion: reduce` is set
- [ ] No new inline color values introduced
- [ ] Shared variants in `motionVariants.js` used (not duplicated inline)
