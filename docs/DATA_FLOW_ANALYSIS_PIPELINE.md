# CodeGuardian — Analysis Pipeline Data Flow

> Detailed step-by-step data flow for every phase of an analysis run.

---

## 1. Input Acquisition Phase

### 1.1 GitHub Repository Flow

```mermaid
sequenceDiagram
    participant U as User / Frontend
    participant API as FastAPI (app.py)
    participant GH as GitHubRepoAnalyzer
    participant FS as File System

    U->>API: POST /api/analyze/github {repo_url, groq_api_key?}
    API->>API: Validate URL (is_valid_github_url)
    API->>API: Resolve Groq API key (request → env)
    API->>GH: clone_repo(repo_url)
    GH->>FS: git clone --depth 1 → /tmp/codeguardian_repos/{name}
    GH-->>API: local_path
    API->>API: Create job_id (UUID4)
    API->>API: Initialize workflow phases (setup → analysis → report)
    API->>API: Store job in analysis_jobs dict
    API->>API: Launch background task (run_analysis_task)
    API-->>U: {job_id, status: "queued"}
```

### 1.2 File Upload Flow

```mermaid
sequenceDiagram
    participant U as User / Frontend
    participant API as FastAPI (app.py)
    participant FS as File System

    U->>API: POST /api/analyze/upload (multipart files + groq_api_key?)
    API->>API: Resolve Groq API key
    API->>FS: Save files → tempfile.mkdtemp("codeguardian_")
    API->>API: Create job_id, init workflow
    API->>API: Launch background task
    API-->>U: {job_id, status: "queued"}
```

### 1.3 CLI Flow

```mermaid
sequenceDiagram
    participant U as User
    participant CLI as main.py
    participant GH as GitHubRepoAnalyzer

    U->>CLI: python main.py [file|--repo URL] [--no-llm] [--max-files N]
    CLI->>CLI: Parse args (argparse)
    alt Single file
        CLI->>CLI: analyze_file(path, use_llm)
    else Repository
        CLI->>GH: clone_repo(url)
        GH-->>CLI: local_path
        CLI->>CLI: analyze_repository(url, use_llm, max_files)
    end
```

---

## 2. Context Detection Phase

```mermaid
flowchart TD
    A[File / Repo Path] --> B["ProjectContext.__init__(path)"]
    B --> C["_detect_languages(path)"]
    C --> D["Scan *.py, *.js, *.ts, *.java, *.go, etc."]
    D --> E["Count files per extension → languages[], primary_language"]
    B --> F["_detect_framework(path)"]
    F --> G{"Check for markers"}
    G -->|manage.py| H[Django]
    G -->|requirements.txt → flask| I[Flask]
    G -->|requirements.txt → fastapi| J[FastAPI]
    G -->|package.json → react| K[React]
    G -->|package.json → vue| L[Vue]
    G -->|package.json → express| M[Express]
    B --> N["_detect_project_type(path)"]
    N --> O{"Keyword scan in source"}
    O -->|hipaa, patient, medical_device| P[medical_device]
    O -->|payment, transaction, financial| Q[financial]
    O -->|default| R[web_application]
    B --> S["_detect_public_facing(path)"]
    S --> T{"Check first 10 files for api/route/endpoint/server/app"}
    T -->|found| U[is_public = True]
    T -->|not found| V[is_public = False]

    E & H & I & J & K & L & M & P & Q & R & U & V --> W["ProjectContext dataclass"]

    style W fill:#2d6,stroke:#333,color:#fff
```

### ProjectContext Output Schema

| Field | Type | Example Values |
|---|---|---|
| `project_path` | `str` | `"/tmp/codeguardian_repos/myapp"` |
| `project_type` | `str` | `web_application`, `financial`, `medical_device` |
| `criticality` | `str` | `low`, `medium`, `high`, `critical` |
| `is_public` | `bool` | `True` if web-facing patterns found |
| `data_sensitivity` | `str` | `low`, `medium`, `high` |
| `languages` | `list[str]` | `["python", "javascript", "typescript"]` |
| `primary_language` | `str` | `"python"` (most files) |
| `framework` | `str \| None` | `"fastapi"`, `"react"`, `None` |

---

## 3. Language Detection & File Discovery

```mermaid
flowchart TD
    A[Repository Path] --> B["GitHubRepoAnalyzer.get_source_files()"]
    B --> C["Walk repo with rglob('*')"]
    C --> D{"Excluded dir?"}
    D -->|Yes: .git, node_modules, venv, __pycache__, build, dist| E[Skip]
    D -->|No| F{"LanguageDetector.is_supported()?"}
    F -->|No| E
    F -->|Yes| G[Add to source_files list]
    G --> H["LanguageDetector.get_language_stats()"]
    H --> I["Return {lang: count} dict"]

    style G fill:#2d6,stroke:#333,color:#fff
```

### Supported Languages (16+)

| Language | Extensions | Security Tool | Quality Tool | Performance Tool | Coverage Tool |
|---|---|---|---|---|---|
| Python | `.py`, `.pyw`, `.pyx` | Bandit + Builtin | Pylint + Builtin | Radon + Builtin | Coverage.py |
| JavaScript | `.js`, `.mjs`, `.cjs` | Semgrep + Builtin | ESLint + Builtin | ESLint + Builtin | Jest / NYC |
| TypeScript | `.ts`, `.tsx` | Semgrep + Builtin | ESLint + Builtin | ESLint + Builtin | Jest / NYC |
| React/JSX | `.jsx` | Semgrep + Builtin | ESLint + Builtin | ESLint + Builtin | Jest |
| Java | `.java` | Semgrep + Builtin | Semgrep + Builtin | Semgrep + Builtin | JaCoCo |
| Go | `.go` | Semgrep + Builtin | Semgrep + Builtin | Semgrep + Builtin | go-test |
| Rust | `.rs` | Semgrep + Builtin | Clippy | Clippy | Tarpaulin |
| C++ | `.cpp`, `.cc`, `.hpp`, `.h` | Semgrep + Builtin | cppcheck | cppcheck | gcov |
| C | `.c`, `.h` | Semgrep + Builtin | cppcheck | cppcheck | gcov |
| C# | `.cs` | Semgrep + Builtin | Semgrep + Builtin | Semgrep + Builtin | dotnet test |
| Ruby | `.rb` | Semgrep + Builtin | Semgrep + Builtin | Semgrep + Builtin | SimpleCov |
| PHP | `.php` | Semgrep + Builtin | Semgrep + Builtin | Semgrep + Builtin | PHPUnit |
| Kotlin | `.kt` | Semgrep + Builtin | Semgrep + Builtin | Semgrep + Builtin | JaCoCo |
| Swift | `.swift` | Semgrep + Builtin | Semgrep + Builtin | Semgrep + Builtin | XCTest |
| Scala | `.scala` | Semgrep + Builtin | Semgrep + Builtin | Semgrep + Builtin | ScalaTest |
| Shell | `.sh`, `.bash` | Semgrep + Builtin | Semgrep + Builtin | — | — |

---

## 4. Agent Analysis Phase

### Sequential Agent Pipeline (Web API)

```mermaid
sequenceDiagram
    participant BG as Background Task
    participant SEC as SecurityAgent
    participant QAL as QualityAgent
    participant PERF as PerformanceAgent
    participant COV as TestCoverageAgent
    participant JOB as analysis_jobs[job_id]

    Note over BG: Progress: 20% → 85%

    loop For each source file
        BG->>SEC: analyze(file_path, context_dict)
        SEC-->>BG: {issues: [...], metrics: {...}}
        BG->>JOB: update_step("security", progress, issues count)
    end
    BG->>JOB: mark "security" completed

    loop For each source file
        BG->>QAL: analyze(file_path, context)
        QAL-->>BG: {issues: [...], metrics: {...}}
        BG->>JOB: update_step("quality", progress, issues count)
    end
    BG->>JOB: mark "quality" completed

    loop For each source file
        BG->>PERF: analyze(file_path, context)
        PERF-->>BG: {issues: [...], metrics: {...}}
        BG->>JOB: update_step("performance", progress, issues count)
    end
    BG->>JOB: mark "performance" completed

    loop For each source file
        BG->>COV: analyze(file_path, context)
        COV-->>BG: {issues: [...], metrics: {...}}
        BG->>JOB: update_step("coverage", progress, issues count)
    end
    BG->>JOB: mark "coverage" completed
```

### Single Agent Internal Flow (SecurityAgent Example)

```mermaid
flowchart TD
    A["analyze(file_path, context)"] --> B{"LanguageDetector.is_supported()?"}
    B -->|No| C["Return empty result"]
    B -->|Yes| D["Detect language ID"]
    D --> E{"File extension?"}
    E -->|.py| F["BanditAnalyzer.scan()"]
    E -->|Other + Semgrep available| G["SemgrepAnalyzer.scan()"]
    E -->|Other + No Semgrep| H[Skip tool scan]
    F & G & H --> I["BuiltinAnalyzer.scan_security(file, lang_id)"]
    I --> J["_convert_to_issues(raw_results)"]
    J --> K["Deduplicate by (type, line, msg[:60])"]
    K --> L{"CRITICAL or HIGH severity?"}
    L -->|Yes + LLM available| M["_generate_explanation()"]
    M --> N["_suggest_fix()"]
    N --> O["_assess_contextual_severity()"]
    L -->|No or No LLM| P[Keep raw issue]
    O & P --> Q["Return {agent, issues, metrics, llm_enhanced}"]

    style Q fill:#2d6,stroke:#333,color:#fff
```

### Agent Tool Selection Matrix

```mermaid
graph LR
    subgraph SecurityAgent
        S_PY["Python → Bandit + Builtin"]
        S_JS["JS/TS → Semgrep? + Builtin"]
        S_OT["Others → Semgrep? + Builtin"]
    end

    subgraph QualityAgent
        Q_PY["Python → Pylint + Builtin"]
        Q_JS["JS/TS → ESLint? + Builtin"]
        Q_OT["Others → Semgrep? + Builtin"]
    end

    subgraph PerformanceAgent
        P_PY["Python → Radon + Builtin"]
        P_OT["Others → Semgrep? + Builtin"]
    end

    subgraph TestCoverageAgent
        C_PY["Python → Coverage.py"]
        C_OT["Others → Static test-file detection"]
        C_IN["Rust/Go → Inline test check"]
    end
```

---

## 5. Issue Data Model

Every finding flows through the `Issue` dataclass. Here is its lifecycle:

```mermaid
stateDiagram-v2
    [*] --> RawDetection: Static analyzer output
    RawDetection --> IssueCreated: _convert_to_issues()
    IssueCreated --> Deduplicated: Check (type, line, msg) set
    Deduplicated --> LLMEnhanced: CRITICAL/HIGH + LLM available
    Deduplicated --> FinalIssue: LOW/MEDIUM or no LLM
    LLMEnhanced --> FinalIssue: explanation + fix_suggestion + contextual_severity
    FinalIssue --> Aggregated: Added to all_issues[]
    Aggregated --> Reported: ReportGenerator
    Reported --> [*]
```

### Issue Fields (Tiered)

| Tier | Field | Source | Description |
|---|---|---|---|
| **1 — Static** | `type` | Analyzer | E.g. `SQL_INJECTION`, `dangerous_eval` |
| 1 | `severity` | Analyzer | `CRITICAL`, `HIGH`, `MEDIUM`, `LOW` |
| 1 | `file_path` | Input | Absolute path to source file |
| 1 | `line_number` | Analyzer | 1-indexed line number |
| 1 | `code_snippet` | Analyzer / `_get_code_snippet()` | 5-line code context around issue |
| 1 | `tool_message` | Analyzer | Raw message from tool |
| 1 | `agent_name` | Agent | `SecurityAgent`, `QualityAgent`, etc. |
| 1 | `category` | Agent | `security`, `code_quality`, `performance`, `testing` |
| 1 | `confidence` | Analyzer | `HIGH`, `MEDIUM`, `LOW` (optional) |
| 1 | `cwe_id` | Bandit | Common Weakness Enumeration (optional) |
| 1 | `rule_id` | Analyzer | Tool-specific rule identifier |
| **2 — LLM** | `explanation` | GroqClient | Human-readable explanation |
| 2 | `fix_suggestion` | GroqClient | Corrected code snippet |
| 2 | `contextual_severity` | GroqClient | Adjusted severity for project context |
| 2 | `learning_resources` | ExplanationEngine | OWASP / CWE links |
| **3 — Orchestrator** | `final_priority` | — | Planned: priority after debate |
| 3 | `orchestrator_notes` | — | Planned: agent consensus notes |
| 3 | `debate_summary` | — | Planned: inter-agent debate record |

---

## 6. Progress Tracking & Polling (Web API)

```mermaid
sequenceDiagram
    participant FE as React Frontend
    participant API as FastAPI
    participant JOB as analysis_jobs dict
    participant BG as Background Task

    FE->>API: GET /api/jobs/{job_id} (poll every 1-2s)
    API->>JOB: Read job status
    JOB-->>API: {status, progress, current_step, workflow, results?}
    API-->>FE: JSON response

    Note over BG,JOB: BG updates JOB in-place during analysis

    BG->>JOB: update progress %, current_step, workflow step status
    BG->>JOB: push partial results (by_agent issue counts)

    Note over FE: Frontend renders pipeline visualization from workflow.phases[]
```

### Workflow State Machine

```mermaid
stateDiagram-v2
    [*] --> queued: Job created
    queued --> running: Background task starts
    running --> running: Progress updates (5→95%)
    running --> completed: All steps done (100%)
    running --> failed: Exception caught

    state running {
        [*] --> clone
        clone --> detect: Languages detected
        detect --> context: Context built
        context --> security: Agent scan starts
        security --> quality
        quality --> performance
        performance --> coverage
        coverage --> aggregate: Combine results
        aggregate --> generate: Build report
        generate --> [*]
    }
```

### Workflow Step Status Values

| Status | Meaning |
|---|---|
| `pending` | Not started yet |
| `running` | Currently executing (has `started_at` timestamp) |
| `completed` | Finished successfully (has `duration` in seconds) |
| `failed` | Error occurred |
| `skipped` | Not applicable |
