# CodeGuardian — LLM Enhancement Data Flow

> How raw static analysis findings are enriched with AI-generated explanations, fix suggestions, and contextual severity assessments.

---

## LLM Enhancement Architecture

```mermaid
graph TB
    subgraph Tier1["Tier 1 — Static Detection"]
        BAN["Bandit"]
        PYL["Pylint"]
        RAD["Radon"]
        ESL["ESLint"]
        SEM["Semgrep"]
        BLT["BuiltinAnalyzer"]
    end

    subgraph Tier2["Tier 2 — LLM Enhancement"]
        EXP["ExplanationEngine"]
        GRQ["GroqClient"]
        GROQ_API["Groq Cloud API"]
    end

    subgraph Models["Available Models"]
        M1["llama-3.3-70b-versatile (default)"]
        M2["llama-3.1-8b-instant (fastest)"]
        M3["mixtral-8x7b-32768 (balanced)"]
    end

    BAN & PYL & RAD & ESL & SEM & BLT -->|raw_results| ISS["Issue object (Tier 1 fields)"]
    ISS -->|"severity ∈ {CRITICAL, HIGH}"| EXP
    ISS -->|"severity ∈ {MEDIUM} (QualityAgent)"| EXP
    EXP --> GRQ
    GRQ -->|HTTPS| GROQ_API
    GROQ_API --> GRQ
    GRQ --> EXP
    EXP -->|"explanation, fix_suggestion, contextual_severity"| ISS2["Issue object (Tier 1+2 fields)"]

    GROQ_API --> M1 & M2 & M3

    style ISS fill:#e74c3c,stroke:#333,color:#fff
    style ISS2 fill:#2ecc71,stroke:#333,color:#fff
```

---

## Enhancement Decision Flow

```mermaid
flowchart TD
    A["Issue detected by static analyzer"] --> B{"LLM client available?"}
    B -->|No| C["Keep raw Issue (Tier 1 only)"]
    B -->|Yes| D{"Agent type?"}
    
    D -->|SecurityAgent| E{"Severity = CRITICAL or HIGH?"}
    D -->|QualityAgent| F{"Severity = MEDIUM, HIGH, or CRITICAL?"}
    D -->|PerformanceAgent| G{"Severity = MEDIUM, HIGH, or CRITICAL?"}
    D -->|CoverageAgent| H{"Severity = MEDIUM, HIGH, or CRITICAL?"}
    
    E -->|Yes| I["SecurityAgent internal LLM calls"]
    E -->|No| C
    F -->|Yes| J["ExplanationEngine.explain_issue() + suggest_fix()"]
    F -->|No| C
    G -->|Yes| J
    G -->|No| C
    H -->|Yes| J
    H -->|No| C

    I --> I1["_generate_explanation(issue)"]
    I --> I2["_suggest_fix(issue)"]
    I --> I3["_assess_contextual_severity(issue, context)"]
    I1 & I2 & I3 --> K["Enhanced Issue"]

    J --> J1["explain_issue(issue)"]
    J --> J2["suggest_fix(issue)"]
    J1 & J2 --> K

    style K fill:#2ecc71,stroke:#333,color:#fff
```

---

## SecurityAgent — LLM Call Details

The SecurityAgent makes **three distinct LLM calls** per qualifying issue:

### Call 1: Generate Explanation

```mermaid
sequenceDiagram
    participant SA as SecurityAgent
    participant GC as GroqClient
    participant API as Groq API

    SA->>GC: generate(explanation_prompt, max_tokens=300)
    Note over SA,GC: Prompt includes: type, severity, CWE, code, message
    Note over SA,GC: Asks for: What wrong, Why dangerous, How to fix (≤120 words)
    GC->>API: POST /chat/completions {model, messages, max_tokens=300, temp=0.3}
    API-->>GC: completion text
    GC-->>SA: explanation string
    SA->>SA: issue.explanation = result
```

### Call 2: Suggest Fix

```mermaid
sequenceDiagram
    participant SA as SecurityAgent
    participant GC as GroqClient
    participant API as Groq API

    SA->>GC: generate(fix_prompt, max_tokens=200)
    Note over SA,GC: Prompt includes: code_snippet, tool_message
    Note over SA,GC: Asks for: ONLY the fixed code snippet
    GC->>API: POST /chat/completions {model, messages, max_tokens=200, temp=0.3}
    API-->>GC: completion text (may include ```code```)
    GC-->>SA: raw response
    SA->>SA: Extract code from markdown fences if present
    SA->>SA: issue.fix_suggestion = extracted code
```

### Call 3: Assess Contextual Severity

```mermaid
sequenceDiagram
    participant SA as SecurityAgent
    participant GC as GroqClient
    participant API as Groq API

    SA->>GC: generate(severity_prompt, max_tokens=100)
    Note over SA,GC: Prompt includes: issue type/severity + project_type + data_sensitivity
    Note over SA,GC: Asks for: UPGRADE, DOWNGRADE, or KEEP (+reason)
    GC->>API: POST /chat/completions {model, messages, max_tokens=100, temp=0.3}
    API-->>GC: "UPGRADE - handles sensitive patient data"
    GC-->>SA: response
    SA->>SA: Parse: UPGRADE→severity+1, DOWNGRADE→severity-1, KEEP→same
    SA->>SA: issue.contextual_severity = adjusted severity
```

### Severity Adjustment Logic

```mermaid
flowchart LR
    LOW -->|UPGRADE| MEDIUM
    MEDIUM -->|UPGRADE| HIGH
    HIGH -->|UPGRADE| CRITICAL
    CRITICAL -->|UPGRADE| CRITICAL

    CRITICAL -->|DOWNGRADE| HIGH
    HIGH -->|DOWNGRADE| MEDIUM
    MEDIUM -->|DOWNGRADE| LOW
    LOW -->|DOWNGRADE| LOW

    LOW & MEDIUM & HIGH & CRITICAL -->|KEEP| SAME[Same Level]
```

---

## ExplanationEngine — LLM Call Details

Used by `QualityAgent`, `PerformanceAgent`, and `TestCoverageAgent`.

### explain_issue()

**Prompt template:**
```
You are a code security expert. Explain this issue clearly and concisely:

Issue Type: {type}
Severity: {severity}
Code: {code_snippet}
Line: {line_number}
Message: {tool_message}

Provide:
1. What's Wrong: 1-2 sentences
2. Why It Matters: Real-world impact
3. How to Fix: Actionable guidance
4. Prevention: Future avoidance

Keep under 200 words.
```

**Parameters:** `max_tokens=400`, `temperature=0.3`

### suggest_fix()

**Prompt template:**
```
Generate a secure code fix for this vulnerability:

Vulnerable Code: {code_snippet}
Issue: {tool_message}

Provide the corrected code snippet only. No explanations.
```

**Parameters:** `max_tokens=300`, `temperature=0.3`

Response post-processing: If response contains `` ``` `` fences, extract inner code, strip language identifier.

---

## GroqClient Configuration

```mermaid
graph LR
    subgraph Config["Configuration Sources"]
        ENV_KEY["GROQ_API_KEY (env var)"]
        ENV_MODEL["LLM_MODEL (env var)"]
        REQ_KEY["Request body (groq_api_key)"]
        YAML["config.yaml → llm.model"]
    end

    subgraph Client["GroqClient"]
        API_KEY["api_key"]
        MODEL["model"]
        TEMP["temperature: 0.3"]
        SYS["system: 'expert code security analyst'"]
    end

    REQ_KEY -->|priority 1| API_KEY
    ENV_KEY -->|priority 2| API_KEY
    ENV_MODEL -->|priority 1| MODEL
    YAML -.->|reference| MODEL
```

| Parameter | Default Value | Source Override |
|---|---|---|
| `api_key` | — (required) | Request body → `GROQ_API_KEY` env var |
| `model` | `llama-3.3-70b-versatile` | `LLM_MODEL` env var |
| `temperature` | `0.3` | Hardcoded per call |
| `max_tokens` | Varies by call | `100`–`400` depending on prompt type |
| System message | `"You are an expert code security and quality analyst."` | Hardcoded |

---

## Error Handling & Fallback

```mermaid
flowchart TD
    A["LLM call attempted"] --> B{"GroqClient initialized?"}
    B -->|No: missing API key| C["use_llm = False, skip all LLM calls"]
    B -->|Yes| D{"API call succeeds?"}
    D -->|Yes| E["Return generated text"]
    D -->|No| F["Return '[LLM Error: ...]' string"]
    F --> G["Issue keeps Tier 1 fields only"]
    
    H["Agent.__init__()"] --> I{"GroqClient() raises?"}
    I -->|Yes| J["self.use_llm = False"]
    I -->|No| K["self.llm = GroqClient instance"]

    style C fill:#e74c3c,stroke:#333,color:#fff
    style G fill:#f39c12,stroke:#333,color:#fff
    style E fill:#2ecc71,stroke:#333,color:#fff
```

The system is designed to **degrade gracefully** — if no LLM is available, all four agents still produce results using only static analyzers (Tier 1). LLM enhancement is purely additive.
