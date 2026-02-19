# CodeGuardian — Configuration & Severity Data Flow

> How configuration values propagate through the system and how severity scoring works.

---

## Configuration Sources

```mermaid
flowchart TD
    subgraph Sources["Configuration Sources"]
        ENV[".env file<br/>(GROQ_API_KEY, LLM_MODEL)"]
        YAML["config/config.yaml"]
        REQ["HTTP Request body"]
        CLI_ARGS["CLI arguments<br/>(--no-llm, --max-files)"]
    end

    ENV -->|"load_dotenv()"| APP["app.py / main.py"]
    YAML -.->|"reference (not auto-loaded)"| APP
    REQ -->|"POST body"| APP
    CLI_ARGS -->|"argparse"| APP

    APP --> GRQ["GroqClient(api_key, model)"]
    APP --> AGENTS["Agent initialization"]
    APP --> CTX["ProjectContext detection"]
```

---

## config.yaml Structure

```mermaid
graph TD
    CFG["config.yaml"] --> LLM["llm"]
    CFG --> AGT["agents"]
    CFG --> ANA["analysis"]
    CFG --> SEV["severity_multipliers"]
    CFG --> ORC["orchestrator"]
    CFG --> RPT["report"]

    LLM --> L1["provider: groq"]
    LLM --> L2["model: llama-3.2-90b-text-preview"]
    LLM --> L3["temperature: 0.3"]
    LLM --> L4["max_tokens: 500"]
    LLM --> L5["timeout: 30"]

    AGT --> A_SEC["security: enabled, tools=[bandit,semgrep], threshold=MEDIUM"]
    AGT --> A_QAL["quality: enabled, tools=[pylint], min_score=7.0"]
    AGT --> A_PERF["performance: enabled, tools=[radon], complexity_threshold=10"]
    AGT --> A_COV["test_coverage: enabled, tools=[coverage], min_coverage=80"]

    ANA --> AN1["mode: full | incremental | quick"]
    ANA --> AN2["parallel_agents: true"]
    ANA --> AN3["max_file_size: 10000 lines"]
    ANA --> AN4["timeout: 120s"]
    ANA --> AN5["skip_patterns: tests, venv, node_modules, *.min.js"]

    SEV --> SP["project_type multipliers"]
    SEV --> SL["code_location multipliers"]
    SEV --> SD["data_sensitivity multipliers"]
```

---

## Severity Scoring Data Flow

### Base Severity Assignment

```mermaid
flowchart TD
    A["Static Analyzer Output"] --> B{"Source tool?"}
    B -->|Bandit| C["Uses Bandit's issue_severity<br/>(CRITICAL/HIGH/MEDIUM/LOW)"]
    B -->|Pylint| D["Maps pylint category:<br/>error→HIGH, warning→MEDIUM, convention→LOW"]
    B -->|Radon| E["Maps complexity rank:<br/>C→LOW, D→MEDIUM, E→HIGH, F→CRITICAL"]
    B -->|ESLint| F["Maps eslint severity:<br/>1→LOW, 2→MEDIUM"]
    B -->|Semgrep| G["Uses Semgrep's severity level"]
    B -->|Builtin| H["Hardcoded per pattern definition"]

    C & D & E & F & G & H --> I["Issue.severity = base severity"]
```

### Contextual Severity Adjustment (LLM)

```mermaid
flowchart TD
    A["Issue with base severity"] --> B{"LLM available + CRITICAL/HIGH?"}
    B -->|No| C["severity stays as-is"]
    B -->|Yes| D["SecurityAgent._assess_contextual_severity()"]
    D --> E["LLM prompt includes:<br/>- issue type & severity<br/>- project_type<br/>- data_sensitivity"]
    E --> F{"LLM response?"}
    F -->|"UPGRADE"| G["severity + 1 level"]
    F -->|"DOWNGRADE"| H["severity - 1 level"]
    F -->|"KEEP"| I["severity unchanged"]
    G & H & I --> J["Issue.contextual_severity = adjusted"]
```

### Severity Multiplier System (config.yaml)

```mermaid
graph LR
    subgraph project_type
        PT1["medical_device: ×3.0"]
        PT2["financial: ×2.5"]
        PT3["web_public: ×1.8"]
        PT4["web_internal: ×1.3"]
        PT5["internal_tool: ×1.0"]
    end

    subgraph code_location
        CL1["authentication: ×2.5"]
        CL2["authorization: ×2.5"]
        CL3["public_api: ×2.0"]
        CL4["data_processing: ×1.8"]
        CL5["database_query: ×1.8"]
        CL6["utility: ×1.0"]
    end

    subgraph data_sensitivity
        DS1["health: ×3.0"]
        DS2["pii: ×2.5"]
        DS3["financial: ×2.3"]
        DS4["public: ×1.0"]
    end
```

---

## Agent Initialization Flow

```mermaid
flowchart TD
    A["Entry point (app.py / main.py)"] --> B["Resolve API key"]
    B --> C{"API key available?"}
    C -->|Yes| D["GroqClient(api_key)"]
    C -->|No| E["llm_client = None"]
    D --> F["use_llm = True"]
    E --> G["use_llm = False"]
    
    F & G --> H["SecurityAgent(groq_api_key, use_llm, llm_client)"]
    F & G --> I["QualityAgent(groq_api_key, llm_client, use_llm)"]
    F & G --> J["PerformanceAgent(groq_api_key, llm_client, use_llm)"]
    F & G --> K["TestCoverageAgent(groq_api_key, llm_client, use_llm)"]

    H --> H1["self.bandit = BanditAnalyzer()"]
    H --> H2["self.builtin = BuiltinAnalyzer()"]
    H --> H3{"Semgrep importable?"}
    H3 -->|Yes| H4["self.semgrep = SemgrepAnalyzer()"]
    H3 -->|No| H5["self.has_semgrep = False"]
    
    I --> I1["self.pylint_analyzer = PylintAnalyzer()"]
    I --> I2["self.builtin = BuiltinAnalyzer()"]
    I --> I3{"ESLint importable?"}
    I3 -->|Yes| I4["self.eslint_analyzer = ESLintAnalyzer()"]
    I3 -->|No| I5["self.has_eslint = False"]
    I --> I6{"LLM client?"}
    I6 -->|Yes| I7["self.explanation_engine = ExplanationEngine(llm)"]
    I6 -->|No| I8["self.explanation_engine = None"]
    
    J --> J1["self.radon_analyzer = RadonAnalyzer()"]
    J --> J2["self.builtin = BuiltinAnalyzer()"]
    
    K --> K1["self.analyzer = CoverageAnalyzer()"]
```

---

## Issue Category Assignment

Each agent assigns a fixed category to all its issues:

```mermaid
graph LR
    SEC["SecurityAgent"] -->|"category='security'"| ISS1["Issue"]
    QAL["QualityAgent"] -->|"category='code_quality'"| ISS2["Issue"]
    PERF["PerformanceAgent"] -->|"category='performance'"| ISS3["Issue"]
    COV["TestCoverageAgent"] -->|"category='testing'"| ISS4["Issue"]
```

### Report Aggregation by Category

```mermaid
flowchart LR
    A["all_issues[]"] --> B["ReportGenerator._agent_bucket()"]
    B --> C{"agent_name contains..."}
    C -->|"'security'"| D["agent_security count"]
    C -->|"'quality'"| E["agent_quality count"]
    C -->|"'performance'"| F["agent_performance count"]
    C -->|"'coverage'"| G["agent_coverage count"]
    C -->|other| H["agent_other count"]
```

---

## Environment Variable Reference

| Variable | Required | Default | Used By |
|---|---|---|---|
| `GROQ_API_KEY` | Yes (for LLM) | — | `GroqClient` |
| `LLM_MODEL` | No | `llama-3.3-70b-versatile` | `GroqClient` |

### .env File Example

```
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxx
LLM_MODEL=llama-3.3-70b-versatile
```

---

## Skip Patterns (File Exclusion)

Files matching these patterns are excluded from analysis:

```mermaid
flowchart TD
    A["Source file candidate"] --> B{"Path contains excluded dir?"}
    B -->|".git"| C[SKIP]
    B -->|"__pycache__"| C
    B -->|"venv / .venv / env"| C
    B -->|"node_modules"| C
    B -->|".tox / .pytest_cache"| C
    B -->|"build / dist"| C
    B -->|"*.egg-info"| C
    B -->|".mypy_cache / .coverage"| C
    B -->|"site-packages"| C
    B -->|"target / bin / obj"| C
    B -->|None of the above| D{"Supported extension?"}
    D -->|Yes| E[ANALYZE]
    D -->|No| C
```
