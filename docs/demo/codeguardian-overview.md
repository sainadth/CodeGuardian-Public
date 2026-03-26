# CodeGuardian — AI-Powered Multi-Agent Code Review Platform

## What is CodeGuardian?

CodeGuardian is an intelligent code analysis platform that combines **static analysis tools** with **AI-powered explanations** to give developers actionable feedback on their code. It uses a multi-agent architecture where four specialist AI agents — Security, Quality, Performance, and Coverage — independently review code and report issues with AI-generated explanations and fix suggestions.

It supports **16+ programming languages**, runs as both a CLI tool and a full-stack web application, and uses **Groq's free API tier** (Llama 3.3 70B) for LLM-powered insights, making it accessible without any paid API subscriptions.

---

## Core Concept: The 3-Tier Analysis Model

Every code issue found by CodeGuardian is enriched through three tiers:

| Tier | Layer | What it does |
|------|-------|-------------|
| **Tier 1** | Static Detection | Fast, deterministic tool-based scanning (Bandit, Pylint, ESLint, etc.) |
| **Tier 2** | LLM Intelligence | AI explains *why* it's a problem and *how* to fix it |
| **Tier 3** | Orchestration *(future)* | Multi-agent debate and consensus for final verdict |

---

## High-Level Architecture

```mermaid
flowchart TD
    A[User Input] --> B{Input Type}
    B --> C[GitHub URL]
    B --> D[File Upload]
    B --> E[CLI Path]

    C & D & E --> F[Analysis Runner]

    F --> G[Project Context Builder]
    G --> H[Language Detection]

    H --> I[4 Specialist Agents]

    I --> J[Security Agent]
    I --> K[Quality Agent]
    I --> L[Performance Agent]
    I --> M[Coverage Agent]

    J & K & L & M --> N[LLM Enhancement\nGroq API]
    N --> O[Report Generator]

    O --> P[JSON Report]
    O --> Q[PDF Export]
    O --> R[Web Dashboard]
```

---

## The Multi-Agent System

Each agent is a specialist with its own tools and focus area. They all run against every source file and contribute issues to the final report.

```mermaid
flowchart LR
    File[Source File] --> SA[Security Agent]
    File --> QA[Quality Agent]
    File --> PA[Performance Agent]
    File --> CA[Coverage Agent]

    SA --> |Bandit · Semgrep · Builtin| SI[Security Issues]
    QA --> |Pylint · ESLint · Builtin| QI[Quality Issues]
    PA --> |Radon · Semgrep · Builtin| PI[Performance Issues]
    CA --> |Coverage.py · Builtin| CI[Coverage Gaps]

    SI & QI & PI & CI --> LLM[Groq LLM\nExplanation + Fix]
    LLM --> Report[Final Report]
```

---

## Analysis Pipeline — Step by Step

```mermaid
sequenceDiagram
    participant U as User
    participant API as FastAPI Backend
    participant AR as Analysis Runner
    participant Agents as 4 Agents
    participant LLM as Groq LLM
    participant FE as React Frontend

    U->>API: Upload code / GitHub URL
    API->>AR: Start background job
    AR->>AR: Detect languages & build context
    AR->>Agents: Analyze each source file
    Agents->>LLM: Enhance issues with AI
    LLM-->>Agents: Explanations + Fix suggestions
    Agents-->>AR: Return issues list
    AR->>API: Store results in database
    FE->>API: Poll job status (every 1.2s)
    API-->>FE: Progress + live issue counts
    FE-->>U: Real-time pipeline visualization
```

---

## Technology Stack

### Backend
- **FastAPI** — async Python web framework
- **SQLite + SQLAlchemy** — job and user persistence
- **Groq API** — free LLM tier (Llama 3.3 70B)
- **ReportLab** — PDF report generation
- **JWT + OAuth 2.0** — authentication (Google, GitHub)

### Static Analysis Tools
| Tool | Language | Detects |
|------|----------|---------|
| Bandit | Python | Security vulnerabilities |
| Pylint | Python | Code quality & style |
| Radon | Python | Cyclomatic complexity |
| ESLint | JavaScript / TypeScript | Style & potential bugs |
| Semgrep | 30+ languages | Pattern-based security & quality |
| Coverage.py | Python | Test coverage gaps |
| Built-in Analyzer | All 16+ languages | Universal pattern matching fallback |

### Frontend
- **React 18 + Vite** — fast, modern SPA
- **React Router v6** — client-side routing
- **Lucide React** — icon library
- **Custom PipelineFlow** — interactive workflow visualization
- **CSS Variables** — dark/light theme support

---

## What an Issue Looks Like

Every detected issue carries structured data across the three tiers:

```mermaid
classDiagram
    class Issue {
        +String type
        +String severity
        +String file_path
        +Int line_number
        +String code_snippet
        +String agent_name
        +String category
        +String cwe_id
        +String explanation
        +String fix_suggestion
        +String contextual_severity
    }
```

- **`type`** — e.g., `SQL_INJECTION`, `HARDCODED_SECRET`, `HIGH_COMPLEXITY`
- **`severity`** — `CRITICAL | HIGH | MEDIUM | LOW`
- **`category`** — `security | code_quality | performance | testing`
- **`explanation`** — AI-generated plain-English description
- **`fix_suggestion`** — AI-generated corrected code snippet

---

## Key Features

| Feature | Description |
|---------|-------------|
| Multi-language support | Python, JavaScript, TypeScript, Java, Go, Rust, C/C++, Ruby, PHP, C#, Kotlin, Swift, and more |
| Real-time progress | Live pipeline visualization with per-agent issue counters |
| LLM-powered insights | Every issue explained and fixed by Llama 3.3 70B |
| GitHub analysis | Paste a repo URL — CodeGuardian clones and analyzes it |
| PDF reports | Professional PDF export suitable for client delivery |
| Job history | Authenticated users can view all past analysis runs |
| Anonymous mode | Works without an account — results accessible by job ID |
| Free to use | Groq free tier: 30 req/min, no credit card required |

---

## Project Structure

```
CodeGuardian/
├── main.py                   # CLI entry point
├── app.py                    # FastAPI web server
├── core/
│   ├── analysis_runner.py    # Orchestrates the full pipeline
│   ├── context.py            # Detects project type & languages
│   └── issue.py              # Issue data model
├── agents/
│   ├── base_agent.py         # Abstract base class
│   ├── security_agent.py     # Finds vulnerabilities
│   ├── quality_agent.py      # Code style & maintainability
│   ├── performance_agent.py  # Complexity & performance
│   └── coverage_agent.py     # Test coverage gaps
├── analyzers/
│   ├── bandit_analyzer.py    # Python security (Bandit)
│   ├── pylint_analyzer.py    # Python quality (Pylint)
│   ├── radon_analyzer.py     # Python complexity (Radon)
│   ├── eslint_analyzer.py    # JS/TS quality (ESLint)
│   ├── semgrep_analyzer.py   # Multi-language (Semgrep)
│   └── builtin_analyzer.py   # Universal pattern fallback
├── llm/
│   ├── groq_client.py        # Groq API wrapper
│   └── explanation_engine.py # Generates AI explanations
├── utils/
│   ├── report_generator.py   # Aggregates issues into reports
│   ├── pdf_generator.py      # PDF export
│   └── github_utils.py       # Repo cloning & file discovery
├── db/
│   ├── models.py             # User, Job, OAuthAccount models
│   └── crud.py               # Database operations
├── auth/
│   ├── router.py             # Login, register, OAuth endpoints
│   └── oauth.py              # Google & GitHub OAuth 2.0
└── frontend/
    └── src/
        ├── pages/            # HomePage, AnalyzePage, ResultsPage, JobsPage
        └── components/       # PipelineFlow, ErrorBoundary
```

---

## Database Models

```mermaid
erDiagram
    USER {
        uuid id
        string email
        string username
        string hashed_password
        string api_key
        bool is_active
    }

    JOB {
        uuid id
        uuid user_id
        string status
        int progress
        string repo_url
        json results
        json workflow
        datetime created_at
    }

    OAUTH_ACCOUNT {
        uuid id
        uuid user_id
        string provider
        string provider_user_id
        string access_token
    }

    USER ||--o{ JOB : "submits"
    USER ||--o{ OAUTH_ACCOUNT : "has"
```

---

## How to Run

### Web Application
```bash
# Install dependencies
pip install -r requirements.txt
cd frontend && npm install

# Set environment variables
cp .env.example .env
# Add your GROQ_API_KEY

# Start both servers
./start.sh          # Linux/macOS
start.bat           # Windows

# Open http://localhost:3000
```

### CLI
```bash
# Analyze a single file
python main.py path/to/file.py

# Analyze without LLM (faster, no API key needed)
python main.py path/to/file.py --no-llm

# Analyze a GitHub repository
python main.py --repo https://github.com/user/repo
```

---

## Future Roadmap

- **Tier 3 Orchestration** — Agents debate and vote on issue severity for consensus
- **More language-specific tools** — Go's `staticcheck`, Rust's `clippy`, Java's `SpotBugs`
- **Incremental analysis** — Only re-analyze changed files (git diff integration)
- **IDE plugins** — VS Code extension for inline issue feedback
- **Team dashboards** — Aggregate metrics across multiple repositories
- **Webhook triggers** — Auto-analyze on every GitHub push via CI/CD

---

*CodeGuardian — Graduate Capstone Project (Nexus) · Built with FastAPI, React, and Groq LLM*
