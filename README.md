# CodeGuardian - Multi-Agent Code Review & Security Analysis System

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Languages](https://img.shields.io/badge/languages-multiple-green.svg)](docs/MULTI_LANGUAGE_SUPPORT.md)

**Graduate Capstone Project - Nexus**

Revolutionary multi-agent system that coordinates specialist AI agents to provide comprehensive code review with security, performance, quality, and testing analysis.

**🌐 Languages it can scan:** Python, JavaScript, TypeScript, Java, Go, Rust, C/C++, Ruby, PHP, C#, Kotlin, Swift and Scala. The evaluation repositories contained Python, JavaScript/JSX and Shell, so the other languages are supported but not evaluated.

---

## 🚀 Quick Start

### Option A: Web Application (Recommended)

```bash
# 1. Clone and setup
git clone <your-repo-url>
cd CodeGuardian
python -m venv venv

# 2. Activate environment
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# 3. Install dependencies
pip install -r requirements.txt
cd frontend && npm install && cd ..

# 4. Configure API key
echo "GROQ_API_KEY=your_key_here" > .env

# 5. Launch web app
start.bat  # Windows
./start.sh  # Linux/Mac
```

**Access at:** http://localhost:3000

### Option B: Command Line Interface

```bash
# 1-3: Same as above

# 4. Get Groq API Key (FREE)
# Visit https://console.groq.com/keys
# Sign up and create API key

# 5. Configure environment
echo "GROQ_API_KEY=your_key_here" > .env

# 6. Run Analysis

```bash
# Analyze a single Python file
python main.py examples/vulnerable_code.py

# Analyze without LLM (faster, no API key needed)
python main.py examples/vulnerable_code.py --no-llm

# Analyze an entire GitHub repository
python main.py --repo https://github.com/user/repo

# Analyze repository with limits
python main.py --repo https://github.com/user/repo --max-files 50 --no-llm
```

---

## 📋 Features

### ✅ Phase 1 - Core Analysis
✅ **Multi-Language Support** - Python, JS, TS, Java, Go, Rust, C/C++ and others  
✅ **Security Agent** - Bandit + Semgrep, OWASP Top 10 detection  
✅ **Quality Agent** - Pylint + ESLint + Semgrep for code quality  
✅ **Performance Agent** - Radon + Semgrep for complexity analysis  
✅ **Test Coverage Agent** - Missing test detection  
✅ **GitHub Repository Analysis** - Analyze entire repos with aggregate reports  
✅ **Groq LLM Integration** - FREE tier AI-powered explanations  
✅ **Context Detection** - Auto-detect project type and criticality  
✅ **JSON Reports** - Exportable analysis reports  

📚 **[Multi-Language Guide →](MULTI_LANGUAGE_SUPPORT.md)** See all supported languages!  

### ✅ Phase 2 - Web Application (NOW LIVE! 🌐)
✅ **React Frontend** - Modern, responsive web interface  
✅ **FastAPI Backend** - High-performance REST API  
✅ **Real-time Analysis** - Live progress tracking  
✅ **Job Management** - Background processing with job queue  
✅ **PDF Reports** - Professional, downloadable analysis reports  
✅ **Multiple Input Methods** - File upload, GitHub URL, or paste code  
✅ **Interactive Results** - Filterable, searchable issue lists  

### ✅ Phase 3 - GitHub Actions (NOW AVAILABLE! 🎉)
✅ **GitHub Actions CI/CD** - Automated analysis on push/PR  
✅ **PR Comments** - Auto-post analysis summaries  
✅ **Artifact Reports** - Detailed JSON reports per run  
✅ **Manual Trigger** - Run analysis on-demand  
✅ **Critical Detection** - Fail workflow on critical issues  

📚 **[Setup Guide →](./GITHUB_ACTIONS_SETUP.md)** Follow 4 simple steps to activate!

### 🔜 Coming Soon (Phase 3+)
🔜 **Multi-Agent Orchestrator** - Coordinate all agents with voting  
🔜 **Conflict Resolution** - LLM-powered debate mechanism  
🔜 **HTML Reports** - Interactive web-based reports  
🔜 **Multi-language Support** - C++, Rust, JavaScript analysis  

---

## 🏗️ Architecture

```
TIER 1: Detection (Static Tools)
  ├─ Bandit (Security)
  ├─ Pylint (Quality)
  ├─ Radon (Performance)
  └─ Coverage.py (Testing)

TIER 2: Intelligence (LLM)
  ├─ Issue Explanations
  ├─ Fix Suggestions
  └─ Context-Aware Severity

TIER 3: Orchestration (LLM)
  ├─ Multi-Agent Debate
  ├─ Conflict Resolution
  └─ Consensus Building
```

---

## 💰 Cost

**Total: $0** (with Groq free tier)

- ✅ All static analysis tools: FREE
- ✅ Groq API free tier: 30 req/min, unlimited
- ✅ No credit card required

---

## 📖 Usage Examples

### Analyze Python File
```bash
python main.py path/to/your_code.py
```

### Analyze JavaScript/TypeScript File
```bash
python main.py src/App.tsx
python main.py api/server.js
```

### Analyze Java/Go/Rust File
```bash
python main.py Main.java
python main.py main.go
python main.py lib.rs
```

### Analyze Multi-Language Repository
```bash
# Automatically detects and analyzes all supported languages
python main.py --repo https://github.com/user/multi-lang-project
```

### Analyze Without LLM (Faster)
```bash
python main.py path/to/your_code.py --no-llm
```

### Example Output
```
🔍 CodeGuardian - Multi-Agent Code Review & Security Analysis
======================================================================

📁 Analyzing: examples/vulnerable_code.py
🏗️  Project Type: web_application
🔒 Data Sensitivity: medium
⚠️  Criticality: medium

⚙️  Initializing Security Agent...
🔍 Running security analysis...

📊 Analysis Summary:
   Total Issues: 7
   🔴 CRITICAL: 2
   🟡 HIGH: 3
   🔵 MEDIUM: 2

📋 Detailed Issues:

──────────────────────────────────────────────────────────────────────
Issue #1: CRITICAL - B608
──────────────────────────────────────────────────────────────────────

📍 Location: examples/vulnerable_code.py:13
🔧 Agent: SecurityAgent
🏷️  CWE: CWE-89

📋 Issue:
   Possible SQL injection vector through string-based query construction

💻 Code:
   query = f"SELECT * FROM users WHERE id = {user_id}"

📖 Explanation:
   This code constructs an SQL query using string formatting with user input,
   which allows attackers to inject malicious SQL commands...

✅ Suggested Fix:
   query = "SELECT * FROM users WHERE id = ?"
   cursor.execute(query, (user_id,))
```

---

## 🧪 Testing

```bash
# Run on example vulnerable code
python main.py examples/vulnerable_code.py

# Expected: 7 security issues found
# - 2 CRITICAL (SQL injection, exec with user input)
# - 3 HIGH (hardcoded password, command injection, weak crypto)
# - 2 MEDIUM (weak random, path traversal)
```

---

## 📁 Project Structure

```
CodeGuardian/
├── app.py               # FastAPI web server
├── main.py              # CLI interface
├── start.bat/sh         # Launch scripts
├── requirements.txt     # Python dependencies
├── agents/              # Specialist agents
│   ├── security_agent.py
│   ├── quality_agent.py
│   ├── performance_agent.py
│   └── coverage_agent.py
├── analyzers/           # Static analysis tool wrappers
│   ├── bandit_analyzer.py
│   ├── pylint_analyzer.py
│   ├── radon_analyzer.py
│   └── semgrep_analyzer.py
├── llm/                 # LLM integration
│   ├── llm_interface.py
│   ├── groq_client.py
│   └── explanation_engine.py
├── core/                # Core functionality
│   ├── issue.py
│   └── context.py
├── utils/               # Utilities
│   ├── github_utils.py
│   ├── report_generator.py
│   └── pdf_generator.py
├── frontend/            # React web application
│   ├── src/
│   │   ├── pages/
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
├── config/              # Configuration files
│   └── config.yaml
├── examples/            # Test files
├── reports/             # Generated reports (gitignored)
└── tests/               # Unit tests
```

---

## 🔧 Configuration

Edit `config/config.yaml` to customize:

```yaml
llm:
  model: "llama-3.2-90b-text-preview"  # or llama-3.2-3b-preview
  temperature: 0.3
  max_tokens: 500

agents:
  security:
    enabled: true
    use_llm_enhancement: true
```

---

## 🐛 Troubleshooting

### "Bandit is not installed"
```bash
pip install bandit
```

### "Groq API key not found"
1. Create `.env` file from `.env.example`
2. Add your API key: `GROQ_API_KEY=your_key_here`
3. Get free key: https://console.groq.com/keys

### "No module named 'agents'"
Make sure you're in the project root directory when running:
```bash
python main.py examples/vulnerable_code.py
```

---

## 📚 Documentation

- [Multi-Language Support Guide](docs/MULTI_LANGUAGE_SUPPORT.md)
- [Web Application Guide](WEB_APP_README.md) - Full web interface documentation
- [GitHub Actions Setup](GITHUB_ACTIONS_SETUP.md) - CI/CD integration
- [Full Project Details](project.md)
- [Feature Ratings](FEATURE_RATINGS.md)
- [Implementation Guide](IMPLEMENTATION_GUIDE.md)

---

## 🎯 Roadmap

**Week 1 (Current):** ✅ Security Agent + Groq LLM  
**Week 2-3:** Quality, Performance, Test agents  
**Week 4-6:** Multi-agent orchestrator  
**Week 7-9:** Debate mechanism (research contribution!)  
**Week 10-12:** Evaluation and benchmarking  

---

## 👥 Team

**Nexus** - 3-person graduate capstone team  
**Domain:** Agentic AI and Software Engineering  
**Timeline:** 18 weeks  

---

## 📄 License

MIT License - See LICENSE file for details

---

## 🤝 Contributing

This is a graduate capstone project. After completion, we welcome contributions!

---

## 📞 Support

For issues or questions:
1. Check documentation in `docs/` folder
2. Review troubleshooting section above
3. Create GitHub issue

---

**Built with ❤️ using Groq, Bandit, and open-source tools**

**Status:** 🟢 Active Development (Week 1 Complete!)
