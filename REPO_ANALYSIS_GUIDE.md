# GitHub Repository Analysis Guide

This guide explains how to use CodeGuardian to analyze entire GitHub repositories.

## 🚀 Quick Start

### Basic Repository Analysis

```bash
# Analyze a public GitHub repository
python main.py --repo https://github.com/user/repo
```

This will:
1. Clone the repository to a temporary directory
2. Scan for all Python files
3. Run all agents (Security, Quality, Performance, Testing)
4. Generate an aggregate report
5. Clean up temporary files

### Advanced Options

```bash
# Limit number of files (useful for large repos)
python main.py --repo https://github.com/user/repo --max-files 50

# Skip LLM analysis (faster, no API key needed)
python main.py --repo https://github.com/user/repo --no-llm

# Combine options
python main.py --repo https://github.com/user/repo --max-files 100 --no-llm
```

## 📊 Understanding Reports

### Console Output

During analysis, you'll see:
```
📊 Analyzing 83 Python files...

[1/83] src/main.py
  Issues: 2H, 3M, 5L
  
[2/83] src/utils.py
  ✅ No issues
```

Legend:
- **C** = Critical
- **H** = High
- **M** = Medium
- **L** = Low

### Final Summary

```
================================================================================
📊 CODEGUARDIAN REPOSITORY ANALYSIS REPORT
================================================================================

📦 Repository: user/repo
📁 Path: /tmp/codeguardian_repos/repo
📅 Analysis Date: 2026-01-29 22:39:45

📈 OVERALL STATISTICS
--------------------------------------------------------------------------------
Total Issues Found: 344

By Severity:
  🔴 CRITICAL: 5
  🟡 HIGH: 12
  🔵 MEDIUM: 45
  🟢 LOW: 282

By Category:
  🔒 Security: 62
  ✨ Quality: 125
  ⚡ Performance: 34
  🧪 Testing: 123

⚠️  CRITICAL ISSUES (5)
--------------------------------------------------------------------------------
1. [SQL_INJECTION] src/database.py:45
   Possible SQL injection vector through string-based query...

2. [COMMAND_INJECTION] src/utils.py:123
   User input directly in shell command...
```

### JSON Reports

Reports are saved to `reports/<repo-name>_report.json`:

```json
{
  "metadata": {
    "repository": "user/repo",
    "path": "/path/to/repo",
    "analysis_date": "2026-01-29T22:39:45",
    "codeguardian_version": "1.0.0"
  },
  "statistics": {
    "total_issues": 344,
    "severity_critical": 5,
    "severity_high": 12,
    "category_security": 62,
    "category_code_quality": 125
  },
  "issues": [
    {
      "type": "SQL_INJECTION",
      "severity": "CRITICAL",
      "file_path": "src/database.py",
      "line_number": 45,
      "category": "security",
      "cwe_id": "CWE-89"
    }
  ]
}
```

### File Rankings

See which files have the most issues:

```
📋 FILES WITH MOST ISSUES:
--------------------------------------------------------------------------------
1. src/legacy/old_auth.py
   Total: 45 | C:2 H:8 M:15 L:20
   
2. src/api/endpoints.py
   Total: 32 | C:0 H:5 M:12 L:15
   
3. tests/test_security.py
   Total: 28 | C:0 H:0 M:2 L:26
```

## 🎯 Use Cases

### 1. Evaluate Third-Party Dependencies

```bash
# Analyze a dependency before adding to your project
python main.py --repo https://github.com/org/library
```

### 2. Security Audit

```bash
# Full security audit with AI explanations
python main.py --repo https://github.com/yourorg/yourapp
```

### 3. Code Review for Large PRs

```bash
# Clone PR branch and analyze
git clone -b feature-branch https://github.com/yourorg/yourapp temp-repo
python main.py temp-repo
```

### 4. Legacy Code Assessment

```bash
# Analyze legacy codebases to assess refactoring needs
python main.py --repo https://github.com/org/legacy-project --max-files 200
```

## ⚙️ Configuration

### Excluding Directories

CodeGuardian automatically excludes common directories:
- `.git`, `__pycache__`, `.venv`, `venv`
- `node_modules`, `.tox`, `.pytest_cache`
- `build`, `dist`, `*.egg-info`

### Focusing on Specific Files

Currently, CodeGuardian analyzes all Python files. To focus on specific files:

```bash
# Option 1: Use --max-files to limit scope
python main.py --repo URL --max-files 20

# Option 2: Clone and analyze specific files
git clone https://github.com/user/repo
python main.py repo/src/specific_file.py
```

## 🔧 Troubleshooting

### "Git is not installed"
Install Git: https://git-scm.com/downloads

### "Repository clone timeout"
- Check your internet connection
- Try a smaller repository
- Clone manually and analyze local directory

### "No Python files found"
- Verify repository contains `.py` files
- Check if files are in excluded directories

### Out of Memory
- Use `--max-files` to limit analysis
- Increase system RAM
- Analyze directories individually

### LLM API Errors
- Verify GROQ_API_KEY is set correctly
- Use `--no-llm` for static analysis only
- Check Groq rate limits (30 req/min on free tier)

## 📈 Best Practices

### 1. Start Small
```bash
# Test with limited files first
python main.py --repo URL --max-files 10
```

### 2. Use --no-llm for Initial Scan
```bash
# Fast static analysis first
python main.py --repo URL --no-llm

# Then deep-dive on critical issues with LLM
python main.py critical_file.py
```

### 3. Regular Audits
Set up weekly/monthly scans of your repositories:
```bash
#!/bin/bash
# audit.sh
python main.py --repo https://github.com/yourorg/app1 --max-files 100
python main.py --repo https://github.com/yourorg/app2 --max-files 100
```

### 4. Track Changes Over Time
Save reports with timestamps:
```bash
DATE=$(date +%Y%m%d)
python main.py --repo URL
cp reports/repo_report.json reports/repo_${DATE}.json
```

## 🤖 Automated Analysis (Phase 2)

GitHub Actions integration is ready! See `.github/workflows/README.md` for setup.

**Coming Features:**
- Automatic analysis on every commit
- PR comments with issue summaries
- Build failures on critical issues
- Scheduled security scans
- Historical trend tracking

## 📊 Example: Analyzing Flask

```bash
python main.py --repo https://github.com/pallets/flask --max-files 20
```

Output:
```
📥 Cloning repository: https://github.com/pallets/flask
✅ Repository cloned successfully
🔍 Scanning for Python files...
   Found 83 Python files
⚠️  Limiting analysis to 20 files

📊 Analyzing 20 Python files...
[1/20] src/flask/app.py
  ✅ No issues
...

📊 CODEGUARDIAN REPOSITORY ANALYSIS REPORT
Total Issues Found: 156
  🔒 Security: 45
  ✨ Quality: 78
  ⚡ Performance: 12
  🧪 Testing: 21
```

## 📚 Related Documentation

- [Main README](../README.md) - Project overview
- [Quick Start Guide](../QUICK_START.md) - Getting started
- [GitHub Actions Guide](.github/workflows/README.md) - CI/CD setup
- [Feature Ratings](../FEATURE_RATINGS.md) - Implementation complexity
