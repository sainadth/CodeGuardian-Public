# Claude Working Guide for CodeGuardian

## Primary Context Files

Always read these before making substantial changes:

1. `project.md`
2. `.github/copilot-instructions.md` (if present)

If instructions conflict, prefer the latest explicit user request.

## Project Expectations

- Keep pipeline semantics accurate in code and UI.
- Preserve dark and light mode parity for all major views.
- Keep architecture docs updated when flow or agent responsibilities change.
- Prefer minimal, targeted changes over broad rewrites.

## Pipeline Semantics

Represent the runtime flow as:

setup/context -> dependency audit -> parallel specialist analysis -> orchestrator -> verify -> review -> report

Specialist agents run in parallel:
- Security
- Quality
- Performance
- Coverage

Orchestrator responsibilities:
- cross-agent deduplication
- conflict handling
- priority scoring

Verification responsibilities:
- issue correctness classification (confirmed, likely, uncertain, false_positive)
- evidence capture for verification decisions
- confidence assignment for downstream review/reporting

Review responsibilities:
- executive summary, grade, health score, hotspots, top fixes
- verification-aware scoring (exclude false positives, weight by confidence)

## UI Quality Bar

For frontend work:

- Maintain visual consistency across desktop/tablet/mobile.
- Ensure readability and contrast in both themes.
- Use token-driven styling; avoid one-off inline color values.
- Keep motion subtle; respect reduced-motion preference.
- Ensure loading/running indicators animate only in running states.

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

## Plugins & Skills

Installed plugins: **superpowers**, **claude-mem**, **ui-ux-pro-max**.

See `skills.md` for the full per-scenario skill selection guide.

Quick reference:
- Before any creative/feature work → `superpowers:brainstorming`
- Before any bugfix → `superpowers:systematic-debugging`
- Before claiming done → `superpowers:verification-before-completion`
- UI/frontend work → `ui-ux-pro-max:ui-ux-pro-max`
- Cross-session context → `claude-mem:mem-search`
- Multi-step plans → `claude-mem:make-plan` → `claude-mem:do`

## Prompting Pattern for Large Changes

Use this first line in major implementation prompts:

"Read `project.md` before changes and follow workspace instructions."
