# CodeGuardian — Skills & Plugin Guide

Reference for Claude Code skill usage in this project.

---

## Installed Plugins

| Plugin | Source | Purpose |
|--------|--------|---------|
| `superpowers` | claude-plugins-official | Planning, TDD, debugging, code review workflows |
| `claude-mem` | claude-mem marketplace | Cross-session memory search, implementation plans |
| `ui-ux-pro-max` | ui-ux-pro-max-skill marketplace | UI/UX design, component review, styling |

---

## When to Use Each Skill

### Planning & Architecture

| Situation | Skill |
|-----------|-------|
| Small/medium change or feature | `superpowers:brainstorming` → `superpowers:writing-plans` → implement |
| Large feature (new agent, new page, auth) | `superpowers:brainstorming` → `claude-mem:make-plan` → `claude-mem:do` |
| Major frontend page or flow | `superpowers:brainstorming` → `ui-ux-pro-max:ui-ux-pro-max` → `superpowers:writing-plans` |
| 2+ independent tasks at once | `superpowers:dispatching-parallel-agents` |

### Development

| Situation | Skill |
|-----------|-------|
| Any new feature or bugfix | `superpowers:test-driven-development` first |
| UI component work (PipelineFlow, ResultsPage, etc.) | `ui-ux-pro-max:ui-ux-pro-max` |
| Debugging pipeline failures | `superpowers:systematic-debugging` |
| Cleaning up changed code | `simplify` |

### Review & Completion

| Situation | Skill |
|-----------|-------|
| Before claiming a fix is done | `superpowers:verification-before-completion` |
| Receiving PR feedback | `superpowers:receiving-code-review` |
| Completing a feature branch | `superpowers:finishing-a-development-branch` |
| Requesting a code review | `superpowers:requesting-code-review` |

### Memory & History

| Situation | Skill |
|-----------|-------|
| "Did we solve this before?" | `claude-mem:mem-search` |
| Building a phased plan | `claude-mem:make-plan` → `claude-mem:do` |
| Project history / timeline | `claude-mem:timeline-report` |
| Codebase structural search | `claude-mem:smart-explore` |

---

## Project-Specific Conventions

### Pipeline Changes
When modifying the analysis pipeline:
1. Run `superpowers:brainstorming` to explore agent responsibilities
2. Update `project.md` diagrams after any structural change (required by CLAUDE.md)
3. Ensure `core/analysis_runner.py` reflects the new stage order

### Frontend (React + Vite)
- Use `ui-ux-pro-max:ui-ux-pro-max` for any new page or major component
- Stack context: **React + Vite + CSS vars** (no Tailwind, no shadcn)
- Design system: "Deep Space Professional" — `bg: #070B14`, `accent: #6366F1`
- Always check dark-mode parity after UI changes

#### Animations — framer-motion
- `framer-motion ^12.38.0` is the project animation library — use it for all React transitions.
- Shared variants live in `frontend/src/lib/motionVariants.js` — reuse, don't duplicate.
- Wrap animated sections with `<MotionConfig reducedMotion="user">` or use `useReducedMotion()`.
- Durations: enter ≤ 300 ms · exit ≤ 200 ms · stagger ≤ 50 ms. `spring` for interactive, `tween ease-out` for page transitions.
- Use `<AnimatePresence>` for any element that conditionally mounts/unmounts.
- See CLAUDE.md §Animation — framer-motion for the full ruleset.

### Backend (FastAPI + SQLAlchemy async)
- New endpoints → add to `app.py` + update API Surface diagram in `project.md`
- New DB columns/tables → create Alembic migration (`alembic revision --autogenerate`)
- Auth-protected routes use `require_user` dependency from `auth/dependencies.py`

### Agent Development
- Agents extend `BaseAgent` from `agents/base_agent.py`
- LLM calls go through `llm/groq_client.py`
- New agent → update `core/analysis_runner.py` parallel pool + `project.md` Agent Design diagram

---

## Quick Reference: CLAUDE.md Rules

- Read `project.md` before making substantial architecture changes
- Prefer minimal, targeted changes — no broad rewrites
- Keep Mermaid diagrams in `project.md` in sync with runtime behavior
- Use prompting pattern: _"Read `project.md` before changes and follow workspace instructions."_
