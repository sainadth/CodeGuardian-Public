# CodeGuardian — Static Analyzer Data Flow

> How each static analysis tool processes source code and produces raw findings that agents consume.

---

## Analyzer Layer Overview

```mermaid
graph TB
    subgraph Specialized["Language-Specific Analyzers"]
        BAN["BanditAnalyzer<br/>(Python security)"]
        PYL["PylintAnalyzer<br/>(Python quality)"]
        RAD["RadonAnalyzer<br/>(Python complexity)"]
        ESL["ESLintAnalyzer<br/>(JS/TS quality)"]
        SEM["SemgrepAnalyzer<br/>(Multi-language)"]
        CVR["CoverageAnalyzer<br/>(Python coverage)"]
    end

    subgraph Universal["Universal Analyzer"]
        BLT["BuiltinAnalyzer<br/>(All 16+ languages)"]
    end

    subgraph Agents
        SEC["SecurityAgent"]
        QAL["QualityAgent"]
        PERF["PerformanceAgent"]
        COV["TestCoverageAgent"]
    end

    SEC --> BAN & SEM & BLT
    QAL --> PYL & ESL & SEM & BLT
    PERF --> RAD & SEM & BLT
    COV --> CVR

    style BLT fill:#2ecc71,stroke:#333,color:#fff
```

---

## BanditAnalyzer (Python Security)

```mermaid
sequenceDiagram
    participant SA as SecurityAgent
    participant BA as BanditAnalyzer
    participant BIN as bandit CLI
    participant FS as File System

    SA->>BA: scan(file_path, timeout=30)
    BA->>BA: Check file exists
    BA->>BIN: subprocess.run([python, -m, bandit, -f, json, file_path])
    Note over BIN: Runs as subprocess, captures stdout
    BIN->>FS: Read + analyze Python AST
    FS-->>BIN: Python source
    BIN-->>BA: JSON stdout (exit code 1 = issues found)
    BA->>BA: json.loads(stdout)
    BA->>BA: _parse_results(data)
    
    loop For each result
        BA->>BA: Extract: test_id, severity, confidence, line, code, message
        BA->>BA: Map CWE ID from issue_cwe dict
    end
    
    BA-->>SA: List[Dict] raw issues
```

### Bandit Output → Raw Issue Mapping

| Bandit Field | Raw Issue Key | Example |
|---|---|---|
| `test_id` | `type` | `"B602"` |
| `issue_severity` | `severity` | `"HIGH"` |
| `issue_confidence` | `confidence` | `"MEDIUM"` |
| `line_number` | `line_number` | `42` |
| `code` | `code` | `"subprocess.call(cmd, shell=True)"` |
| `issue_text` | `message` | `"subprocess call with shell=True..."` |
| `issue_cwe.id` | `cwe_id` | `"CWE-78"` |

---

## PylintAnalyzer (Python Quality)

```mermaid
sequenceDiagram
    participant QA as QualityAgent
    participant PA as PylintAnalyzer
    participant BIN as pylint CLI

    QA->>PA: analyze(file_path)
    PA->>BIN: subprocess.run([python, -m, pylint, --output-format=json, file_path])
    BIN-->>PA: JSON stdout
    PA->>PA: Parse JSON results
    
    loop For each message
        PA->>PA: Extract: message_id, symbol, line, column, message
        PA->>PA: Map pylint level → severity (error→HIGH, warning→MEDIUM, etc.)
    end
    
    PA-->>QA: List[Dict] raw issues
```

### Pylint Output → Raw Issue Mapping

| Pylint Field | Raw Issue Key | Example |
|---|---|---|
| `symbol` | `type` / `symbol` | `"unused-import"` |
| `message-id` | `message_id` | `"W0611"` |
| `line` | `line` | `5` |
| `column` | `column` | `0` |
| `message` | `message` | `"Unused import os"` |
| Derived | `severity` | `"LOW"` (convention), `"MEDIUM"` (warning) |

---

## RadonAnalyzer (Python Complexity)

```mermaid
sequenceDiagram
    participant PA as PerformanceAgent
    participant RA as RadonAnalyzer
    participant LIB as radon library

    PA->>RA: analyze(file_path)
    RA->>LIB: cc_visit(source) — Cyclomatic Complexity
    LIB-->>RA: List of function/class blocks with complexity scores
    RA->>LIB: mi_visit(source, multi=True) — Maintainability Index
    LIB-->>RA: MI score (0-100)
    
    loop For each complex block
        RA->>RA: Map complexity rank (A→F) to severity
        Note over RA: A,B = skip, C = LOW, D = MEDIUM, E = HIGH, F = CRITICAL
    end
    
    RA-->>PA: List[Dict] raw issues
```

### Complexity to Severity Mapping

| Radon Rank | CC Score | Severity | Risk Level |
|---|---|---|---|
| A | 1-5 | — (skipped) | Low risk |
| B | 6-10 | — (skipped) | Low risk |
| C | 11-15 | `LOW` | Moderate |
| D | 16-25 | `MEDIUM` | More than moderate |
| E | 26-50 | `HIGH` | High risk |
| F | 51+ | `CRITICAL` | Very high risk |

---

## ESLintAnalyzer (JavaScript/TypeScript Quality)

```mermaid
sequenceDiagram
    participant QA as QualityAgent
    participant EA as ESLintAnalyzer
    participant BIN as eslint CLI

    QA->>EA: analyze(file_path)
    EA->>BIN: subprocess.run([npx, eslint, --format=json, file_path])
    BIN-->>EA: JSON stdout
    EA->>EA: Parse JSON results
    
    loop For each message
        EA->>EA: Extract: ruleId, severity, line, column, message
        EA->>EA: Map eslint severity (1→LOW/warning, 2→MEDIUM/error)
    end
    
    EA-->>QA: List[Dict] raw issues
```

---

## SemgrepAnalyzer (Multi-Language)

```mermaid
sequenceDiagram
    participant Agent as Any Agent
    participant SG as SemgrepAnalyzer
    participant BIN as semgrep CLI

    Agent->>SG: scan(file_path)
    SG->>BIN: subprocess.run([semgrep, --json, --config=auto, file_path])
    BIN-->>SG: JSON stdout with results[]
    SG->>SG: Parse results
    
    loop For each finding
        SG->>SG: Extract: check_id, severity, path, start.line, extra.message
        SG->>SG: Map semgrep severity → CodeGuardian severity
    end
    
    SG-->>Agent: List[Dict] raw issues
```

> **Note:** Semgrep is optional. If not installed, agents fall back to BuiltinAnalyzer only.

---

## BuiltinAnalyzer (Universal — All Languages)

The BuiltinAnalyzer uses **regex pattern matching** and requires no external tools. It is the fallback that always works.

```mermaid
flowchart TD
    A["scan_security(file, lang_id)<br/>scan_quality(file, lang_id)<br/>scan_performance(file, lang_id)"] --> B["Read file content"]
    B --> C["Select patterns for language"]
    C --> D{"Language has specific patterns?"}
    D -->|Yes| E["Use language patterns + _universal patterns"]
    D -->|No| F["Use _universal patterns only"]
    E & F --> G["Regex scan: re.search(pattern, line)"]
    
    loop For each line in file
        G --> H{"Pattern matches?"}
        H -->|Yes| I["Create raw issue dict"]
        H -->|No| J[Continue]
    end
    
    I --> K["Return List[Dict]"]
```

### Pattern Categories

```mermaid
graph LR
    subgraph Security["Security Patterns"]
        S1["hardcoded_secret"]
        S2["dangerous_eval / exec"]
        S3["shell_injection"]
        S4["sql_injection"]
        S5["insecure_deserialization"]
        S6["xss_innerhtml"]
        S7["command_injection"]
        S8["weak_crypto / weak_hash"]
    end
    
    subgraph Quality["Quality Patterns"]
        Q1["empty_except / empty_catch"]
        Q2["todo_fixme"]
        Q3["magic_number"]
        Q4["long_function"]
        Q5["deep_nesting"]
        Q6["unused_variable"]
        Q7["global_variable"]
    end
    
    subgraph Performance["Performance Patterns"]
        P1["nested_loop"]
        P2["string_concatenation_loop"]
        P3["n_plus_one"]
        P4["large_list_comprehension"]
        P5["synchronous_io"]
        P6["memory_leak_risk"]
    end
```

### Language Inheritance

Some languages inherit patterns from others:

```mermaid
graph TD
    JS["javascript patterns"] --> TS["typescript (inherits JS)"]
    JS --> JSX["jsx (inherits JS)"]
    
    UNIV["_universal patterns"] --> ALL["All languages"]
```

- **TypeScript / JSX**: Inherit all JavaScript patterns plus universal patterns
- **All languages**: Always receive `_universal` patterns (hardcoded secrets, security TODOs, secrets in URLs)

---

## CoverageAnalyzer (Python Test Coverage)

```mermaid
flowchart TD
    A["analyze(file_path)"] --> B{"Python file?"}
    B -->|Yes| C["Run Coverage.py analysis"]
    C --> D["Identify untested functions/classes"]
    D --> E["Create coverage issues"]
    B -->|No| F["Static test-file detection"]
    F --> G{"Test file exists?"}
    G -->|Yes| H["No issues"]
    G -->|No| I["Create missing_tests issue"]
    
    F --> J{"Rust/Go file?"}
    J -->|Rust| K{"#[test] found?"}
    J -->|Go| L{"func Test found?"}
    K -->|No| M["Create no_inline_tests issue"]
    L -->|No| N["Create no_test_file issue"]
```

### Test File Convention Detection

| Language | Expected Test File Patterns |
|---|---|
| Python | `test_{name}.py`, `tests/test_{name}.py` |
| JavaScript | `{name}.test.js`, `{name}.spec.js`, `__tests__/{name}` |
| TypeScript | `{name}.test.ts`, `{name}.spec.ts`, `__tests__/{name}` |
| Java | `{name}Test.java`, `test/{name}Test.java` |
| Go | `{name}_test.go` |
| Rust | Inline `#[test]` annotations |
| C# | `{name}Tests.cs` |
| Ruby | `{name}_spec.rb`, `spec/{name}_spec.rb` |
| PHP | `{name}Test.php` |

---

## Deduplication Strategy

All agents use the same deduplication approach:

```mermaid
flowchart TD
    A["Raw result from analyzer"] --> B["Build dedup key: (type, line, message[:60])"]
    B --> C{"Key in seen set?"}
    C -->|Yes| D["Skip — duplicate"]
    C -->|No| E["Add key to seen set"]
    E --> F["Create Issue object"]
```

This prevents the same finding from being reported twice when multiple analyzers (e.g., Bandit + Builtin) detect the same issue.
