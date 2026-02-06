# Phase 2: GitHub Actions Setup & Activation Guide

## 🚀 Overview

CodeGuardian is now ready for **Phase 2 deployment**: Automated CI/CD integration through GitHub Actions. This guide enables automated code review on every push and pull request.

**What's Included:**
- Automatic code analysis on push/PR events
- PR comments with issue summaries
- Artifact reports for detailed review
- Manual workflow trigger option
- Fail-on-critical detection

---

## ✅ Prerequisites

1. **GitHub Account** with push/admin access to a repository
2. **Groq API Key** (free tier available):
   - Get it from: https://console.groq.com/keys
   - Free tier includes 30 requests/minute (sufficient for most repos)
3. **Repository** where you want to enable CodeGuardian

---

## 📋 Step 1: Get Your Groq API Key

### Create Groq Account (Free)
1. Go to https://console.groq.com/keys
2. Sign up or log in
3. Click **"Create API Key"**
4. Copy the key (starts with `gsk_`)
5. **Keep this secret!** Don't share or commit to version control

**Note:** Free tier provides 30 requests/minute, sufficient for typical CI/CD usage.

---

## 📋 Step 2: Add API Key to GitHub Secrets

### For Your Repository:

1. **Go to Repository Settings**
   - Navigate to your GitHub repository
   - Click **Settings** (top menu)

2. **Open Secrets & Variables**
   - Click **Secrets and variables** → **Actions** (left sidebar)

3. **Create New Secret**
   - Click **"New repository secret"** (green button)
   - **Name:** `GROQ_API_KEY`
   - **Value:** Paste your Groq API key (e.g., `gsk_...`)
   - Click **"Add secret"**

✅ Your API key is now securely stored and won't be exposed in logs.

---

## 📋 Step 3: Add GitHub Actions Workflow

### Option A: Copy Workflow File (Recommended)

1. **Create Directory Structure**
   ```bash
   mkdir -p .github/workflows
   ```

2. **Copy Workflow File**
   - Copy [codeguardian.yml](/.github/workflows/codeguardian.yml) to your repository
   - Location: `.github/workflows/codeguardian.yml`

3. **Update Repository URL** (if needed)
   - Open the workflow file
   - Find line with `git clone https://github.com/YOUR_USERNAME/CodeGuardian.git`
   - Replace `YOUR_USERNAME` with your GitHub username or use: `https://github.com/codeguardian/codeguardian.git`

### Option B: Create Workflow from Scratch

Create `.github/workflows/codeguardian.yml`:

```yaml
name: CodeGuardian Analysis

on:
  push:
    branches: [main, master, develop]
  pull_request:
    branches: [main, master, develop]
  workflow_dispatch:

jobs:
  analyze:
    name: Code Analysis
    runs-on: ubuntu-latest
    
    steps:
      - name: 📥 Checkout repository
        uses: actions/checkout@v4
      
      - name: 🐍 Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'
          cache: 'pip'
      
      - name: 📦 Install CodeGuardian
        run: |
          git clone https://github.com/codeguardian/codeguardian.git codeguardian
          cd codeguardian
          pip install -r requirements.txt
      
      - name: 🔍 Run Analysis
        env:
          GROQ_API_KEY: ${{ secrets.GROQ_API_KEY }}
        run: |
          cd codeguardian
          echo "GROQ_API_KEY=$GROQ_API_KEY" > .env
          echo "LLM_MODEL=llama-3.3-70b-versatile" >> .env
          python main.py --repo ${{ github.server_url }}/${{ github.repository }} --max-files 100
      
      - name: 📊 Upload Report
        if: always()
        uses: actions/upload-artifact@v4
        with:
          name: codeguardian-report
          path: codeguardian/reports/*.json
          retention-days: 30
      
      - name: 💬 Comment on PR
        if: github.event_name == 'pull_request'
        uses: actions/github-script@v7
        with:
          script: |
            const fs = require('fs');
            const reportPath = 'codeguardian/reports/';
            const files = fs.readdirSync(reportPath);
            const jsonFile = files.find(f => f.endsWith('.json'));
            
            if (!jsonFile) return;
            
            const report = JSON.parse(fs.readFileSync(reportPath + jsonFile, 'utf8'));
            const stats = report.statistics || {};
            
            const body = `## 🔍 CodeGuardian Analysis
            
| Metric | Count |
|--------|-------|
| Total Issues | ${stats.total_issues || 0} |
| 🔴 Critical | ${stats.severity_critical || 0} |
| 🟡 High | ${stats.severity_high || 0} |
| 🔵 Medium | ${stats.severity_medium || 0} |
| 🟢 Low | ${stats.severity_low || 0} |

**📎 Full report:** Check artifacts for detailed analysis.`;
            
            github.rest.issues.createComment({
              issue_number: context.issue.number,
              owner: context.repo.owner,
              repo: context.repo.repo,
              body: body
            });
```

---

## 📋 Step 4: Commit & Push

```bash
# Add the workflow file
git add .github/workflows/codeguardian.yml

# Commit
git commit -m "Enable CodeGuardian GitHub Actions"

# Push to trigger first analysis
git push origin main
```

---

## 🎯 What Happens Next

### Automatic Triggers:

1. **On Push** (to main/master/develop)
   - Analyzes all Python files
   - Generates report
   - Uploads artifacts

2. **On Pull Request**
   - Analyzes PR changes
   - Posts summary comment
   - Generates report
   - Fails if critical issues found

3. **Manual Trigger** (workflow_dispatch)
   - Click "Run workflow" on Actions tab
   - Useful for testing or re-analyzing

---

## 📊 Viewing Results

### GitHub Actions Tab:

1. Go to **Actions** tab in your repository
2. Click on the latest workflow run
3. View job output and logs
4. Check **Artifacts** for JSON reports

### PR Comments:

When CodeGuardian analyzes PRs:
- Posts automated comment with issue summary
- Shows severity breakdown
- Links to detailed report

### Download Report:

1. Go to **Actions** → Recent run
2. Scroll to **Artifacts**
3. Download `codeguardian-report` zip
4. Extract `*_report.json`

---

## 🔧 Configuration Options

### Max Files (Performance)

For large repositories, limit analysis:

```yaml
python main.py --repo ${{ github.server_url }}/${{ github.repository }} --max-files 50
```

Options:
- `--max-files 50` - First 50 Python files
- `--max-files 100` - First 100 Python files (default)
- `--max-files 500` - All up to 500 files

### Skip LLM Analysis

Faster analysis without Groq API:

```yaml
python main.py --repo ${{ github.server_url }}/${{ github.repository }} --no-llm
```

### Schedule Regular Scans

Add to workflow `on` section:

```yaml
on:
  schedule:
    - cron: '0 0 * * 0'  # Every Sunday at midnight UTC
```

---

## ❌ Troubleshooting

### "API Key Not Found"
- ✅ Check API key is added to repository secrets
- ✅ Secret name must be exactly `GROQ_API_KEY`
- ✅ Verify key format starts with `gsk_`

### "Python files not found"
- ✅ Repository must have `.py` files
- ✅ Check repository is public or workflow has correct permissions
- ✅ Verify `--max-files` isn't set too low

### "Analysis times out"
- ✅ Reduce `--max-files` value
- ✅ Remove `--no-llm` to enable faster analysis
- ✅ Check if LLM rate limits reached (30 req/min free tier)

### "Permission denied" on upload
- ✅ Check GitHub token permissions (usually auto-configured)
- ✅ Verify workflow has `contents: write` permission

---

## 📈 Best Practices

### 1. **Gradual Rollout**
- Start with `--max-files 50` to test
- Increase as needed for your project

### 2. **Security**
- ✅ Never commit `.env` files
- ✅ Store API keys only in GitHub Secrets
- ✅ Rotate API keys periodically

### 3. **Performance**
- ✅ Use `--no-llm` for faster CI feedback
- ✅ Limit files for large repositories
- ✅ Consider scheduling separate deep analysis

### 4. **Monitoring**
- ✅ Review action logs regularly
- ✅ Track issue trends in reports
- ✅ Adjust rules as needed

---

## 🆘 Support

### Common Issues:

**Q: Can I use this with private repositories?**
A: Yes! The workflow clones your repo and analyzes locally. API key is stored securely in secrets.

**Q: Will this work with monorepos?**
A: Yes! Set appropriate `--max-files` limit to analyze subset of the codebase.

**Q: Can I customize analysis rules?**
A: Currently uses Bandit, Pylint, Radon defaults. Custom rules coming in future phases.

**Q: How much does this cost?**
A: GitHub Actions + Groq free tier = **Free!** (within rate limits)

---

## ✨ What's Next (Phase 2+)

- [ ] Multi-agent orchestrator enhancements
- [ ] Debate mechanism for conflicting detections
- [ ] Multi-language support (JavaScript, Java, Go)
- [ ] Custom rulesets and configurations
- [ ] Web dashboard for report visualization
- [ ] Slack/Teams integration

---

## 📚 Additional Resources

- [Groq API Docs](https://console.groq.com/docs)
- [GitHub Actions Docs](https://docs.github.com/en/actions)
- [CodeGuardian README](./README.md)
- [Quick Start Guide](./QUICK_START.md)

---

**Ready?** Start by getting your [Groq API Key](https://console.groq.com/keys) and following Steps 1-4 above!

*Last Updated: January 30, 2026*
