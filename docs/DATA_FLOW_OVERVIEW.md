# CodeGuardian — Data Flow Overview

> End-to-end data flow documentation for the Multi-Agent Code Review & Security Analysis System.

---

## Table of Contents

- [System Architecture](#system-architecture)
- [High-Level Data Flow](#high-level-data-flow)
- [Entry Points](#entry-points)
- [Module Dependency Map](#module-dependency-map)

---

## System Architecture

```mermaid
graph TB
    subgraph Entry["Entry Points"]
        CLI["CLI — main.py"]
        API["FastAPI — app.py"]
        WEB["React Frontend"]
    end

    subgraph Core["Core Layer"]
        CTX["ProjectContext"]
        ISS["Issue Dataclass"]
    end

    subgraph Agents["Agent Layer"]
        BASE["BaseAgent (ABC)"]
        SEC["SecurityAgent"]
        QAL["QualityAgent"]
        PERF["PerformanceAgent"]
        COV["TestCoverageAgent"]
    end

    subgraph Analyzers["Static Analyzer Layer"]
        BAN["BanditAnalyzer (Python)"]
        PYL["PylintAnalyzer (Python)"]
        RAD["RadonAnalyzer (Python)"]
        ESL["ESLintAnalyzer (JS/TS)"]
        SEM["SemgrepAnalyzer (Multi-lang)"]
        BLT["BuiltinAnalyzer (All langs)"]
        CVR["CoverageAnalyzer (Python)"]
    end

    subgraph LLM["LLM Enhancement Layer"]
        GRQ["GroqClient"]
        EXP["ExplanationEngine"]
        INTF["LLMInterface (ABC)"]
    end

    subgraph Utils["Utility Layer"]
        GH["GitHubRepoAnalyzer"]
        RPT["ReportGenerator"]
        PDF["PDFGenerator"]
        LANG["LanguageDetector"]
    end

    subgraph Output["Output Layer"]
        JSON_RPT["JSON Report"]
        PDF_RPT["PDF Report"]
        CLI_OUT["CLI Console Output"]
        API_RES["API JSON Response"]
    end

    WEB -->|HTTP| API
    CLI --> CTX
    API --> CTX
    CTX --> SEC & QAL & PERF & COV
    BASE --> SEC & QAL & PERF & COV

    SEC --> BAN & SEM & BLT
    QAL --> PYL & ESL & SEM & BLT
    PERF --> RAD & SEM & BLT
    COV --> CVR & BLT

    SEC & QAL & PERF & COV -->|Issue objects| RPT
    SEC & QAL & PERF --> EXP
    EXP --> GRQ
    GRQ --> INTF
    INTF -.->|Groq API| GRQ

    GH -->|clone / file scan| API & CLI
    LANG --> GH & SEC & QAL & PERF & COV

    RPT --> JSON_RPT & PDF
    PDF --> PDF_RPT
    RPT --> CLI_OUT
    RPT --> API_RES
```

---

## High-Level Data Flow

```mermaid
flowchart LR
    A[Source Code Input] --> B[Language Detection]
    B --> C[Project Context Detection]
    C --> D{Agent Dispatch}
    D --> D1[Security Agent]
    D --> D2[Quality Agent]
    D --> D3[Performance Agent]
    D --> D4[Coverage Agent]
    D1 & D2 & D3 & D4 --> E[Issue Collection]
    E --> F{LLM Available?}
    F -->|Yes| G[LLM Enhancement]
    F -->|No| H[Raw Issues]
    G --> H
    H --> I[Report Generation]
    I --> J[JSON / PDF / Console]
```

---

## Entry Points

| Entry Point | File | Interface | Use Case |
|---|---|---|---|
| **CLI** | `main.py` | `argparse` | Single file or repo analysis from terminal |
| **Web API** | `app.py` | FastAPI (REST) | React frontend, CI/CD integrations |
| **React UI** | `frontend/` | Vite + React | Browser-based interactive analysis |

---

## Module Dependency Map

```mermaid
graph LR
    subgraph Public
        main.py
        app.py
    end

    subgraph agents
        base_agent.py
        security_agent.py
        quality_agent.py
        performance_agent.py
        coverage_agent.py
    end

    subgraph analyzers
        bandit_analyzer.py
        pylint_analyzer.py
        radon_analyzer.py
        eslint_analyzer.py
        semgrep_analyzer.py
        builtin_analyzer.py
        coverage_analyzer.py
    end

    subgraph llm
        llm_interface.py
        groq_client.py
        explanation_engine.py
    end

    subgraph utils
        github_utils.py
        report_generator.py
        pdf_generator.py
        language_detector.py
    end

    subgraph core
        context.py
        issue.py
    end

    main.py --> security_agent.py & quality_agent.py & performance_agent.py & coverage_agent.py
    main.py --> context.py & github_utils.py & report_generator.py & groq_client.py

    app.py --> security_agent.py & quality_agent.py & performance_agent.py & coverage_agent.py
    app.py --> context.py & github_utils.py & report_generator.py & pdf_generator.py & groq_client.py & language_detector.py

    security_agent.py --> base_agent.py & bandit_analyzer.py & builtin_analyzer.py & semgrep_analyzer.py & issue.py & groq_client.py & language_detector.py
    quality_agent.py --> base_agent.py & pylint_analyzer.py & eslint_analyzer.py & builtin_analyzer.py & semgrep_analyzer.py & explanation_engine.py & language_detector.py
    performance_agent.py --> base_agent.py & radon_analyzer.py & builtin_analyzer.py & semgrep_analyzer.py & explanation_engine.py & language_detector.py
    coverage_agent.py --> base_agent.py & coverage_analyzer.py & explanation_engine.py & language_detector.py

    explanation_engine.py --> groq_client.py & issue.py
    groq_client.py --> llm_interface.py
```
