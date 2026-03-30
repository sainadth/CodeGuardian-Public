  # CodeGuardian: Multi-Agent Code Review & Security Analysis System

  **Graduate Capstone Project**  
  **Team:** Nexus  
  **Domain:** Agentic AI and Software Engineering  
  **Timeline:** 18 weeks  
  **Budget:** $0-30 (Fully achievable at $0)  
  **Last Updated:** March 26, 2026

  ---

  ## Table of Contents
  1. [Project Overview](#project-overview)
  2. [Problem Statement](#problem-statement)
  3. [System Architecture](#system-architecture)
  4. [System Design](#system-design)
  5. [Novelty & Contributions](#novelty--contributions)
  6. [Related Work](#related-work)
  7. [Target Venues](#target-venues)
  8. [Technical Stack](#technical-stack)
  9. [Implementation Timeline](#implementation-timeline)
  10. [Evaluation Plan](#evaluation-plan)
  11. [Team Roles](#team-roles)
  12. [Success Metrics](#success-metrics)
  13. [Quick Start Guide](#quick-start-guide)

  ---

  ## Project Overview

  **Title:** CodeGuardian: Multi-Agent Software Quality Assurance and Security Analysis Platform

  **Vision:** Revolutionize automated code review by coordinating specialized AI agents that debate, negotiate, and reach consensus on balanced recommendations across security, performance, quality, and testing dimensions.

  **Core Innovation:** First system to implement structured multi-agent debate for resolving conflicting code recommendations with context-aware prioritization and continuous learning.

  ### Current Implementation Snapshot

  - Parallel specialist analysis: Security, Quality, Performance, Coverage
  - Cross-agent orchestration: deduplication, proximity grouping, conflict handling, priority scoring
  - Executive review layer: health score, grade, hotspot files, top fixes
  - Report outputs: ranked issues, summary metrics, review insights for dashboard and exports

  ---

  ## Problem Statement

  ### Current Challenges

  Software development teams face critical inefficiencies:

  - **⏰ Time Burden:** 20-40% of development time spent on code reviews
  - **🔒 Security Gaps:** Manual reviews miss 60% of security vulnerabilities (Veracode, 2024)
  - **⚖️ Trade-off Conflicts:** Security vs. Performance vs. Maintainability decisions made in isolation
  - **👁️ Single-Perspective Limitations:** Existing AI tools (GitHub Copilot, CodeWhisperer) provide generic suggestions without multi-perspective analysis
  - **💰 High Cost:** Average data breach costs $4.45M (IBM, 2023), with 200+ days to detect critical vulnerabilities

  ### Impact Statistics

  - **40,000+ CVEs** reported in 2024 alone
  - **1.2% of commits** introduce bugs
  - Traditional static analysis tools have **high false positive rates** (30-50%)
  - Cannot balance competing concerns simultaneously

  ### What We're Building

  CodeGuardian addresses these challenges through:
  1. **Multi-agent coordination** - 4 specialist agents + orchestrator + verification + review
  2. **Structured debate mechanism** - Agents argue trade-offs with evidence
  3. **Context-aware decisions** - Medical software vs. internal tools treated differently
  4. **Continuous learning** - Adapts to team preferences over time
  5. **Explainable recommendations** - Transparent reasoning chains

  ---

  ## System Architecture

  ### Agent Design — Full Runtime Pipeline

  ```mermaid
  flowchart TD
    subgraph INPUT["📥 Input"]
      A1[GitHub URL] --> AR
      A2[File Upload / ZIP] --> AR
      A3[Local Path] --> AR
    end

    subgraph SETUP["⚙️ Phase 1 · Setup"]
      AR[Analysis Runner] --> CTX[Build Context\nlanguages · project_type\ndata_sensitivity]
      CTX --> DEP[Dependency Audit\nSafety · requirements.txt\npackage.json]
    end

    subgraph ANALYSIS["🔬 Phase 2 · Parallel Specialist Analysis"]
      DEP --> SEC[🔒 Security Agent\nBandit · Semgrep\nCWE/CVE mapping]
      DEP --> QUA[✨ Quality Agent\nPylint · ESLint\ncode smells]
      DEP --> PERF[⚡ Performance Agent\nRadon · Big-O\nN+1 detection]
      DEP --> COV[🧪 Coverage Agent\nCoverage.py\nuntested paths]
    end

    subgraph SYNTHESIS["🧠 Phase 3 · Synthesis"]
      SEC --> ORC
      QUA --> ORC
      PERF --> ORC
      COV --> ORC
      ORC[🔀 Orchestrator\ndedup · group ±3 lines\nconflict resolve · LLM debate\nfinal_priority scoring]
      ORC --> VER[🛡️ Verification Agent\nheuristic · LLM top-8\nconfirmed · likely\nuncertain · false_positive]
      VER --> REV[📊 Review Agent\nhealth score 0-100\ngrade A-F · top fixes\nexcludes false_positives]
    end

    subgraph OUTPUT["📤 Phase 4 · Report"]
      REV --> RPT[Report Generator\nJSON · PDF · SARIF]
      RPT --> DB[(Job DB)]
      RPT --> UI[Developer Dashboard]
    end

    style ANALYSIS fill:#0d1526,stroke:#6366f1
    style SYNTHESIS fill:#0d1526,stroke:#f59e0b
  ```

  ### Pipeline Stages — Sequence Detail

  ```mermaid
  sequenceDiagram
    participant U as 👤 User
    participant AP as FastAPI /analyze
    participant AR as AnalysisRunner
    participant DEP as DependencyAudit
    participant PAR as Parallel Agents×4
    participant ORC as OrchestratorAgent
    participant VER as VerificationAgent
    participant REV as ReviewAgent
    participant RG as ReportGenerator
    participant DB as Database

    U->>AP: POST /api/analyze/{github|upload}
    AP->>DB: create Job(status=queued)
    AP-->>U: {job_id}
    AP->>AR: run() in background thread

    AR->>AR: clone/extract repo
    AR->>AR: detect languages, build context_dict
    AR->>DEP: audit dependencies (safety check)
    DEP-->>AR: dep_issues[]

    note over PAR: ThreadPoolExecutor(max_workers=4)
    AR->>PAR: security.analyze() ┐
    AR->>PAR: quality.analyze()  ├ concurrent
    AR->>PAR: perf.analyze()     ├ concurrent
    AR->>PAR: coverage.analyze() ┘
    PAR-->>AR: all_issues[] (merged + dep_issues)

    AR->>ORC: orchestrate(all_issues, context, uncovered_files)
    note over ORC: dedup → group ±3 lines → conflict detect<br/>LOW/MED: max severity<br/>HIGH/CRIT: LLM debate → debate_summary<br/>score = base × agree_mult × ctx_mult × cov_mult
    ORC-->>AR: ranked_issues[] with final_priority

    AR->>VER: verify(ranked_issues, context)
    note over VER: heuristic pass (all issues)<br/>LLM pass (top-8 CRIT/HIGH uncertain/likely)
    VER-->>AR: issues with verification_status + confidence

    AR->>REV: review(verified_issues, agent_counts, context, total_files)
    note over REV: effective = exclude false_positives<br/>weighted penalty: confirmed×1.0 likely×0.8 uncertain×0.5<br/>health_score = max(0, 100 - Σ(sev_penalty × weight))
    REV-->>AR: {health_score, grade, risk_summary, top_fixes}

    AR->>RG: generate(source_files, ranked, review_data)
    RG->>DB: update Job(status=completed, results={...})
    RG-->>AR: done

    U->>AP: GET /api/jobs/{id}  (polling ~1.2s)
    AP-->>U: {status, progress, workflow, results}
  ```

  ### Issue Data Model — Tier Structure

  ```mermaid
  classDiagram
    class Issue {
      +str type
      +str severity
      +str file_path
      +int line_number
      +str code_snippet
      +str tool_message
      +str agent_name
      +str category
      -- Tier 1: Static Detection --
      +str confidence
      +str cwe_id
      +str rule_id
      +int column
      -- Tier 2: LLM Enhancement --
      +str explanation
      +str fix_suggestion
      +list learning_resources
      +str contextual_severity
      +dict metadata
      -- Tier 3: Orchestrator --
      +int final_priority
      +str orchestrator_notes
      +str debate_summary
      -- Tier 4: Verification --
      +str verification_status
      +float verification_confidence
      +str verification_reason
      +list verification_evidence
    }
    class Severity {
      <<enumeration>>
      CRITICAL
      HIGH
      MEDIUM
      LOW
    }
    class VerificationStatus {
      <<enumeration>>
      confirmed
      likely
      uncertain
      false_positive
    }
    Issue --> Severity
    Issue --> VerificationStatus
  ```

  ### Orchestrator Internals — Priority Scoring

  ```mermaid
  flowchart LR
    subgraph INPUT["Raw Issues from 4 Agents"]
      I1[Issue A\nSecurity CRITICAL]
      I2[Issue B\nQuality HIGH\n±3 lines of A]
      I3[Issue C\nPerf MEDIUM]
    end

    subgraph DEDUP["1 · Deduplication"]
      D1["key = file + line + type[:30]\nkeep first, merge agent_name"]
    end

    subgraph GROUP["2 · Proximity Grouping"]
      G1["same file, |line_a - line_b| ≤ 3\nassign group_id"]
    end

    subgraph CONFLICT["3 · Conflict Detection"]
      C1["multiple agents\nsame group"]
    end

    subgraph RESOLVE["4 · Resolution"]
      R1["LOW / MEDIUM\ntake max severity"]
      R2["HIGH / CRITICAL\nLLM debate\n→ debate_summary"]
    end

    subgraph SCORE["5 · Priority Score  0-100"]
      S1["base = CRIT:4  HIGH:3  MED:2  LOW:1"]
      S2["agree_mult = min(2.0, 1+0.3×(agents-1))"]
      S3["ctx_mult: medical=2.0  financial=1.8\nweb=1.2  general=1.0"]
      S4["cov_mult = 1.2 if uncovered file"]
      S5["final = min(100, base×agree×ctx×cov×10)"]
    end

    I1 & I2 --> D1 --> G1 --> C1
    I3 --> D1
    C1 --> R1 & R2
    R1 & R2 --> S1 --> S2 --> S3 --> S4 --> S5
  ```

  ### Verification State Machine

  ```mermaid
  stateDiagram-v2
    [*] --> Heuristic : every issue

    Heuristic --> confirmed : multi-agent + LLM debate\nOR multi-agent only\nOR has debate_summary\nOR agent_confidence=HIGH
    Heuristic --> likely : CRITICAL/HIGH single agent\nOR MEDIUM with explanation\nOR dependency finding\nOR LOW with explanation
    Heuristic --> uncertain : MEDIUM no explanation\nOR LOW no explanation

    confirmed --> confirmed : LLM pass skipped\n(already confirmed)
    likely --> confirmed : LLM upgrades\nconfidence ≥ 0.8
    uncertain --> likely : LLM confirms\npartial evidence
    uncertain --> false_positive : LLM rejects\nno real vulnerability
    likely --> false_positive : LLM rejects

    false_positive --> [*] : excluded from\nhealth scoring

    note right of confirmed
      verification_confidence: 0.80–0.92
    end note
    note right of likely
      verification_confidence: 0.55–0.78
    end note
    note right of uncertain
      verification_confidence: 0.40–0.50
    end note
  ```

  ### API Surface — Key Endpoints

  ```mermaid
  flowchart LR
    subgraph AUTH["🔐 Auth  /api/auth/*"]
      A1[POST /register]
      A2[POST /login]
      A3[POST /logout]
      A4[POST /refresh]
      A5[GET  /me]
    end

    subgraph ANALYZE["🔬 Analysis  /api/analyze/*"]
      B1[POST /github\nbody: repo_url, options]
      B2[POST /upload\nmultipart: zip file]
    end

    subgraph JOBS["📋 Jobs  /api/jobs/*"]
      C1[GET  /\nlist user jobs]
      C2[GET  /{id}\nlive status + workflow]
      C3[DELETE /{id}]
    end

    subgraph REPORT["📄 Reports  /api/report/*"]
      D1[GET /{id}\nfull JSON results]
      D2[GET /{id}/pdf\nbinary download]
      D3[GET /{id}/sarif\nSARIF 2.1.0 JSON]
    end

    subgraph WATCHLIST["👁 Watchlist  /api/watchlist/*"]
      E1[POST /\nadd repo]
      E2[GET /\nlist]
      E3[PATCH /{id}\nfrequency · active]
      E4[DELETE /{id}]
      E5[GET /{id}/trend\nhistoric issue counts]
    end

    CLIENT([React SPA]) --> AUTH & ANALYZE & JOBS & REPORT & WATCHLIST
    CICD([GitHub Actions]) -->|X-Api-Key| ANALYZE & REPORT
  ```

  ### Agent Specifications

  #### 1. Security Auditor Agent
  **Role:** Identify security vulnerabilities and compliance issues

  **Capabilities:**
  - OWASP Top 10 vulnerability detection
  - Injection attack identification (SQL, XSS, CSRF)
  - Cryptographic implementation validation
  - Authentication/authorization flaw detection
  - CVE database pattern matching

  **Tools:**
  - Bandit (Python security linter)
  - Semgrep (multi-language pattern matching)
  - CVE/CWE database integration

  #### 2. Performance Analyzer Agent
  **Role:** Optimize algorithmic efficiency and resource usage

  **Capabilities:**
  - Big O complexity calculation
  - Memory leak detection
  - N+1 database query identification
  - Bottleneck profiling
  - Caching opportunity suggestions

  **Tools:**
  - Radon (complexity analysis)
  - Custom profiling scripts
  - Pattern-based detection

  #### 3. Code Quality Agent
  **Role:** Enforce style guides and best practices

  **Capabilities:**
  - Style guide enforcement (PEP8, Google Style)
  - Design pattern evaluation
  - Naming convention checks
  - Readability assessment
  - Code smell detection

  **Tools:**
  - Pylint (Python)
  - ESLint (JavaScript/TypeScript)
  - Custom quality metrics

  #### 4. Test Coverage Agent
  **Role:** Ensure comprehensive testing

  **Capabilities:**
  - Untested code path identification
  - Missing test case suggestions
  - Test quality evaluation
  - Edge case coverage validation
  - Assertion completeness checks

  **Tools:**
  - Coverage.py (Python)
  - Jest/Mocha coverage tools
  - Custom gap analysis

  #### 5. Verification Agent
  **Role:** Validate issue correctness before executive review

  **Capabilities:**
  - Heuristic correctness classification
  - LLM verification for top CRITICAL/HIGH uncertain items
  - False-positive suppression
  - Confidence scoring with evidence capture
  - Verification status labeling (confirmed, likely, uncertain, false_positive)

  **Tools:**
  - Rule-based validation logic
  - LLM adjudication prompts
  - Verification metadata in report payload

  #### 6. Orchestrator Agent
  **Role:** Coordinate specialists and build consensus

  **Capabilities:**
  - Agent coordination
  - Conflict detection and resolution
  - Severity-based prioritization
  - Unified report generation
  - Context-aware decision making

  #### 7. Review Agent
  **Role:** Generate executive summary from verified findings

  **Capabilities:**
  - Verification-aware health scoring and grading
  - Risk summary generation
  - Hotspot file identification
  - Top fix prioritization
  - Positive findings and priority area extraction

  **Workflow:**
  ```mermaid
  flowchart LR
    A[Specialist\nFindings] --> B[Dedup\nkey=file+line+type]
    B --> C[Proximity\nGroup ±3 lines]
    C --> D{Multi-agent\nconflict?}
    D -- No --> E[Keep max\nseverity]
    D -- Yes\nLOW/MED --> E
    D -- Yes\nHIGH/CRIT --> F[LLM Debate\ndebate_summary]
    E & F --> G[Priority Score\nbase × agree × ctx × cov]
    G --> H[Verification\nAgent]
    H --> I[Review\nAgent]
    I --> J[Report\nJSON · PDF · SARIF]
  ```

  ### Example: Conflict Resolution

  **Scenario:**
  ```python
  # Code under review
  def process_user_data(user_id):
      query = f"SELECT * FROM users WHERE id = {user_id}"
      result = db.execute(query)
      return result
  ```

  **Agent Responses:**

  🔒 **Security Agent:**
  - Issue: SQL injection vulnerability (CRITICAL)
  - Recommendation: Use parameterized queries
  - Evidence: CWE-89, OWASP A03:2021

  ⚡ **Performance Agent:**
  - Issue: SELECT * fetches unnecessary columns (MEDIUM)
  - Recommendation: Specify needed columns
  - Impact: -30% query time

  ✨ **Quality Agent:**
  - Issue: No error handling (HIGH)
  - Recommendation: Add try-except block
  - Pattern: Missing exception handling

  🧪 **Test Agent:**
  - Issue: No test coverage for this function
  - Recommendation: Add unit tests with edge cases
  - Missing: Invalid user_id, SQL injection attempts

  🛡️ **Verification Agent:**
  - Status: confirmed
  - Confidence: 0.89
  - Reason: Query interpolation with unsanitized input matches SQL injection pattern
  - Recommendation: Keep CRITICAL and prioritize immediate remediation

  **Orchestrator Decision:**

  Priority 1 (CRITICAL): Security - SQL injection
  ```python
  # FIXED CODE
  def process_user_data(user_id):
      query = "SELECT name, email, created_at FROM users WHERE id = ?"
      try:
          result = db.execute(query, (user_id,))
          return result
      except DatabaseError as e:
          logger.error(f"Database error: {e}")
          return None
  ```

  **Reasoning Chain:**
  1. Security takes precedence (public API, user data)
  2. Performance improvement incorporated (specific columns)
  3. Quality improvement added (error handling)
  4. Test coverage requirement flagged for developer

  **Report:**
  ```
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  🔴 CRITICAL: SQL Injection Vulnerability
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Location: process_user_data() line 23
  Agents: Security (CRITICAL), Verification (confirmed)

  Issue: User input directly interpolated into SQL query
  Impact: Database compromise, data breach
  CVE Reference: CWE-89

  Recommendation: Use parameterized queries
  Accepts: Security, Performance, Quality
  Debate: No conflicts - unanimous decision

  Code Fix: [See above]

  Additional Improvements:
  - ⚡ Performance: Specify columns (-30% query time)
  - ✨ Quality: Add error handling
  - 🧪 Testing: Add test coverage (0% → 80% target)

  Learning Resources:
  - OWASP SQL Injection Prevention Cheat Sheet
  - Python DB-API 2.0 Parameterized Queries
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  ```

  ---

  ## System Design

  ### High-Level Deployment Architecture

  ```mermaid
  flowchart TD
    subgraph CLIENT["🌐 Client Layer"]
      BR[Browser\nReact SPA\nVite + React Router]
      GH[GitHub Actions\nCI/CD Trigger]
    end

    subgraph EDGE["🔀 Edge / Proxy  (optional)"]
      NX[Nginx / Caddy\nreverse proxy\nTLS termination]
    end

    subgraph APP["🖥 Application Server  uvicorn"]
      FA[FastAPI\napp.py\nHTTP + WebSocket]
      SM[SessionMiddleware\nOAuth PKCE state]
      CM[CORSMiddleware\ndev: localhost:5173\nprod: CORS_ORIGINS]
      AR[AuthRouter\n/api/auth/*]
      OR[OAuthRouter\n/api/auth/oauth/*]
      API[API Routes\nanalyze · jobs · report\nwatchlist · sarif]
      BG[BackgroundTasks\nThreadPoolExecutor]
      MEM["In-Memory Cache\nanalysis_jobs dict\n(progress buffer)"]
      CLN[Cleanup Task\nasyncio every 5min\nTTL = 24h]
    end

    subgraph PIPELINE["⚙️ Analysis Pipeline  background thread"]
      RUN[AnalysisRunner]
      CLONE[GitHubUtils\ngit clone / unzip]
      AGENTS[4 Specialist Agents\nparallel]
      ORC[OrchestratorAgent]
      VER[VerificationAgent]
      REV[ReviewAgent]
      RPT[ReportGenerator\nJSON + PDF + SARIF]
    end

    subgraph STORE["💾 Storage"]
      DB[(SQLite dev\nPostgreSQL prod\nSQLAlchemy async)]
      FS[File System\nreports/ · tmp/]
      GI[GitHub API\nrepo clone / archive]
    end

    subgraph LLM["🤖 LLM Backend"]
      GQ[Groq API\nLlama-3.3-70b\ndebate · verify · review]
      OL[Ollama  optional\nlocal models]
    end

    BR -->|HTTPS REST + cookie auth| NX
    GH -->|X-Api-Key header| NX
    NX --> FA
    FA --> SM & CM
    FA --> AR & OR & API
    API --> BG
    BG --> MEM
    BG --> RUN
    RUN --> CLONE
    CLONE --> GI
    RUN --> AGENTS --> ORC --> VER --> REV --> RPT
    REV & ORC --> GQ
    GQ -.optional.-> OL
    RPT --> DB & FS
    MEM -->|_persist_job_progress\nevery 1s| DB
    CLN --> DB & FS

    style CLIENT fill:#0d1526,stroke:#6366f1
    style PIPELINE fill:#0d1526,stroke:#f59e0b
    style LLM fill:#0d1526,stroke:#34d399
  ```

  ---

  ### Database Schema (ERD)

  ```mermaid
  erDiagram
    USERS {
      string id PK "UUID"
      string email UK
      string username UK
      string hashed_password "nullable — OAuth users"
      string api_key UK "nullable — CI/CD header auth"
      bool   is_active
      bool   is_verified
      datetime created_at
      datetime updated_at
    }

    OAUTH_ACCOUNTS {
      string id PK
      string user_id FK
      string provider "google | github"
      string provider_user_id
      text   access_token "nullable"
      datetime created_at
    }

    JOBS {
      string id PK "UUID"
      string user_id FK "nullable — anon allowed"
      string status "queued|running|completed|failed"
      int    progress "0-100"
      string current_step
      text   repo_url "nullable"
      text   target_path "nullable"
      text   error "nullable"
      json   results "issues · summary · review · verification"
      json   workflow "phases · steps · live progress"
      datetime created_at
      datetime completed_at "nullable"
    }

    WATCHED_REPOS {
      string id PK
      string user_id FK
      text   repo_url
      string frequency "manual | daily | weekly"
      bool   is_active
      datetime last_run_at "nullable"
      datetime next_run_at "nullable"
      string last_job_id FK "nullable → JOBS"
      datetime created_at
    }

    USERS ||--o{ OAUTH_ACCOUNTS : "has"
    USERS ||--o{ JOBS : "owns"
    USERS ||--o{ WATCHED_REPOS : "watches"
    WATCHED_REPOS }o--o| JOBS : "last_job"
  ```

  ---

  ### Authentication & Session Flow

  ```mermaid
  sequenceDiagram
    participant BR as Browser
    participant AP as FastAPI
    participant DB as Database
    participant OA as OAuth Provider\n(Google / GitHub)

    rect rgb(13,21,38)
      note over BR,DB: Email / Password Registration + Login
      BR->>AP: POST /api/auth/register {email, username, password}
      AP->>DB: create_user(hashed_password=bcrypt)
      AP-->>BR: Set-Cookie: access_token (30min, httpOnly)\nSet-Cookie: refresh_token (30days, httpOnly)

      BR->>AP: POST /api/auth/login {email, password}
      AP->>DB: get_user_by_email → verify_password
      AP-->>BR: Set-Cookie: access_token + refresh_token
    end

    rect rgb(13,21,38)
      note over BR,OA: OAuth2 PKCE Flow (Google / GitHub)
      BR->>AP: GET /api/auth/oauth/{provider}/login
      AP-->>BR: Redirect → OAuth provider with state+PKCE
      BR->>OA: User grants permission
      OA-->>BR: Redirect → /api/auth/oauth/{provider}/callback?code=…
      BR->>AP: GET callback with code
      AP->>OA: Exchange code → access_token
      AP->>DB: upsert OAuthAccount → get or create User
      AP-->>BR: Set-Cookie: access_token + refresh_token
    end

    rect rgb(13,21,38)
      note over BR,AP: Silent Token Refresh (Axios interceptor)
      BR->>AP: Any request with expired access_token
      AP-->>BR: 401 Unauthorized
      BR->>AP: POST /api/auth/refresh (sends refresh_token cookie)
      AP->>DB: decode_token → validate user exists
      AP-->>BR: New access_token cookie
      BR->>AP: Retry original request
    end

    rect rgb(13,21,38)
      note over BR,AP: API Key Auth (CI/CD / GitHub Actions)
      BR->>AP: GET /api/auth/api-key/generate (requires login)
      AP->>DB: update_user_api_key(uuid4)
      AP-->>BR: {api_key: "…"}
      BR->>AP: Any request with X-Api-Key: <key>
      AP->>DB: get_user_by_api_key
      AP-->>BR: Authenticated response
    end
  ```

  ---

  ### Frontend Component Hierarchy

  ```mermaid
  flowchart TD
    subgraph ROOT["React App Root"]
      MAIN[main.jsx\nReact.StrictMode]
      CTX[AuthContext\nuser · login · logout\ntoken refresh]
      ROUTER[BrowserRouter\nReact Router v6]
    end

    subgraph LAYOUT["App Shell  App.jsx"]
      NAV[Navbar\nHome · Analyze · Jobs\nWatchlist · Login/Profile]
      ROUTES[Route Switch]
      EB[ErrorBoundary\nglobal catch]
    end

    subgraph PAGES["Pages"]
      HP[HomePage\nhero · features\nhow-it-works · CTA]
      AP[AnalyzePage\nGitHub URL input\nfile upload\ncontext options]
      JP[JobsPage\njob list + status\ndelete · view]
      RP[ResultsPage\nlive pipeline\nagent cards\nexecutive review\nissue filters + list]
      WP[WatchlistPage\nrepo cards\nfrequency selector\nadd / delete]
      LG[LoginPage]
      RG[RegisterPage]
      PP[ProfilePage\napi key management]
    end

    subgraph SHARED["Shared Components"]
      PF[PipelineFlow\nReact Flow canvas\nparallel layout\nfollow toggle\nstatus legend]
      WT[WorkflowTracker\nfallback tracker]
      PR[ProtectedRoute\nredirects unauthenticated]
      EBW[ErrorBoundary]
    end

    MAIN --> CTX --> ROUTER --> LAYOUT
    LAYOUT --> NAV & ROUTES & EB
    ROUTES --> HP & AP & JP & RP & WP
    ROUTES --> PR --> LG & RG & PP & WP
    RP --> PF & WT
  ```

  ---

  ### Job State Machine

  ```mermaid
  stateDiagram-v2
    [*] --> queued : POST /api/analyze/*\ncreate Job in DB

    queued --> running : BackgroundTasks picks up\nAnalysisRunner.run() starts
    running --> completed : all steps finish\nresults written to DB
    running --> failed : unhandled exception\nerror message stored

    completed --> [*] : TTL 24h → auto-deleted\nor user DELETE /api/jobs/{id}
    failed --> [*] : TTL 24h → auto-deleted\nor user DELETE /api/jobs/{id}
    queued --> [*] : user cancels before pickup

    note right of running
      progress: 0 → 100
      workflow.phases[].steps updated
      _persist_job_progress every 1s
      in-memory cache → DB sync
    end note

    note right of completed
      results.issues[]
      results.summary{critical,high,medium,low}
      results.review{health_score,grade,…}
      results.verification{confirmed,likely,…}
      reports/{id}_report.json
      reports/{id}_report.pdf
    end note
  ```

  ---

  ### Report JSON Schema

  ```mermaid
  flowchart LR
    subgraph JOB["Job.results  JSON blob in DB"]
      direction TB
      R1["total_issues: int"]
      R2["critical / high / medium / low: int"]
      R3["files_analyzed: int"]
      R4["languages: {lang: count}"]
      R5["by_agent: {agent: count}"]
      R6["verification: {confirmed, likely,\nuncertain, false_positive}"]

      subgraph ISSUES["issues: Issue[]"]
        I1["type · severity · file_path\nline_number · code_snippet\ntool_message · agent_name"]
        I2["explanation · fix_suggestion\ncwe_id · rule_id  Tier 2"]
        I3["final_priority · debate_summary\norchestrator_notes  Tier 3"]
        I4["verification_status · confidence\nverification_reason  Tier 4"]
      end

      subgraph REVIEW["review: object"]
        RV1["health_score: 0-100"]
        RV2["grade: A | B | C | D | F"]
        RV3["risk_summary: string"]
        RV4["hotspot_files: string[]"]
        RV5["top_fixes: string[]"]
        RV6["positive_findings: string[]"]
        RV7["priority_areas: string[]"]
      end
    end
  ```

  ---

  ### LLM Integration Points

  ```mermaid
  flowchart TD
    subgraph GROQ["Groq Client  llm/groq_client.py"]
      GC[GroqClient.analyze_code\nmodel: llama-3.3-70b-versatile\ntemp: 0.1  max_tokens: 2000]
    end

    subgraph USES["LLM Call Sites"]
      U1["SecurityAgent\nCWE explanation\nfix suggestion\nTier 2 enhancement"]
      U2["QualityAgent\ncode smell explanation\nbest practice guidance"]
      U3["PerformanceAgent\nalgorithm optimization\ntime/space complexity"]
      U4["CoverageAgent\ntest case generation\nedge case suggestions"]
      U5["OrchestratorAgent\nconflict debate\nPrompt: Agent A says X, Agent B says Y\n→ JSON {severity, reasoning}"]
      U6["VerificationAgent\ntop-8 CRIT/HIGH issues\nPrompt: is this a real finding?\n→ JSON {status, confidence, reason}"]
      U7["ReviewAgent\nexecutive health summary\nPrompt: top-10 issues + context\n→ JSON {health_score, grade, …}"]
    end

    U1 & U2 & U3 & U4 --> GC
    U5 --> GC
    U6 --> GC
    U7 --> GC

    GC -->|"fallback if no key"| FB[Heuristic Fallback\nno LLM required\nrule-based scoring]
  ```

  ---

  ### CI/CD Integration

  ```mermaid
  sequenceDiagram
    participant GH as GitHub
    participant GA as GitHub Actions
    participant CG as CodeGuardian API
    participant DEV as Developer

    GH->>GA: PR opened / push to main
    GA->>CG: POST /api/analyze/github\nX-Api-Key: secret\n{repo_url: github.com/org/repo}
    CG-->>GA: {job_id: "abc-123"}

    loop Poll every 10s (max 60×)
      GA->>CG: GET /api/jobs/abc-123
      CG-->>GA: {status: "running", progress: 65}
    end

    CG-->>GA: {status: "completed"}
    GA->>CG: GET /api/report/abc-123
    CG-->>GA: Full results JSON

    GA->>GA: Extract critical count\nfrom results.critical
    alt critical > 0
      GA->>GH: ::warning:: N critical issue(s) found
      GA->>DEV: PR annotation with issue summary
    else
      GA->>GH: ✅ CodeGuardian passed
    end

    GA->>CG: GET /api/report/abc-123/sarif
    CG-->>GA: SARIF 2.1.0 JSON
    GA->>GH: Upload SARIF to\nSecurity > Code scanning
  ```

  ---

  ## Novelty & Contributions

  ### What Makes CodeGuardian Unique?

  #### 1. Multi-Perspective Consensus Framework
  **First system** combining security + performance + maintainability + testing in unified agent negotiation.

  **Innovation:**
  - Agents don't just report issues independently
  - They debate trade-offs with evidence
  - Context determines final decision
  - Learns from past debate outcomes

  **Example:**
  - Embedded system: Performance prioritized over convenience
  - Medical device: Security prioritized over speed
  - Internal tool: Maintainability prioritized over optimization

  #### 2. Structured Agent Debate Mechanism

  **Novel Protocol:**
  ```
  Phase 1: Independent Analysis
      Each agent analyzes code from their perspective

  Phase 2: Issue Reporting
      Agents submit findings with severity scores

  Phase 3: Conflict Detection
      Orchestrator identifies contradictory recommendations

  Phase 4: Evidence-Based Debate
      Agents present arguments with:
      - Code patterns from CVE database
      - Historical data from similar projects
      - Impact analysis with metrics

  Phase 5: Consensus Building
      Orchestrator weighs arguments based on:
      - Project context (type, domain, criticality)
      - Code location (public API vs. internal)
      - Team expertise level
      - Historical vulnerability data

  Phase 6: Unified Recommendation
      Single actionable recommendation with reasoning chain
  ```

  **Transparency:**
  - Developers see which agents agreed/disagreed
  - Full reasoning chain provided
  - Educational value for learning

  #### 3. Adaptive Severity Scoring

  **Dynamic Calculation:**
  ```python
  severity_score = base_severity * context_multipliers

  context_multipliers = {
      'project_type': {
          'medical': 2.0,
          'financial': 1.8,
          'web_public': 1.5,
          'internal_tool': 1.0
      },
      'code_location': {
          'public_api': 1.8,
          'authentication': 2.0,
          'data_processing': 1.5,
          'utility_function': 1.0
      },
      'historical_vulnerability': {
          'frequent_cve_pattern': 1.7,
          'known_bug_location': 1.5,
          'new_code': 1.0
      }
  }
  ```

  **Result:** Same vulnerability gets different priorities based on context.

  #### 4. Explainable Recommendations

  Each suggestion includes:
  - **Which agents contributed** (with agreement/disagreement)
  - **Why this matters** (impact analysis)
  - **How to fix it** (specific code changes)
  - **What you'll learn** (educational resources)
  - **Trade-offs considered** (what was sacrificed/preserved)

  #### 5. Continuous Learning Loop

  ```
  Developer Feedback
      ↓
  Track Accepted/Rejected Recommendations
      ↓
  Analyze Patterns
      ↓
  Update Agent Weights & Priorities
      ↓
  Improve Future Recommendations
  ```

  **Learning Dimensions:**
  - Team-specific coding preferences
  - Risk tolerance levels
  - Performance vs. security trade-off preferences
  - Common false positives for reduction

  #### 6. Holistic Code Quality

  **Single-Dimensional Tools:**
  - SonarQube: Focuses on quality, basic security
  - Fortify: Security-only, ignores performance
  - CodeClimate: Maintainability-focused

  **CodeGuardian:**
  - ✅ Balances ALL dimensions simultaneously
  - ✅ Prevents single-dimensional optimization
  - ✅ Context-aware trade-offs
  - ✅ Educational feedback

  ---

  ## Related Work

  ### Paper 1: Agentic AI Survey (2025) ⭐
  **Tallam, K., et al. (2025).** "A Survey of Agentic AI and Cybersecurity: Challenges, Opportunities and Use-case Prototypes." *arXiv:2601.05293*.

  **Relevance:**
  - Multi-agent security systems architecture
  - Autonomous defense workflows
  - Agent coordination protocols for SOC automation

  **How We Use It:**
  - Agent communication protocols
  - Security-specific agent design
  - Autonomous decision-making frameworks

  ---

  ### Paper 2: LLM Vulnerability Detection Survey (2025) ⭐
  **Sheng, Z., Chen, Z., Gu, S., Huang, H., Gu, G., & Huang, J. (2025).** "LLMs in Software Security: A Survey of Vulnerability Detection Techniques and Insights." *ACM Computing Surveys*. arXiv:2502.07049.

  **Relevance:**
  - Comprehensive survey of 80+ papers
  - LLM model architectures for security
  - Fine-tuning strategies
  - DARPA AI Cyber Challenge 2024 insights

  **How We Use It:**
  - Security Agent architecture
  - Vulnerability detection patterns
  - Model selection criteria
  - Evaluation metrics

  ---

  ### Paper 3: AI-Powered Code Review (2024)
  **Rasheed, Z., et al. (2024).** "AI-powered Code Review with LLMs: Early Results." *arXiv:2404.18496*.

  **Relevance:**
  - Multi-agent LLM system with specialized agents
  - Coordinated interaction for meaningful outcomes
  - Developer sentiment analysis

  **How We Use It:**
  - Multi-agent coordination patterns
  - Developer feedback integration
  - System architecture inspiration

  ---

  ### Paper 4: Industrial Code Review Study (2024)
  **Cihan, U., et al. (2024).** "Automated Code Review In Practice." *arXiv:2412.18531*.

  **Relevance:**
  - Industrial study: 238 practitioners, 4,335 pull requests
  - 73.8% automated comment resolution rate
  - Real-world validation metrics

  **How We Use It:**
  - Evaluation metrics design
  - Developer acceptance criteria
  - False positive rate targets
  - Industry benchmarks

  ---

  ### Paper 5: Code Review Benchmarking (2024)
  **Yang, Z., et al. (2024).** "Benchmarking and Studying the LLM-based Code Review." *arXiv:2509.01494*.

  **Relevance:**
  - SWR-Bench: 1,000 real-world PRs
  - Multi-review aggregation strategy
  - LLM-as-judge evaluation framework

  **How We Use It:**
  - Multi-agent consensus mechanism
  - Evaluation dataset design
  - Aggregation strategies

  ---

  ### Paper 6: Resource-Efficient LLM Review (2023)
  **Lu, J., Yu, L., Li, X., Yang, L., & Zuo, C. (2023).** "LLaMA-Reviewer: Advancing Code Review Automation with Large Language Models through Parameter-Efficient Fine-Tuning." *IEEE ISSRE 2023*, pp. 647–658.

  **Relevance:**
  - Resource-efficient implementation (<1% trainable parameters)
  - LLaMA-based approach
  - Budget-conscious fine-tuning methodology

  **How We Use It:**
  - Local model optimization
  - Parameter-efficient fine-tuning
  - Cost reduction strategies

  ---

  ## Target Venues

  ### Primary Target
  **IEEE International Symposium on Software Reliability Engineering (ISSRE)**
  - **Tier:** 1 (CORE Rank A)
  - **Acceptance Rate:** ~25%
  - **Why:** Perfect fit for multi-agent reliability analysis
  - **Deadline:** Typically May/June for October conference
  - **Proceedings:** IEEE Xplore

  ### Alternative Targets

  #### 1. ACM SIGSOFT FSE Workshop on AI for Software Engineering
  - **Why:** Novel AI application in SE
  - **Acceptance Rate:** ~30%
  - **Proceedings:** ACM Digital Library

  #### 2. IEEE/ACM International Conference on Software Engineering (ICSE)
  - **Tier:** Top tier (CORE Rank A*)
  - **Acceptance Rate:** ~20%
  - **Why:** Flagship SE conference
  - **Timeline:** Longer preparation needed

  #### 3. NeurIPS Workshop on AI for Software Engineering
  - **Why:** Multi-agent learning aspects
  - **Acceptance Rate:** ~35%
  - **Proceedings:** NeurIPS Workshop Track

  ### Journal Options (Extended Work)

  #### 1. ACM Transactions on Software Engineering and Methodology (TOSEM)
  - **Impact Factor:** 4.4
  - **Why:** Comprehensive multi-agent system
  - **Timeline:** 6-12 months review

  #### 2. Empirical Software Engineering (EMSE)
  - **Impact Factor:** 4.1
  - **Why:** Strong evaluation component
  - **Timeline:** 3-6 months review

  ### Top Conferences by Domain

  #### Software Engineering
  1. **ICSE** - International Conference on Software Engineering (A*)
  2. **FSE** - Foundations of Software Engineering (A*)
  3. **ISSRE** - Software Reliability Engineering (A)
  4. **ASE** - Automated Software Engineering (A)
  5. **MSR** - Mining Software Repositories (A)

  #### AI & Machine Learning
  1. **NeurIPS** - Neural Information Processing Systems (A*)
  2. **ICML** - International Conference on Machine Learning (A*)
  3. **ICLR** - International Conference on Learning Representations (A*)
  4. **AAAI** - Conference on Artificial Intelligence (A)
  5. **IJCAI** - International Joint Conference on AI (A)

  #### Security & Cybersecurity
  1. **IEEE S&P** - Security and Privacy (A*)
  2. **USENIX Security** - Security Symposium (A*)
  3. **CCS** - Computer and Communications Security (A*)
  4. **NDSS** - Network and Distributed System Security (A)
  5. **Oakland** - IEEE Security & Privacy (A*)

  ---

  ## Technical Stack

  ### Core Framework (FREE)

  #### Agent Orchestration
  **Primary: LangGraph**
  ```bash
  pip install langgraph langchain langchain-community
  ```
  - Graph-based multi-agent coordination
  - State management
  - Message passing between agents
  - Conditional routing

  **Alternative: CrewAI**
  ```bash
  pip install crewai
  ```
  - Simpler role-based framework
  - Built-in agent templates
  - Good for rapid prototyping

  ### Language Models (Local, FREE)

  #### Model Options

  **1. Llama 3.2 3B** (Recommended)
  ```bash
  ollama pull llama3.2:3b
  ```
  - **Size:** 2GB
  - **Use:** General analysis tasks
  - **Speed:** Fast on CPU (8GB RAM)

  **2. CodeLlama 7B** (Code-Specialized)
  ```bash
  ollama pull codellama:7b
  ```
  - **Size:** 3.8GB
  - **Use:** Code understanding and generation
  - **Speed:** Moderate on CPU (16GB RAM)

  **3. DeepSeek-Coder 6.7B**
  ```bash
  ollama pull deepseek-coder:6.7b
  ```
  - **Size:** 3.8GB
  - **Use:** Alternative code specialist
  - **Strength:** Multi-language support

  #### Model Serving
  **Ollama** (Recommended)
  ```bash
  # Windows
  winget install Ollama.Ollama

  # Run models locally
  ollama serve
  ```
  - Local inference
  - OpenAI-compatible API
  - GPU acceleration support
  - No API costs

  **Alternative: Groq API (FREE)**
  ```bash
  pip install groq
  ```
  - 30 requests/minute free tier
  - Fast inference (350 tokens/sec)
  - Llama 3, Mixtral models available

  ### Static Analysis Tools (All FREE)

  #### Security Analysis

  **Bandit** (Python Security)
  ```bash
  pip install bandit
  ```
  - OWASP Top 10 coverage
  - CWE mapping
  - Severity classification

  **Semgrep** (Multi-Language)
  ```bash
  pip install semgrep
  ```
  - Python, JavaScript, Java, C++, Go, Ruby
  - Custom rule writing
  - 2000+ security rules built-in

  #### Code Quality

  **Pylint** (Python)
  ```bash
  pip install pylint
  ```
  - PEP8 compliance
  - Code smell detection
  - Configurable rules

  **ESLint** (JavaScript/TypeScript)
  ```bash
  npm install -g eslint
  ```
  - Industry standard
  - Plugin ecosystem
  - Auto-fix capabilities

  **Radon** (Complexity Analysis)
  ```bash
  pip install radon
  ```
  - Cyclomatic complexity
  - Maintainability index
  - Raw metrics (LOC, comments)

  #### Testing Tools

  **Coverage.py** (Python)
  ```bash
  pip install coverage
  ```
  - Line coverage
  - Branch coverage
  - HTML reports

  **pytest** (Testing Framework)
  ```bash
  pip install pytest pytest-cov
  ```
  - Modern testing framework
  - Plugin system
  - Coverage integration

  ### Knowledge Bases (FREE)

  **CVE Database**
  ```python
  import requests
  response = requests.get('https://cveawg.mitre.org/api/cve/{CVE_ID}')
  ```
  - Common Vulnerabilities and Exposures
  - REST API access
  - Historical data

  **CWE Database**
  ```python
  # Download XML database
  wget https://cwe.mitre.org/data/xml/cwec_latest.xml.zip
  ```
  - Common Weakness Enumeration
  - Vulnerability patterns
  - Mitigation strategies

  **OWASP Database**
  - Top 10 Web Application Security Risks
  - Testing guides
  - Cheat sheets

  ### Development Stack

  **Core:**
  - **Python 3.11+** - Main language
  - **FastAPI** - REST API framework
  - **SQLite** - Local database (built-in)
  - **Docker** - Containerization
  - **Git/GitHub** - Version control

  **Frontend (Optional):**
  - **Streamlit** - Quick dashboard (`pip install streamlit`)
  - **Gradio** - ML demo interface (`pip install gradio`)

  **iOS App (Optional):**
  - **SwiftUI** - Native iOS interface
  - **Swift Charts** - Data visualization
  - **Xcode** - IDE (free on Mac)

  ### Project Structure
  ```
  CodeGuardian/
  ├── agents/
  │   ├── __init__.py
  │   ├── base_agent.py
  │   ├── security_agent.py
  │   ├── quality_agent.py
  │   ├── performance_agent.py
  │   ├── coverage_agent.py
  │   ├── orchestrator_agent.py
  │   ├── verification_agent.py
  │   └── review_agent.py
  ├── analyzers/
  │   ├── __init__.py
  │   ├── bandit_analyzer.py
  │   ├── builtin_analyzer.py
  │   ├── coverage_analyzer.py
  │   ├── eslint_analyzer.py
  │   ├── pylint_analyzer.py
  │   ├── radon_analyzer.py
  │   ├── semgrep_analyzer.py
  ├── auth/
  │   ├── dependencies.py
  │   ├── oauth.py
  │   ├── router.py
  │   └── security.py
  ├── core/
  │   ├── analysis_runner.py
  │   ├── context.py
  │   └── issue.py
  ├── db/
  │   ├── base.py
  │   ├── crud.py
  │   └── models.py
  ├── llm/
  │   ├── llm_interface.py
  │   ├── groq_client.py
  │   └── explanation_engine.py
  ├── frontend/
  │   ├── src/
  │   ├── public/
  │   ├── package.json
  │   └── vite.config.js
  ├── tests/
  │   └── ...
  ├── config/
  │   └── config.yaml
  ├── docs/
  │   └── ...
  ├── reports/
  │   └── *_report.json
  ├── app.py
  ├── main.py
  ├── requirements.txt
  ├── README.md
  ├── claude.md
  └── project.md
  ```

  ---

  ## Implementation Timeline

  ### 18-Week Detailed Plan

  #### Phase 1: Setup & Foundation (Weeks 1-3)

  **Week 1: Environment Setup**
  - [ ] Install Python 3.11+, Git, Docker
  - [ ] Set up Ollama + download Llama 3.2 3B
  - [ ] Install static analysis tools (Bandit, Semgrep, Pylint, Radon)
  - [ ] Create project structure
  - [ ] Set up virtual environment
  - [ ] Configure LangGraph basics
  - [ ] Write initial README

  **Week 2: Security & Performance Agents**
  - [ ] Implement Security Auditor Agent
    - Bandit integration
    - Semgrep rule configuration
    - CVE database connection
    - OWASP Top 10 mapping
  - [ ] Implement Performance Analyzer Agent
    - Radon complexity integration
    - Memory leak pattern detection
    - N+1 query detection
    - Caching opportunity identification
  - [ ] Unit tests for both agents

  **Week 3: Quality, Testing, Verification Foundations**
  - [ ] Implement Code Quality Agent
    - Pylint integration
    - Style guide enforcement
    - Code smell detection
  - [ ] Implement Test Coverage Agent
    - Coverage.py integration
    - Gap analysis logic
    - Test suggestion generation
  - [ ] Implement Verification Agent foundations
    - Verification status model (confirmed/likely/uncertain/false_positive)
    - Confidence scoring logic
    - Evidence capture schema
  - [ ] Unit tests for all three agents

  **Deliverable:** 4 specialist agents + verification/review foundations

  ---

  #### Phase 2: Core Implementation (Weeks 4-8)

  **Week 4: Agent Communication Protocol**
  - [ ] Design message format (JSON schema)
  - [ ] Implement agent-to-orchestrator messaging
  - [ ] Create shared state management
  - [ ] Implement parallel execution framework
  - [ ] Add logging and monitoring

  **Week 5: Message Passing & Coordination**
  - [ ] Build LangGraph workflow
  - [ ] Implement agent registration system
  - [ ] Create result aggregation logic
  - [ ] Add timeout handling
  - [ ] Write integration tests

  **Week 6: Orchestrator Agent - Part 1**
  - [ ] Implement basic orchestration logic
  - [ ] Create conflict detection algorithm
  - [ ] Build severity scoring system
  - [ ] Add context extraction
  - [ ] Implement report generation

  **Week 7: Orchestrator Agent - Part 2**
  - [ ] Implement debate mechanism
  - [ ] Create consensus building algorithm
  - [ ] Add evidence-based reasoning
  - [ ] Build decision tree logic
  - [ ] Write comprehensive tests

  **Week 8: Integration & Testing**
  - [ ] End-to-end workflow testing
  - [ ] Fix integration bugs
  - [ ] Performance optimization
  - [ ] Add error handling
  - [ ] Documentation updates

  **Deliverable:** Multi-agent system with basic coordination and conflict resolution

  ---

  #### Phase 3: Intelligence & Learning (Weeks 9-12)

  **Week 9: Context-Aware Prioritization**
  - [ ] Implement project type detection
  - [ ] Create context multiplier system
  - [ ] Add code location analysis
  - [ ] Build adaptive severity scoring
  - [ ] Test on different project types

  **Week 10: Advanced Debate Mechanism**
  - [ ] Implement structured debate protocol
  - [ ] Create evidence presentation format
  - [ ] Add historical data integration
  - [ ] Build argument weighting system
  - [ ] Test conflict resolution scenarios

  **Week 11: Learning Loop Implementation**
  - [ ] Create feedback collection system
  - [ ] Implement SQLite learning database
  - [ ] Build pattern recognition for accepted/rejected recommendations
  - [ ] Add agent weight adjustment algorithm
  - [ ] Create learning analytics

  **Week 12: Integration Testing & Refinement**
  - [ ] End-to-end testing with learning enabled
  - [ ] Test on 50+ code samples
  - [ ] Measure improvement over iterations
  - [ ] Bug fixes and optimization
  - [ ] Performance tuning

  **Deliverable:** Intelligent system that learns from feedback and makes context-aware decisions

  ---

  #### Phase 4: Testing & Evaluation (Weeks 13-15)

  **Week 13: Benchmark Testing**
  - [ ] Download Juliet Test Suite (NIST)
  - [ ] Download OWASP Benchmark
  - [ ] Run system on benchmark datasets
  - [ ] Calculate metrics:
    - Detection rate (recall)
    - Precision
    - F1-score
    - False positive rate
    - Analysis time
  - [ ] Compare with baseline tools (SonarQube, single LLM)
  - [ ] Document results

  **Week 14: Real-World Testing**
  - [ ] Test on Django repository
  - [ ] Test on Flask repository
  - [ ] Test on React repository
  - [ ] User study with 5-10 developers
  - [ ] Collect feedback surveys
  - [ ] Measure developer acceptance rate

  **Week 15: Optimization & Bug Fixes**
  - [ ] Address performance bottlenecks
  - [ ] Reduce false positives based on feedback
  - [ ] Optimize LLM prompts
  - [ ] Improve report formatting
  - [ ] Final integration testing

  **Deliverable:** Fully tested system with comprehensive evaluation metrics

  ---

  #### Phase 5: Polish & Presentation (Weeks 16-18)

  **Week 16: Documentation & Code Cleanup**
  - [ ] Write comprehensive README
  - [ ] Create architecture documentation
  - [ ] Write API reference
  - [ ] Add code comments
  - [ ] Create user guide
  - [ ] Write deployment guide
  - [ ] Create demo scripts

  **Week 17: Demo & Presentation Preparation**
  - [ ] Create presentation slides (30-40 slides)
  - [ ] Prepare live demo scenarios
  - [ ] Record backup video demo
  - [ ] Create visualization of agent debates
  - [ ] Prepare Q&A responses
  - [ ] Practice presentation (3x)

  **Week 18: Final Submission**
  - [ ] Final code review
  - [ ] Final testing
  - [ ] Prepare submission materials
  - [ ] Create project poster (if required)
  - [ ] Final presentation delivery
  - [ ] Submit all deliverables

  **Deliverable:** Complete project with polished presentation and documentation

  ---

  ## Evaluation Plan

  ### Datasets for Testing

  #### 1. Juliet Test Suite (NIST)
  - **Size:** 86,000+ test cases
  - **Coverage:** 118 CWE categories
  - **Languages:** C/C++, Java
  - **Use:** Ground truth for vulnerability detection

  **Setup:**
  ```bash
  wget https://samate.nist.gov/SARD/test-suites/juliet/Juliet_Test_Suite_v1.3_for_C_Cpp.zip
  unzip Juliet_Test_Suite_v1.3_for_C_Cpp.zip
  ```

  #### 2. OWASP Benchmark
  - **Size:** 2,740 test cases
  - **Coverage:** OWASP Top 10
  - **Languages:** Java
  - **Use:** Web application security testing

  **Setup:**
  ```bash
  git clone https://github.com/OWASP/Benchmark.git
  cd Benchmark
  mvn compile
  ```

  #### 3. CWE-125 Dataset
  - **Focus:** Buffer overflow vulnerabilities
  - **Size:** 500+ examples
  - **Use:** Specific vulnerability class testing

  #### 4. SARD (Software Assurance Reference Dataset)
  - **Size:** 170,000+ programs
  - **Coverage:** Various vulnerability types
  - **Use:** Comprehensive testing

  #### 5. Real-World Repositories
  - **Django** (Python web framework)
  - **Flask** (Python microframework)
  - **React** (JavaScript library)
  - **Express.js** (Node.js framework)
  - **FastAPI** (Python API framework)

  ### Evaluation Metrics

  #### Primary Metrics

  **1. Detection Rate (Recall)**
  ```python
  detection_rate = true_positives / (true_positives + false_negatives)
  ```
  - **Target:** >90%
  - **Measures:** How many real vulnerabilities we find

  **2. Precision**
  ```python
  precision = true_positives / (true_positives + false_positives)
  ```
  - **Target:** >80%
  - **Measures:** How many flagged issues are real

  **3. F1-Score**
  ```python
  f1_score = 2 * (precision * recall) / (precision + recall)
  ```
  - **Target:** >0.85
  - **Measures:** Balance between precision and recall

  **4. False Positive Rate**
  ```python
  fpr = false_positives / (false_positives + true_negatives)
  ```
  - **Target:** <15%
  - **Measures:** Percentage of incorrect warnings

  #### Secondary Metrics

  **5. Analysis Time**
  - **Metric:** Seconds per 1000 lines of code
  - **Target:** <120 seconds (2 minutes)

  **6. Agent Agreement Rate**
  ```python
  agreement_rate = (agreements / total_decisions) * 100
  ```
  - **Target:** >85% consensus on critical issues

  **7. Developer Acceptance Rate**
  ```python
  acceptance_rate = (accepted_recommendations / total_recommendations) * 100
  ```
  - **Target:** >70%
  - **Method:** User study with developers

  **8. Severity Accuracy**
  ```python
  severity_accuracy = correct_severity_assignments / total_issues
  ```
  - **Target:** >80%
  - **Measures:** How well we prioritize issues

  **9. Learning Improvement**
  ```python
  improvement_rate = (accuracy_after_100_reviews - initial_accuracy) / initial_accuracy
  ```
  - **Target:** >15% improvement
  - **Measures:** System learning effectiveness

  ### Baseline Comparisons

  **Compare Against:**

  1. **SonarQube** (industry standard)
    - Metrics: Detection rate, false positives
    
  2. **Bandit alone** (single-tool baseline)
    - Metrics: Coverage comparison
    
  3. **Single LLM agent** (GPT-4 or Claude)
    - Metrics: Context awareness, multi-dimensional analysis
    
  4. **Human expert reviews** (gold standard)
    - Metrics: Agreement rate, time efficiency

  ### Evaluation Protocol

  **Phase 1: Automated Testing**
  ```bash
  # Run on Juliet Test Suite
  python benchmark/juliet_test.py --suite=CWE-89 --output=results/juliet.json

  # Run on OWASP Benchmark
  python benchmark/owasp_test.py --output=results/owasp.json

  # Calculate metrics
  python benchmark/calculate_metrics.py --results=results/
  ```

  **Phase 2: Real-World Testing**
  ```bash
  # Test on real repositories
  python benchmark/real_world_test.py --repo=django/django --commits=100

  # Generate report
  python benchmark/generate_report.py --output=results/real_world.pdf
  ```

  **Phase 3: User Study**
  - **Participants:** 10 developers (mix of junior/senior)
  - **Tasks:** Review 20 code samples with CodeGuardian
  - **Metrics:** Time saved, acceptance rate, satisfaction survey
  - **Duration:** 2 weeks

  ### Success Criteria

  **Minimum Viable Product (MVP):**
  - ✅ All 6 agents working
  - ✅ Basic orchestration and conflict resolution
  - ✅ Detection rate >75% on Juliet
  - ✅ Precision >70%
  - ✅ Analysis time <3 minutes per file

  **Full Success:**
  - ✅ Detection rate >90%
  - ✅ Precision >80%
  - ✅ F1-Score >0.85
  - ✅ Developer acceptance >70%
  - ✅ Learning improvement >15%
  - ✅ Outperforms single-tool baselines

  **Stretch Goals:**
  - 🎯 Detection rate >95%
  - 🎯 False positive rate <10%
  - 🎯 Analysis time <90 seconds
  - 🎯 Multi-language support (Python + JavaScript)
  - 🎯 Real-time IDE integration

  ---

  ## Team Roles

  ### 3-Person Team Distribution

  #### Member 1: Backend & Systems Lead
  **Primary Responsibilities:**
  - Agent orchestration and coordination (LangGraph)
  - Orchestrator Agent implementation
  - Conflict resolution mechanism
  - System architecture design
  - Multi-agent communication protocol
  - Performance optimization
  - Database design (SQLite)

  **Weekly Tasks:**
  - Week 1: Environment setup, LangGraph learning
  - Week 2-3: Orchestrator foundation
  - Week 4-8: Agent coordination, debate mechanism
  - Week 9-12: Context-aware prioritization
  - Week 13-15: Integration testing, optimization
  - Week 16-18: Documentation, demo

  **Skills Needed:**
  - Strong Python
  - System design
  - Distributed systems knowledge
  - LangGraph/LangChain

  ---

  #### Member 2: Security & Analysis Lead
  **Primary Responsibilities:**
  - Security Auditor Agent implementation
  - Verification Agent implementation
  - CVE/CWE database integration
  - Vulnerability detection logic
  - Correctness verification heuristics and confidence scoring
  - Security pattern library
  - Benchmark testing (Juliet, OWASP)

  **Weekly Tasks:**
  - Week 1: Bandit, Semgrep setup
  - Week 2: Security Agent development
  - Week 3: Verification Agent development
  - Week 4-8: CVE database integration, verification tuning
  - Week 9-12: Advanced vulnerability detection
  - Week 13-15: Security-focused evaluation
  - Week 16-18: Security documentation

  **Skills Needed:**
  - Security knowledge
  - Machine learning basics
  - Pattern recognition
  - Python, scikit-learn

  ---

  #### Member 3: Quality & Testing Lead
  **Primary Responsibilities:**
  - Code Quality Agent implementation
  - Test Coverage Agent implementation
  - Performance Analyzer Agent implementation
  - Static analysis tool integration (Pylint, ESLint, Radon)
  - Evaluation metrics and testing
  - User study coordination
  - Dashboard/UI (optional)

  **Weekly Tasks:**
  - Week 1: Static analysis tools setup
  - Week 2: Performance Analyzer development
  - Week 3: Quality & Test agents development
  - Week 4-8: Tool integration, metrics collection
  - Week 9-12: Quality improvement algorithms
  - Week 13-15: Comprehensive testing, user study
  - Week 16-18: User guide, demo preparation

  **Skills Needed:**
  - Testing expertise
  - Code quality knowledge
  - UI development (optional)
  - Python, pytest

  ---

  ### Shared Responsibilities

  **All Team Members:**
  - Weekly team meetings (1-2 hours)
  - Code reviews (rotate reviewer)
  - Documentation
  - Testing
  - Presentation preparation
  - Research paper reading

  **Communication:**
  - **Slack/Discord** - Daily updates
  - **GitHub** - Code collaboration
  - **Notion/Trello** - Task tracking
  - **Weekly meetings** - Progress sync

  **Code Review Process:**
  1. Create feature branch
  2. Submit pull request
  3. Another member reviews
  4. Address comments
  5. Merge to main

  ---

  ## Success Metrics

  ### Technical Metrics

  #### Detection Performance
  - ✅ **Vulnerability Detection Rate:** >90%
  - ✅ **Precision:** >80%
  - ✅ **F1-Score:** >0.85
  - ✅ **False Positive Rate:** <15%

  #### Efficiency
  - ✅ **Analysis Time:** <2 minutes per file (1000 LOC)
  - ✅ **Agent Consensus:** >85% agreement on critical issues
  - ✅ **Memory Usage:** <4GB RAM

  #### Learning
  - ✅ **Improvement Rate:** >15% accuracy gain after 100 reviews
  - ✅ **Adaptation Speed:** Measurable change within 20 reviews

  ### User Experience Metrics

  #### Developer Satisfaction
  - ✅ **Recommendation Acceptance:** >70%
  - ✅ **Time Saved:** 30-50% reduction in review time
  - ✅ **Satisfaction Score:** >4/5 in user study

  #### Usability
  - ✅ **Report Clarity:** >80% developers understand reasoning
  - ✅ **False Positive Annoyance:** <20% of developers report frustration
  - ✅ **Learning Value:** >70% developers report learning something new

  ### Research Contribution Metrics

  #### Novelty
  - ✅ Multi-agent debate mechanism (first of its kind)
  - ✅ Context-aware conflict resolution
  - ✅ Continuous learning from developer feedback

  #### Publication Readiness
  - ✅ Complete evaluation on standard benchmarks
  - ✅ Comparison with state-of-the-art tools
  - ✅ User study with 10+ developers
  - ✅ Reproducible results

  #### Impact
  - ✅ Open-source release (GitHub stars target: 100+)
  - ✅ Real-world usability (at least 1 team adopts it)
  - ✅ Educational value (used in teaching)

  ### Deliverables Checklist

  **Code:**
  - [ ] Complete multi-agent system (5000+ LOC)
  - [ ] Comprehensive test suite (>80% coverage)
  - [ ] Documentation (architecture, API, user guide)
  - [ ] Docker deployment setup
  - [ ] Example usage scripts

  **Evaluation:**
  - [ ] Benchmark results (Juliet, OWASP, real-world)
  - [ ] Comparison with baselines
  - [ ] User study results
  - [ ] Performance analysis

  **Presentation:**
  - [ ] 30-minute presentation slides
  - [ ] Live demo (3-5 scenarios)
  - [ ] Video backup demo
  - [ ] Agent debate visualization
  - [ ] Q&A preparation

  **Documentation:**
  - [ ] Technical report (15-20 pages)
  - [ ] README with quick start
  - [ ] API documentation
  - [ ] User guide
  - [ ] Architecture diagrams

  **Optional:**
  - [ ] Conference paper draft (IEEE ISSRE format)
  - [ ] Poster presentation
  - [ ] iOS dashboard app

  ---

  ## Quick Start Guide

  ### Prerequisites
  - **OS:** Windows 10/11, macOS, Linux
  - **RAM:** 8GB minimum, 16GB recommended
  - **Storage:** 10GB free space
  - **Python:** 3.11 or higher
  - **Git:** Latest version

  ### Installation (Windows)

  ```bash
  # 1. Clone repository
  git clone https://github.com/yourusername/CodeGuardian.git
  cd CodeGuardian

  # 2. Create virtual environment
  python -m venv venv
  venv\Scripts\activate

  # 3. Install Python dependencies
  pip install -r requirements.txt

  # 4. Install Ollama (Language Models)
  winget install Ollama.Ollama

  # 5. Pull models
  ollama pull llama3.2:3b
  ollama pull codellama:7b

  # 6. Install static analysis tools
  pip install bandit semgrep pylint radon coverage pytest

  # 7. Download CVE database
  python scripts/download_cve_db.py

  # 8. Run tests
  pytest tests/

  # 9. Start the system
  python main.py --file examples/test_code.py
  ```

  ### First Analysis

  ```bash
  # Analyze a single file
  python main.py --file path/to/your_code.py

  # Analyze a directory
  python main.py --dir path/to/project/

  # Generate detailed report
  python main.py --file test.py --output report.html

  # Enable learning mode
  python main.py --file test.py --learn
  ```

  ### Expected Output

  ```
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  🔍 CodeGuardian Multi-Agent Analysis
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  File: test.py (237 lines)
  Analysis Time: 47 seconds

  🔴 CRITICAL Issues: 2
  🟡 HIGH Issues: 5
  🟢 MEDIUM Issues: 8
  ⚪ LOW Issues: 12

  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  🔴 CRITICAL: SQL Injection Vulnerability
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Location: Line 45, process_user_data()
  Agents: Security (CRITICAL), Verification (confirmed)

  [Detailed recommendation...]

  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  View full report: report.html
  ```

  ### Configuration

  Edit `config/config.yaml`:

  ```yaml
  # Model Configuration
  model:
    name: "llama3.2:3b"
    temperature: 0.3
    max_tokens: 2048

  # Agent Settings
  agents:
    security:
      enabled: true
      severity_threshold: "MEDIUM"
    performance:
      enabled: true
      complexity_threshold: 10
    quality:
      enabled: true
      min_score: 7.0

  # Project Context
  project:
    type: "web_application"  # Options: web_application, embedded_system, medical_device, internal_tool
    criticality: "high"       # Options: low, medium, high, critical
  ```

  ---

  ## Cost Breakdown

  ### Total Project Cost: $0 - $30

  #### Hardware: $0
  - ✅ Personal laptop (existing)
  - ✅ University compute cluster (free)
  - ✅ Google Colab free tier (optional)

  #### Software & Tools: $0
  - ✅ Python, Git, Docker (free)
  - ✅ LangGraph, LangChain (free)
  - ✅ Ollama (free)
  - ✅ Llama models (free)
  - ✅ All static analysis tools (free)
  - ✅ CVE/CWE databases (free)
  - ✅ VS Code (free)

  #### Optional API Costs: $0 - $30
  - **Groq API (Free Tier):** $0
    - 30 requests/minute
    - Unlimited free tier
    - Recommended option
    
  - **Claude API (Optional):** $10-20
    - Only if you want Claude-quality synthesis
    - Not necessary for core functionality

  #### Development: $0
  - ✅ GitHub (free)
  - ✅ Documentation tools (free)
  - ✅ Testing frameworks (free)

  ### Recommended: $0 Configuration

  ```
  ✓ Use Ollama for all LLM inference (local)
  ✓ Use Groq free tier for any cloud needs
  ✓ Run on personal laptop or university cluster
  ✓ All tools are open-source
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  TOTAL: $0
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  ```

  ---

  ## Risk Mitigation

  | Risk | Impact | Probability | Mitigation |
  |------|--------|-------------|------------|
  | Agent coordination complexity | High | Medium | Use proven LangGraph framework, start simple |
  | Model performance insufficient | High | Low | Multiple model options (Llama, CodeLlama, DeepSeek) |
  | False positive rate too high | Medium | Medium | Learning loop + human feedback, iterative tuning |
  | Evaluation dataset access | Low | Low | All datasets publicly available |
  | Time constraints | High | Medium | Modular development, MVP at week 12 |
  | Team member availability | Medium | Low | Clear role separation, regular check-ins |
  | University cluster unavailable | Low | Low | Everything runs on laptop (8GB RAM sufficient) |
  | API cost overruns | Low | Very Low | Use free Groq tier or fully local models |

  ---

  ## References

  ### Papers

  1. Tallam, K., et al. (2025). A Survey of Agentic AI and Cybersecurity. arXiv:2601.05293
  2. Sheng, Z., et al. (2025). LLMs in Software Security. arXiv:2502.07049
  3. Rasheed, Z., et al. (2024). AI-powered Code Review with LLMs. arXiv:2404.18496
  4. Cihan, U., et al. (2024). Automated Code Review In Practice. arXiv:2412.18531
  5. Yang, Z., et al. (2024). Benchmarking LLM-based Code Review. arXiv:2509.01494
  6. Lu, J., et al. (2023). LLaMA-Reviewer. IEEE ISSRE 2023

  ### Tools & Frameworks

  - LangGraph: https://langchain-ai.github.io/langgraph/
  - Ollama: https://ollama.ai
  - Bandit: https://bandit.readthedocs.io/
  - Semgrep: https://semgrep.dev/
  - OWASP: https://owasp.org/

  ### Datasets

  - Juliet Test Suite: https://samate.nist.gov/SARD/test-suites/juliet/
  - OWASP Benchmark: https://github.com/OWASP/Benchmark
  - CVE Database: https://cve.mitre.org/
  - CWE Database: https://cwe.mitre.org/

  ---

  ## Next Steps

  ### Immediate Actions (This Week)

  1. **Team Formation**
    - [ ] Finalize team of 3 members
    - [ ] Assign roles (Backend, Security, Quality)
    - [ ] Set up communication channels

  2. **Environment Setup**
    - [ ] Each member installs prerequisites
    - [ ] Clone repository
    - [ ] Install Ollama + models
    - [ ] Verify all tools work

  3. **Project Planning**
    - [ ] Create GitHub project board
    - [ ] Set up weekly meeting schedule
    - [ ] Review timeline and assign initial tasks

  4. **Research**
    - [ ] Each member reads 2 assigned papers
    - [ ] Discuss insights in first meeting
    - [ ] Identify key techniques to implement

  ### Week 1 Deliverables

  - ✅ Development environment ready
  - ✅ Project structure created
  - ✅ Basic LangGraph example running
  - ✅ Static analysis tools tested
  - ✅ Team roles finalized

  ---

  ## Contact & Support

  **Project Repository:** [GitHub Link TBD]

  **Documentation:** See `docs/` folder

  **Issues:** Use GitHub Issues for bug reports

  **Questions:** Create GitHub Discussion

  ---

  **Status:** 🚧 Active Development  
  **Last Updated:** March 26, 2026  
  **Version:** 1.0

  🚀 **Let's build CodeGuardian!**
