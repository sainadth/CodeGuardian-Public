# CodeGuardian - Project Overview

## Executive Summary

**CodeGuardian** is a comprehensive, AI-enhanced code analysis platform that provides multi-language static analysis across security, quality, performance, and code coverage dimensions. Built with a modern web interface, it enables developers to analyze code repositories from GitHub or local uploads, generating detailed reports with actionable insights and AI-powered explanations.

---

## 🎯 Vision & Purpose

CodeGuardian addresses the critical need for unified, intelligent code analysis by:
- **Aggregating Multiple Analysis Tools**: Integrates best-in-class static analysis tools (Semgrep, Bandit, Pylint, Radon, Coverage.py)
- **AI-Enhanced Insights**: Uses Groq's LLaMA 3.1 model to provide human-readable explanations and fix suggestions
- **Multi-Language Support**: Analyzes 16+ programming languages including Python, JavaScript, TypeScript, Java, Go, C/C++, Ruby, PHP, Rust, and more
- **Developer-Friendly Interface**: Modern React-based web UI with real-time progress tracking and comprehensive reporting

---

## 🏗️ System Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Web Interface (React)                    │
│  Home │ Analyze │ Results │ Jobs │ PDF Reports              │
└─────────────────────┬───────────────────────────────────────┘
                      │ HTTP/REST API
┌─────────────────────▼───────────────────────────────────────┐
│                FastAPI Backend (Python)                     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐       │
│  │ Job Manager  │  │ GitHub Clone │  │ File Upload  │       │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘       │
│         └─────────────────┴─────────────────┘               │
│                           │                                 │
│                   ┌───────▼────────┐                        │
│                   │ Analysis Engine│                        │
│                   └───────┬────────┘                        │
└───────────────────────────┼─────────────────────────────────┘
                            │
        ┌───────────────────┼──────────────┐
        │                   │              │
┌───────▼──────┐      ┌─────▼─────┐ ┌──────▼──────┐ ┌───────────┐
│ Security     │      │  Quality  │ │Performance  │ │  Coverage │
│ Agent        │      │  Agent    │ │ Agent       │ │  Agent    │
└───────┬──────┘      └────┬──────┘ └─────┬───────┘ └─────┬─────┘
        │                  │              │               │
┌───────▼──────┐      ┌────▼─────┐ ┌──────▼──────┐  ┌─────▼─────┐
│ Semgrep      │      │ Pylint   │ │    Radon    │  │Coverage.py│
│ Bandit       │      │          │ │             │  │           │
└──────────────┘      └──────────┘ └─────────────┘  └───────────┘
                           │
                   ┌───────▼────────┐
                   │ Groq LLM (AI)  │
                   │ Explanations   │
                   └────────────────┘
```

### Component Breakdown

#### **Frontend Layer**
- **Technology**: React 18 + Vite
- **Key Pages**:
  - `HomePage`: Welcome and feature overview
  - `AnalyzePage`: Repository submission (GitHub URL or file upload)
  - `JobsPage`: Active and historical job tracking
  - `ResultsPage`: Detailed analysis results with filtering and PDF export
- **Features**: Real-time polling, responsive design, interactive charts

#### **Backend Layer**
- **Technology**: FastAPI (Python 3.13)
- **Core Services**:
  - **Job Management**: Background task orchestration
  - **GitHub Integration**: Repository cloning with Git
  - **File Processing**: Multi-language source file detection
  - **Analysis Coordination**: Parallel execution of 4 analysis agents
  - **Report Generation**: JSON and PDF export

#### **Analysis Agents**
1. **Security Agent**
   - Tools: Semgrep (multi-language), Bandit (Python)
   - Detects: Vulnerabilities, injection flaws, insecure practices
   
2. **Quality Agent**
   - Tools: Pylint (Python)
   - Detects: Code smells, style violations, maintainability issues
   
3. **Performance Agent**
   - Tools: Radon (Python)
   - Detects: Cyclomatic complexity, maintainability index
   
4. **Coverage Agent**
   - Tools: Coverage.py (Python)
   - Requires: Existing test suite and execution

#### **AI Layer**
- **Provider**: Groq API (FREE tier)
- **Model**: LLaMA 3.1 (70B parameters)
- **Purpose**: Generate explanations, fix suggestions, and recommendations
- **Rate Limit**: 30 requests/minute

---

## 🚀 Key Features

### Multi-Language Analysis
Supports 16+ programming languages:
- **Web**: JavaScript, TypeScript, HTML, CSS
- **Backend**: Python, Java, Go, Ruby, PHP, C#
- **Systems**: C, C++, Rust
- **Mobile**: Swift, Kotlin, Scala

### Intelligent Issue Detection
- **Security Vulnerabilities**: SQL injection, XSS, CSRF, hardcoded secrets
- **Code Quality**: Complexity, duplication, style violations
- **Performance**: Inefficient algorithms, complexity hotspots
- **Test Coverage**: Line and branch coverage metrics (Python)

### AI-Powered Insights
- Human-readable explanations for each issue
- Context-aware fix suggestions
- Code snippet highlighting
- Severity classification (Critical, High, Medium, Low, Info)

### Professional Reporting
- **Interactive Web Dashboard**: Filter by severity, agent, file
- **PDF Export**: 
  - Executive summary with statistics
  - Pie/bar charts for visual analysis
  - Detailed issue listings with code snippets
  - Actionable recommendations
- **JSON Export**: Machine-readable format for CI/CD integration

### Real-Time Progress Tracking
- Background job processing
- Live status updates
- Auto-stopping poll when complete
- Historical job tracking

---

## 🛠️ Technology Stack

### Backend
| Component | Technology | Version |
|-----------|-----------|---------|
| Web Framework | FastAPI | 0.104.1+ |
| Server | Uvicorn | Latest |
| Security Scanner | Semgrep | 1.151.0 |
| Security Scanner | Bandit | 1.7.5+ |
| Quality Analyzer | Pylint | 3.0+ |
| Complexity Analyzer | Radon | 6.0+ |
| Coverage Tool | Coverage.py | 7.3+ |
| PDF Generator | ReportLab | 4.0+ |
| LLM Provider | Groq API | - |
| Environment | Python-dotenv | Latest |

### Frontend
| Component | Technology | Version |
|-----------|-----------|---------|
| Framework | React | 18.x |
| Build Tool | Vite | 5.x |
| HTTP Client | Axios | Latest |
| Routing | React Router | 6.x |
| Icons | Lucide React | Latest |

### Development Tools
- **Version Control**: Git
- **Package Management**: pip (Python), npm (JavaScript)
- **API Documentation**: FastAPI auto-generated (Swagger/ReDoc)

---

## 📊 Analysis Workflow

### 1. Input Stage
```
User submits repository
    ↓
GitHub URL or Local Upload
    ↓
Backend validates and creates job
    ↓
Repository cloned/extracted to jobs/{job_id}/
```

### 2. Discovery Stage
```
Scan directory for source files
    ↓
Filter by supported extensions
    ↓
Categorize by language type
```

### 3. Analysis Stage
```
For each source file:
    ↓
    ├─ Security Agent (Semgrep/Bandit)
    ├─ Quality Agent (Pylint)
    ├─ Performance Agent (Radon)
    └─ Coverage Agent (Coverage.py)
    ↓
Aggregate issues from all agents
    ↓
Enhance with AI explanations (Groq)
```

### 4. Reporting Stage
```
Generate analysis summary
    ↓
    ├─ JSON report (raw data)
    ├─ Web dashboard (interactive)
    └─ PDF report (professional export)
```

---

## 🔌 API Endpoints

### Core Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/analyze/github` | Start analysis from GitHub URL |
| `POST` | `/api/analyze/upload` | Start analysis from uploaded files |
| `GET` | `/api/jobs` | List all analysis jobs |
| `GET` | `/api/jobs/{job_id}` | Get specific job details |
| `GET` | `/api/report/{job_id}` | Get JSON analysis report |
| `GET` | `/api/report/{job_id}/pdf` | Download PDF report |

### Example Request
```bash
# Analyze GitHub repository
curl -X POST http://localhost:8000/api/analyze/github \
  -H "Content-Type: application/json" \
  -d '{"repo_url": "https://github.com/user/project"}'

# Response
{
  "job_id": "abc123",
  "status": "pending",
  "repo_url": "https://github.com/user/project"
}
```

---

## 📈 Analysis Metrics

### Security Metrics
- Total vulnerabilities found
- Severity distribution (Critical/High/Medium/Low/Info)
- Common vulnerability types (CWE classification)
- Files with most security issues

### Quality Metrics
- Code quality score (0-10 scale)
- Style violations count
- Maintainability issues
- Duplicate code detection

### Performance Metrics
- Cyclomatic complexity (per function)
- Maintainability index
- Cognitive complexity
- Performance hotspots

### Coverage Metrics (Python only)
- Line coverage percentage
- Branch coverage percentage
- Uncovered files/functions
- Coverage trends

---

## 🚦 Getting Started

### Prerequisites
- Python 3.13+
- Node.js 18+
- Git
- Groq API key (free at https://console.groq.com)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-org/codeguardian.git
   cd codeguardian
   ```

2. **Backend setup**
   ```bash
   pip install -r requirements.txt
   ```

3. **Frontend setup**
   ```bash
   cd frontend
   npm install
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env and add GROQ_API_KEY
   ```

5. **Start services**
   ```bash
   # Terminal 1: Backend
   python app.py
   
   # Terminal 2: Frontend
   cd frontend && npm run dev
   ```

6. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

---

## 🔮 Future Enhancements

### Planned Features
- [ ] Multi-language Quality Analysis (ESLint for JS, SonarQube integration)
- [ ] CI/CD Pipeline Integration (GitHub Actions, GitLab CI)
- [ ] Database Persistence (PostgreSQL for job history)
- [ ] User Authentication & Authorization
- [ ] Team Collaboration Features
- [ ] Custom Rule Configuration
- [ ] Trend Analysis & Historical Tracking
- [ ] Slack/Email Notifications
- [ ] Docker Containerization
- [ ] Cloud Deployment (AWS/Azure/GCP)

### Scalability Roadmap
- Distributed task queue (Celery/Redis)
- Horizontal scaling for analysis workers
- Result caching for repeated analyses
- Incremental analysis (diff-based)

---

## 📝 Project Structure

```
CodeGuardian/
├── agents/                 # Analysis orchestrators
│   ├── security_agent.py   # Security vulnerability detection
│   ├── quality_agent.py    # Code quality analysis
│   ├── performance_agent.py # Performance metrics
│   └── coverage_agent.py   # Test coverage analysis
├── analyzers/              # Tool wrappers
│   ├── semgrep_analyzer.py # Semgrep integration
│   ├── bandit_analyzer.py  # Bandit integration
│   ├── pylint_analyzer.py  # Pylint integration
│   └── radon_analyzer.py   # Radon integration
├── llm/                    # AI enhancement
│   ├── groq_client.py      # Groq API client
│   └── explanation_engine.py # Issue explanation generator
├── utils/                  # Utilities
│   ├── github_utils.py     # GitHub cloning
│   ├── report_generator.py # JSON reports
│   └── pdf_generator.py    # PDF export
├── core/                   # Core models
│   ├── context.py          # Analysis context
│   └── issue.py            # Issue data model
├── config/                 # Configuration
│   └── config.yaml         # Agent settings
├── frontend/               # React application
│   ├── src/
│   │   ├── pages/          # Page components
│   │   ├── App.jsx         # Main app
│   │   └── App.css         # Styles
│   └── package.json
├── app.py                  # FastAPI backend
├── main.py                 # CLI interface
├── requirements.txt        # Python dependencies
└── .env                    # Environment variables
```

---

## 🤝 Contributing

We welcome contributions! Areas for improvement:
- Additional language support
- New analysis tools integration
- UI/UX enhancements
- Performance optimizations
- Documentation improvements

---

## 📄 License

[Specify your license here]

---

## 📞 Support & Contact

- **Documentation**: See `README.md` and `QUICK_START.md`
- **Issues**: GitHub Issues
- **API Reference**: http://localhost:8000/docs

---

**Built with ❤️ for developers who care about code quality**
