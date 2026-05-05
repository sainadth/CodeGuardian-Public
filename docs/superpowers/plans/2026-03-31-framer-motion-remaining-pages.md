# Framer Motion — Remaining Pages Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Apply the project's shared Framer Motion motion system (motionVariants.js) to all remaining un-animated pages so every route in the app uses consistent page transitions, stagger reveals, and AnimatePresence-gated conditional UI.

**Architecture:** All five target pages import from `frontend/src/lib/motionVariants.js` (PAGE_TRANSITION, FADE_IN, SLIDE_UP, STAGGER_CONTAINER, STAGGER_ITEM, CARD_TAP). App.jsx already has MotionConfig + AnimatePresence wired at the route level, so each page only needs its root element changed to `motion.div` with PAGE_TRANSITION to participate in page transitions.

**Tech Stack:** React 18, Vite, framer-motion ^12.38.0, shared motionVariants.js

---

## Motion Spec

| Token | Value | Use |
|---|---|---|
| PAGE_TRANSITION | opacity+y, enter 250ms, exit 160ms | Root div of every page |
| SLIDE_UP | opacity+y20, enter 280ms, exit 180ms | Single cards, panels, auth card |
| FADE_IN | opacity, enter 250ms, exit 150ms | Tab crossfade, error alerts, empty states |
| STAGGER_CONTAINER | staggerChildren 45ms | Lists (jobs, repos) |
| STAGGER_ITEM | opacity+y16, enter 280ms | Each card in a staggered list |
| CARD_TAP | scale 0.97, spring 400/20 | Interactive card press |
| exit inline | opacity+x-20, 180ms | Item removal (delete animation) |

Reduced-motion: handled globally by `<MotionConfig reducedMotion="user">` in App.jsx — no per-file guards needed.

---

## Files

| File | Change type | Key additions |
|---|---|---|
| `frontend/src/pages/AnalyzePage.jsx` | Modify | PAGE_TRANSITION root, AnimatePresence tab crossfade, AnimatePresence error alert |
| `frontend/src/pages/JobsPage.jsx` | Modify | PAGE_TRANSITION root, STAGGER_CONTAINER list, AnimatePresence+layout delete, SLIDE_UP empty/anon states |
| `frontend/src/pages/WatchlistPage.jsx` | Modify | PAGE_TRANSITION root, STAGGER_CONTAINER list, AnimatePresence+layout delete, FADE_IN loading, SLIDE_UP empty |
| `frontend/src/pages/LoginPage.jsx` | Modify | PAGE_TRANSITION root, SLIDE_UP auth card, AnimatePresence error |
| `frontend/src/pages/RegisterPage.jsx` | Modify | Same pattern as LoginPage |

---

## Task 1: AnalyzePage.jsx

**Files:** Modify `frontend/src/pages/AnalyzePage.jsx`

- [ ] Add `import { motion, AnimatePresence } from 'framer-motion'`
- [ ] Add `import { PAGE_TRANSITION, SLIDE_UP, FADE_IN } from '../lib/motionVariants'`
- [ ] Change root `<div className="analyze-page">` → `<motion.div ... variants={PAGE_TRANSITION} initial="initial" animate="animate" exit="exit">`
- [ ] Wrap anonymous-user alert in `<AnimatePresence>` with `motion.div` keyed by `!!user`
- [ ] Wrap main card in `<motion.div variants={SLIDE_UP} initial="initial" animate="animate">`
- [ ] Wrap error alert in `<AnimatePresence>` with `motion.div` keyed by `error`
- [ ] Replace `{activeTab === 'github' && <form>}` + `{activeTab === 'upload' && <form>}` with `<AnimatePresence mode="wait"><motion.form key={activeTab} variants={FADE_IN} ...>`
- [ ] Close all changed elements correctly
- [ ] Run `npm run build` from frontend — expect exit 0

---

## Task 2: JobsPage.jsx

**Files:** Modify `frontend/src/pages/JobsPage.jsx`

- [ ] Add motion + variant imports
- [ ] Change all three return-root divs (loading, anon, main) to `motion.div` with PAGE_TRANSITION
- [ ] Loading card: add `variants={FADE_IN} initial="initial" animate="animate"` to inner spinner card
- [ ] Anon card: add `variants={SLIDE_UP} initial="initial" animate="animate"` to inner card
- [ ] Empty state: add `variants={SLIDE_UP} initial="initial" animate="animate"` to empty card
- [ ] Jobs list: change `<div className="jobs-list">` → `<motion.div ... variants={STAGGER_CONTAINER} initial="initial" animate="animate">`
- [ ] Wrap jobs map in `<AnimatePresence>`
- [ ] Each job card: `<motion.div key={job.job_id} variants={STAGGER_ITEM} exit={{ opacity: 0, x: -20, transition: { duration: 0.18 } }} layout>`
- [ ] Run build — expect exit 0

---

## Task 3: WatchlistPage.jsx

**Files:** Modify `frontend/src/pages/WatchlistPage.jsx`

- [ ] Add motion + variant imports
- [ ] Change root `<div className="watchlist-page">` → `motion.div` with PAGE_TRANSITION
- [ ] Error alert: `<AnimatePresence>` + `motion.div` with SLIDE_UP, keyed by `!!error`
- [ ] Loading state div: add `variants={FADE_IN} initial="initial" animate="animate"`
- [ ] Empty state `div.empty-state.glass-card`: `motion.div` with SLIDE_UP
- [ ] Repo list: `<motion.div className="watchlist-list" variants={STAGGER_CONTAINER} initial="initial" animate="animate">`
- [ ] Wrap repos.map in `<AnimatePresence>`
- [ ] Each repo card: `motion.div` with `variants={STAGGER_ITEM}`, `exit={{ opacity: 0, x: -20, transition: { duration: 0.18 } }}`, `layout`
- [ ] Run build — expect exit 0

---

## Task 4: LoginPage.jsx

**Files:** Modify `frontend/src/pages/LoginPage.jsx`

- [ ] Add motion + variant imports
- [ ] Change root `<div className="auth-page">` → `motion.div` with PAGE_TRANSITION
- [ ] Auth card: add `variants={SLIDE_UP} initial="initial" animate="animate"` (keeps `className="auth-card card"`)
- [ ] Error block: wrap in `<AnimatePresence>` + `motion.div` keyed by `!!(error || oauthError)` with FADE_IN
- [ ] Run build — expect exit 0

---

## Task 5: RegisterPage.jsx

**Files:** Modify `frontend/src/pages/RegisterPage.jsx`

- [ ] Same pattern as LoginPage: PAGE_TRANSITION root, SLIDE_UP auth card, AnimatePresence error
- [ ] Run build — expect exit 0

---

## Verification

- [ ] `npm run build` from `frontend/` exits 0 with no new errors
- [ ] All 6 exported variants from motionVariants.js are used across pages (no new inline variants)
- [ ] Every page component root is a `motion.div` with PAGE_TRANSITION for route transitions
- [ ] Every conditionally rendered block uses AnimatePresence
- [ ] No `animate width/height` — only transform/opacity
