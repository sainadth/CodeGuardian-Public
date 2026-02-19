# CodeGuardian — Report Generation Data Flow

> How analysis results are aggregated, formatted, and delivered as JSON reports, PDF reports, and API responses.

---

## Report Generation Pipeline

```mermaid
flowchart TD
    subgraph Input
        SEC["SecurityAgent issues"]
        QAL["QualityAgent issues"]
        PERF["PerformanceAgent issues"]
        COV["CoverageAgent issues"]
    end

    SEC & QAL & PERF & COV --> AGG["ReportGenerator.add_file_results()"]
    AGG --> STATS["Accumulate stats (defaultdict)"]
    AGG --> ISSUES["Append to all_issues[]"]

    STATS & ISSUES --> JSON["generate_json_report()"]
    STATS & ISSUES --> SUMMARY["generate_summary() (text)"]
    STATS & ISSUES --> RANK["get_file_rankings()"]

    JSON --> SAVE["Save to reports/{job_id}_report.json"]
    JSON --> API_RES["Return via /api/report/{job_id}"]

    SAVE --> PDF_GEN["generate_pdf_report()"]
    PDF_GEN --> PDF_FILE["reports/{job_id}_report.pdf"]
    PDF_FILE --> PDF_DL["GET /api/report/{job_id}/pdf"]

    SUMMARY --> CLI_OUT["Print to console (CLI mode)"]
    RANK --> CLI_OUT

    style SAVE fill:#3498db,stroke:#333,color:#fff
    style PDF_FILE fill:#e74c3c,stroke:#333,color:#fff
    style CLI_OUT fill:#2ecc71,stroke:#333,color:#fff
```

---

## ReportGenerator Internal Flow

```mermaid
sequenceDiagram
    participant BG as Background Task / CLI
    participant RG as ReportGenerator
    participant FS as File System

    BG->>RG: __init__(repo_path, repo_info?)
    Note over RG: Initialize: all_issues=[], stats=defaultdict(int)

    loop For each file analyzed
        BG->>RG: add_file_results(file_path, issues[])
        RG->>RG: files_analyzed.add(file_path)
        RG->>RG: all_issues.extend(issues)
        loop For each issue
            RG->>RG: stats["total_issues"] += 1
            RG->>RG: stats["severity_{sev}"] += 1
            RG->>RG: stats["category_{cat}"] += 1
            RG->>RG: stats["agent_{bucket}"] += 1
            RG->>RG: stats["llm_enhanced_issues"] += 1 (if enhanced)
        end
    end

    BG->>RG: generate_json_report()
    RG->>RG: Convert all_issues → ui_issues (via _to_ui_issue)
    RG->>RG: Build suggestions (via _build_suggestions)
    RG->>RG: Assemble report dict
    RG-->>BG: report_data dict
    BG->>FS: json.dump(report_data, reports/{job_id}_report.json)
```

---

## JSON Report Schema

```mermaid
graph TD
    R["Report JSON"] --> META["metadata"]
    R --> STAT["statistics"]
    R --> SUMM["summary"]
    R --> ISS["issues[]"]
    R --> SUG["suggestions[]"]

    META --> M1["repository: 'owner/repo'"]
    META --> M2["path: '/tmp/...'"]
    META --> M3["analysis_date: ISO 8601"]
    META --> M4["codeguardian_version: '1.0.0'"]

    SUMM --> S1["total_issues: int"]
    SUMM --> S2["critical/high/medium/low: int"]
    SUMM --> S3["files_analyzed: int"]
    SUMM --> S4["languages: {lang: count}"]
    SUMM --> S5["by_agent: {security, quality, performance, coverage}"]
    SUMM --> S6["by_category: {security, code_quality, performance, testing}"]
    SUMM --> S7["llm_enhanced_issues: int"]

    ISS --> I1["Each issue:"]
    I1 --> I2["type, severity, file, line"]
    I1 --> I3["code_snippet, tool_message"]
    I1 --> I4["agent_name, category"]
    I1 --> I5["explanation, fix_suggestion (if LLM)"]
    I1 --> I6["contextual_severity (if LLM)"]
    I1 --> I7["confidence, cwe_id, rule_id"]
```

### Example Issue Object in JSON Report

```json
{
  "type": "shell_injection",
  "severity": "CRITICAL",
  "file": "utils/deploy.py",
  "line": 42,
  "code_snippet": "  41 def run_cmd(cmd):\n  42     subprocess.call(cmd, shell=True)\n  43     return result",
  "tool_message": "subprocess with shell=True is vulnerable to shell injection attacks.",
  "agent": "SecurityAgent",
  "category": "security",
  "confidence": "HIGH",
  "cwe_id": "CWE-78",
  "rule_id": "B602",
  "explanation": "This code passes user-controllable input to a shell command...",
  "fix_suggestion": "subprocess.call(shlex.split(cmd), shell=False)",
  "contextual_severity": "CRITICAL"
}
```

---

## API Response Flow

### Job Status Polling

```mermaid
sequenceDiagram
    participant FE as React Frontend
    participant API as FastAPI
    participant MEM as analysis_jobs (in-memory)

    FE->>API: GET /api/jobs/{job_id}
    API->>MEM: Lookup job_id
    alt Job found
        MEM-->>API: job dict
        API-->>FE: {job_id, status, progress, current_step, workflow, results?, error?}
    else Job not found
        API-->>FE: 404 "Job not found"
    end
```

### Full Report Retrieval

```mermaid
sequenceDiagram
    participant FE as React Frontend
    participant API as FastAPI
    participant FS as File System
    participant MEM as analysis_jobs

    FE->>API: GET /api/report/{job_id}
    API->>MEM: Check job status
    alt Not completed
        API-->>FE: 400 "Analysis not completed yet"
    else Completed
        API->>FS: Read reports/{job_id}_report.json
        FS-->>API: report_data
        API->>MEM: Merge with job.results (latest counts)
        API-->>FE: Merged report JSON
    end
```

### PDF Download

```mermaid
sequenceDiagram
    participant FE as React Frontend
    participant API as FastAPI
    participant FS as File System
    participant PDF as PDFGenerator

    FE->>API: GET /api/report/{job_id}/pdf
    API->>FS: Check for reports/{job_id}_report.pdf
    alt PDF exists
        FS-->>API: PDF file
    else PDF not generated yet
        API->>FS: Load reports/{job_id}_report.json
        FS-->>API: report_data
        API->>PDF: generate_pdf_report(report_data, output_path)
        PDF-->>API: PDF generated
        API->>FS: Read PDF file
        FS-->>API: PDF bytes
    end
    API-->>FE: FileResponse (application/pdf)
```

---

## CLI Report Output

```mermaid
flowchart TD
    A["analyze_file() / analyze_repository()"] --> B["Count issues by severity"]
    B --> C["Print summary table"]
    C --> D["Print each issue with formatting"]
    D --> E{"Repository mode?"}
    E -->|Yes| F["ReportGenerator.generate_summary()"]
    F --> G["Save JSON to reports/{repo}_report.json"]
    G --> H["Display file rankings (top 10)"]
    E -->|No| I["Print to console only"]
```

### CLI Issue Display Format

Each issue is printed with:
- Color-coded severity header (RED=CRITICAL, YELLOW=HIGH, BLUE=MEDIUM, GREEN=LOW)
- Location: `file_path:line_number`
- Agent name
- CWE ID (if available, from Bandit)
- Tool message
- Code snippet (up to 200 chars)
- LLM explanation (if available)
- Suggested fix (if available)

---

## Data Storage

### In-Memory (Web API)

```mermaid
graph LR
    A["analysis_jobs: dict[str, dict]"] --> B["key: job_id (UUID4)"]
    B --> C["value: {job_id, status, progress, current_step, workflow, results, error, ...}"]
    
    Note["⚠️ In-memory only. Lost on server restart."]
    
    style Note fill:#f39c12,stroke:#333,color:#fff
```

### File System

```
reports/
├── {job_id}_report.json    ← Full analysis report
├── {job_id}_report.pdf     ← Generated on demand
└── {repo_name}_report.json ← CLI mode output
```

---

## API Endpoints Summary

| Method | Endpoint | Request | Response | Description |
|---|---|---|---|---|
| `GET` | `/` | — | `{name, version, status}` | Health check |
| `POST` | `/api/analyze/github` | `{repo_url, groq_api_key?}` | `{job_id, status, message}` | Start GitHub repo analysis |
| `POST` | `/api/analyze/upload` | Multipart files + `groq_api_key?` | `{job_id, status, message}` | Start uploaded file analysis |
| `GET` | `/api/jobs/{job_id}` | — | `{job_id, status, progress, workflow, results?}` | Poll job status |
| `GET` | `/api/jobs` | — | `{jobs: [...]}` | List all jobs |
| `GET` | `/api/report/{job_id}` | — | Full JSON report | Get completed report |
| `GET` | `/api/report/{job_id}/pdf` | — | PDF file download | Download PDF report |
| `DELETE` | `/api/jobs/{job_id}` | — | `{message}` | Delete job and reports |
