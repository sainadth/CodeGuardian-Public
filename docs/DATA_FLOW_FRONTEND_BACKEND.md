# CodeGuardian — Frontend ↔ Backend Data Flow

> How the React frontend communicates with the FastAPI backend during analysis.

---

## Overall Frontend–Backend Interaction

```mermaid
sequenceDiagram
    actor User
    participant FE as React Frontend (Vite :5173)
    participant API as FastAPI Backend (:8000)
    participant BG as Background Task
    participant FS as File System

    User->>FE: Enter GitHub URL + API Key
    FE->>API: POST /api/analyze/github {repo_url, groq_api_key}
    API->>API: Validate URL + clone repo
    API->>BG: Launch run_analysis_task(job_id, path, key)
    API-->>FE: {job_id: "uuid", status: "queued"}

    loop Poll every 1-2 seconds
        FE->>API: GET /api/jobs/{job_id}
        API-->>FE: {status, progress, current_step, workflow, results?}
        FE->>FE: Update progress bar, pipeline steps, agent cards
    end

    Note over BG: Analysis runs in thread pool (non-async)
    BG->>BG: Security → Quality → Performance → Coverage
    BG->>BG: Write reports/{job_id}_report.json

    FE->>API: GET /api/report/{job_id}
    API->>FS: Read JSON report
    API-->>FE: Full report with issues[], suggestions[]
    FE->>FE: Render results dashboard

    opt User requests PDF
        FE->>API: GET /api/report/{job_id}/pdf
        API->>FS: Generate PDF if needed
        API-->>FE: PDF file download
    end
```

---

## CORS Configuration

```mermaid
graph LR
    FE1["localhost:3000 (npm start)"] -->|CORS allowed| API["FastAPI :8000"]
    FE2["localhost:5173 (Vite dev)"] -->|CORS allowed| API
    
    API -->|"allow_methods: *"| FE1 & FE2
    API -->|"allow_headers: *"| FE1 & FE2
    API -->|"allow_credentials: true"| FE1 & FE2
```

---

## Workflow Visualization Data

The backend sends a structured workflow object that the frontend uses to render the pipeline visualization.

### Workflow JSON Structure

```json
{
  "phases": [
    {
      "id": "setup",
      "label": "Setup",
      "steps": [
        {"id": "clone",   "label": "Clone Repository",  "icon": "git-branch",   "status": "completed", "detail": "Repository cloned",  "issues_found": 0, "duration": 3.2},
        {"id": "detect",  "label": "Detect Languages",  "icon": "search",       "status": "completed", "detail": "45 files · 3 languages", "issues_found": 0, "duration": 0.5},
        {"id": "context", "label": "Build Context",     "icon": "settings",     "status": "completed", "detail": "Project type: web_application", "issues_found": 0, "duration": 0.1}
      ]
    },
    {
      "id": "analysis",
      "label": "Analysis",
      "steps": [
        {"id": "security",    "label": "Security Scan",     "icon": "shield",       "status": "running",   "detail": "12/45 files · 3 issues", "issues_found": 3},
        {"id": "quality",     "label": "Quality Check",     "icon": "check-circle", "status": "pending",   "detail": ""},
        {"id": "performance", "label": "Performance Audit", "icon": "zap",          "status": "pending",   "detail": ""},
        {"id": "coverage",    "label": "Coverage Check",    "icon": "layers",       "status": "pending",   "detail": ""}
      ]
    },
    {
      "id": "report",
      "label": "Report",
      "steps": [
        {"id": "aggregate", "label": "Aggregate Results", "icon": "bar-chart", "status": "pending"},
        {"id": "generate",  "label": "Generate Report",   "icon": "file-text", "status": "pending"}
      ]
    }
  ],
  "files_total": 45,
  "files_done": 12,
  "current_file": "utils/auth.py",
  "languages": {"python": 30, "javascript": 10, "typescript": 5},
  "repo_url": "https://github.com/user/repo"
}
```

### Step State Transitions

```mermaid
stateDiagram-v2
    [*] --> pending: Step initialized
    pending --> running: Agent starts scanning
    running --> running: File progress updates
    running --> completed: All files scanned
    running --> failed: Exception thrown
    pending --> skipped: Not applicable

    running: status="running"
    running: started_at = timestamp
    running: detail updates per file
    running: issues_found increments

    completed: status="completed"
    completed: finished_at = timestamp
    completed: duration = finished - started
    completed: final issue count
```

---

## Partial Results (Live Updates)

During analysis, the backend pushes partial results so the frontend can show real-time agent progress:

```mermaid
flowchart TD
    A["Agent completes scanning all files"] --> B["_update_partial_results()"]
    B --> C["Count issues by severity across all_issues"]
    C --> D["Store in analysis_jobs[job_id]['results']"]
    
    D --> E["results.total_issues"]
    D --> F["results.critical / high / medium / low"]
    D --> G["results.by_agent: {security: N, quality: N, ...}"]
    D --> H["results.files_analyzed"]
    D --> I["results.languages: {python: 30, ...}"]
```

The frontend polls `GET /api/jobs/{job_id}` and reads these partial results to update:
- Issue count badges on agent cards
- Severity breakdown charts
- Overall progress percentage

---

## Final Results Payload

When analysis completes, the full results include:

```mermaid
graph TD
    R["results (job completed)"] --> A["total_issues: 47"]
    R --> B["critical: 3, high: 8, medium: 20, low: 16"]
    R --> C["files_analyzed: 45"]
    R --> D["languages: {python: 30, js: 10, ts: 5}"]
    R --> E["by_agent: {security: 12, quality: 18, performance: 10, coverage: 7}"]
    R --> F["llm_enhanced_issues: 11"]
    R --> G["report_path: 'reports/uuid_report.json'"]
    R --> H["issues: [full issue objects...]"]
    R --> I["suggestions: [grouped recommendations...]"]
```

---

## Error Handling in Frontend Flow

```mermaid
flowchart TD
    A["Frontend polls /api/jobs/{job_id}"] --> B{"job.status?"}
    B -->|"queued"| C["Show 'Waiting...' state"]
    B -->|"running"| D["Show progress bar + pipeline"]
    B -->|"completed"| E["Fetch full report, show results"]
    B -->|"failed"| F["Show error message from job.error"]
    
    G["POST /api/analyze/github"] --> H{"Response status?"}
    H -->|200| I["Start polling with job_id"]
    H -->|400| J["Show 'Invalid URL' or 'Missing API key'"]
    H -->|500| K["Show server error"]
```

---

## Static File Serving (Production)

```mermaid
flowchart LR
    A["Browser request"] --> B{"Path starts with /api?"}
    B -->|Yes| C["FastAPI route handler"]
    B -->|No| D{"frontend/dist/ exists?"}
    D -->|Yes| E["Serve static files (React build)"]
    D -->|No| F["FastAPI fallback"]
```

In production, the built React app (`frontend/dist/`) is served directly by FastAPI using `StaticFiles` middleware, making it a single-process deployment.
