# Claude Working Guide for CodeGuardian

## Primary Context Files

Always read these before making substantial changes:

1. `project.md`
2. `.github/copilot-instructions.md` (if present)

If instructions conflict, prefer the latest explicit user request.

---

## MANDATORY PLUGIN WORKFLOW

These rules are **not optional** — invoke the relevant skill via the Skill tool before doing the work described.

### Every request — run first:
1. **`claude-mem:mem-search`** — search memory for prior work on this topic before touching anything.
2. Read `project.md` if the change touches the pipeline, agents, DB schema, or API surface.

### Then, based on request type:

| Request type | Required skills (in order) |
|---|---|
| Small/medium feature or change | `claude-mem:mem-search` → `superpowers:brainstorming` → `superpowers:writing-plans` → implement → `superpowers:verification-before-completion` |
| Large feature (new page, new agent, auth) | `claude-mem:mem-search` → `superpowers:brainstorming` → `claude-mem:make-plan` → `claude-mem:do` → `superpowers:verification-before-completion` |
| Bug fix / unexpected behavior | `claude-mem:mem-search` → `superpowers:systematic-debugging` → fix → `superpowers:verification-before-completion` |
| Any UI / frontend / styling change | `claude-mem:mem-search` → `ui-ux-pro-max:ui-ux-pro-max` → `superpowers:writing-plans` → implement → `superpowers:verification-before-completion` |
| 2+ independent tasks at once | `superpowers:dispatching-parallel-agents` |
| Code review feedback received | `superpowers:receiving-code-review` before implementing anything |
| About to mark work done / claim fix | `superpowers:verification-before-completion` — **always, no exceptions** |
| Completing a feature branch | `superpowers:finishing-a-development-branch` |

### After every change:
- If architecture changed → update `project.md` diagrams (see Documentation Discipline below).
- If the approach was non-obvious or something surprised you → save a memory entry.

---

## Project Expectations

- Keep pipeline semantics accurate in code and UI.
- Preserve dark-mode visual parity for all major views.
- Keep architecture docs updated when flow or agent responsibilities change.
- Prefer minimal, targeted changes over broad rewrites.

---

## Pipeline Semantics

Runtime flow:

```
setup/context → dependency audit → parallel specialist analysis → orchestrator → verify → review → report
```

Specialist agents (run in parallel): Security · Quality · Performance · Coverage

**Orchestrator**: cross-agent deduplication, conflict handling, priority scoring
**Verification**: confirmed / likely / uncertain / false_positive classification with confidence
**Review**: health score 0–100, grade A–F, top fixes — excludes false_positives, weights by confidence

---

## UI Quality Bar

Required for all frontend changes — use `ui-ux-pro-max:ui-ux-pro-max` first:

- Design system: **"Deep Space Professional"** — `bg: #070B14`, `accent: #6366F1`, CSS vars in `App.css`
- Dark-only. No theme toggle.
- Token-driven styling only — no one-off inline color values.
- Visual consistency across desktop / tablet / mobile.
- Motion subtle; respect `prefers-reduced-motion`.
- Loading/running indicators animate only in running states.
- Stack: React + Vite, no Tailwind, no shadcn.

### Animation — framer-motion (required)

`framer-motion` is installed (`^12.38.0`). All React UI transitions and animations **must** use it.

Rules:
1. **Always use framer-motion** for enter/exit transitions, layout shifts, and state-driven animations — no raw CSS `transition` for interactive motion.
2. **Reduced-motion first** — wrap app or animated subtrees in `<MotionConfig reducedMotion="user">`, or gate individual animations with `useReducedMotion()`. Never animate when the user has requested reduced motion.
3. **Shared variants** — define reusable `variants` objects in `frontend/src/lib/motionVariants.js` (e.g. `fadeIn`, `slideUp`, `staggerContainer`). Do not write one-off inline variant objects per component.
4. **Purposeful motion** — every animation must communicate state change, hierarchy, or feedback. Decorative-only animations are not allowed.
5. **Duration discipline** — enter ≤ 300 ms, exit ≤ 200 ms, stagger children ≤ 50 ms apart. Use `spring` for interactive elements, `tween` (ease-out) for page-level transitions.
6. **`AnimatePresence`** — required for any conditionally-rendered element that should animate out.

---

## Documentation Discipline

When major logic or architecture changes are made:

1. Update `project.md` overview and diagrams.
2. Keep Mermaid diagrams aligned with real runtime behavior.
3. Note any semantic change to orchestrator/review roles.
4. Keep verification stage behavior and status definitions documented.

### Diagrams maintained in project.md

#### Section: System Architecture
| Diagram | What it shows |
|---------|---------------|
| `flowchart TD` — Agent Design | Full runtime pipeline with subgraphs for each phase (Input → Setup → Analysis → Synthesis → Output) |
| `sequenceDiagram` — Pipeline Stages | Message-level flow: FastAPI → AnalysisRunner → agents → DB with formulas annotated |
| `classDiagram` — Issue Data Model | All 4 tiers of the Issue dataclass with Severity and VerificationStatus enumerations |
| `flowchart LR` — Orchestrator Internals | Dedup → group → conflict → resolve → score steps with formula details |
| `stateDiagram-v2` — Verification FSM | State transitions for confirmed/likely/uncertain/false_positive with confidence ranges |
| `flowchart LR` — API Surface | All endpoint groups (Auth/Analyze/Jobs/Report/Watchlist) and clients |
| `flowchart LR` — Orchestrator Workflow | Abbreviated in-section workflow view |

#### Section: System Design
| Diagram | What it shows |
|---------|---------------|
| `flowchart TD` — Deployment Architecture | Full deployment: Browser → Nginx → FastAPI → pipeline → DB/LLM |
| `erDiagram` — Database Schema | All 4 tables (users, oauth_accounts, jobs, watched_repos) with column types and FK relations |
| `sequenceDiagram` — Auth & Session Flow | Email login, OAuth2 PKCE, silent token refresh, API key auth |
| `flowchart TD` — Frontend Component Hierarchy | React app → AuthContext → Router → pages → shared components |
| `stateDiagram-v2` — Job State Machine | queued → running → completed/failed with in-state notes |
| `flowchart LR` — Report JSON Schema | Structure of Job.results including Issue tiers and review object |
| `flowchart TD` — LLM Integration Points | All 7 LLM call sites, prompt purpose, and heuristic fallback |
| `sequenceDiagram` — CI/CD Integration | GitHub Actions trigger → poll → SARIF upload flow |

**Rule:** When any of the following change, update the relevant diagram(s):
- New pipeline stage or agent → update Agent Design flowchart + Pipeline Stages sequence
- New DB column or table → update ERD
- New API endpoint group → update API Surface flowchart
- New auth method → update Auth & Session sequence
- New LLM call site → update LLM Integration Points
- New frontend page or major component → update Frontend Component Hierarchy

---

## Plugin Reference

Installed: **superpowers** · **claude-mem** · **ui-ux-pro-max**

See `skills.md` for the full per-scenario guide.

### superpowers
- `superpowers:brainstorming` — explore requirements before building anything new
- `superpowers:writing-plans` — write a focused plan for small/medium changes (current session, sequential)
- `superpowers:executing-plans` — execute a written plan with human review checkpoints between phases
- `superpowers:systematic-debugging` — diagnose bugs before proposing fixes
- `superpowers:verification-before-completion` — run and confirm output before claiming done
- `superpowers:receiving-code-review` — process feedback rigorously before implementing
- `superpowers:requesting-code-review` — verify work before merging
- `superpowers:finishing-a-development-branch` — structured options for merge/PR/cleanup
- `superpowers:dispatching-parallel-agents` — split 2+ independent tasks across agents
- `superpowers:test-driven-development` — write tests before implementation code

### claude-mem
- `claude-mem:mem-search` — **always run first** to find prior solutions
- `claude-mem:make-plan` — phased plan with documentation discovery
- `claude-mem:do` — execute a plan made by `make-plan`
- `claude-mem:smart-explore` — token-efficient AST-based codebase search
- `claude-mem:timeline-report` — full project history narrative

### ui-ux-pro-max
- `ui-ux-pro-max:ui-ux-pro-max` — **required for all UI work** — covers design, layout, color, typography, component patterns, accessibility, animation, responsiveness

---

## Prompting Pattern for Large Changes

Use this first line in major implementation prompts:

"Read `project.md` before changes and follow workspace instructions."
