# GitHub Actions Integration Guide

This directory contains GitHub Actions workflows for automated code analysis.

## 🚀 Quick Setup

### 1. Copy Workflow to Your Repository

Copy the `codeguardian.yml` file to your repository:

```bash
mkdir -p .github/workflows
cp path/to/CodeGuardian/.github/workflows/codeguardian.yml .github/workflows/
```

### 2. Add Groq API Key as Secret

1. Go to your repository on GitHub
2. Navigate to **Settings** → **Secrets and variables** → **Actions**
3. Click **New repository secret**
4. Name: `GROQ_API_KEY`
5. Value: Your API key from https://console.groq.com/keys
6. Click **Add secret**

### 3. Update Workflow Configuration

Edit `.github/workflows/codeguardian.yml` and update:

```yaml
# Line ~30: Replace with your CodeGuardian repository
git clone https://github.com/YOUR_USERNAME/CodeGuardian.git codeguardian
```

### 4. Commit and Push

```bash
git add .github/workflows/codeguardian.yml
git commit -m "Add CodeGuardian automated analysis"
git push
```

## 📋 Workflow Features

### Automatic Triggers
- ✅ Runs on every push to `main`, `master`, `develop` branches
- ✅ Runs on every pull request
- ✅ Can be manually triggered from Actions tab

### Analysis Features
- 🔒 Security analysis (Bandit)
- ✨ Code quality (Pylint)
- ⚡ Performance (Radon)
- 🧪 Test coverage
- 🤖 AI-powered explanations (via Groq)

### Outputs
- 📊 JSON report uploaded as artifact (available for 30 days)
- 💬 Comment on PR with summary
- ❌ Fails build if CRITICAL issues found

## 🔧 Customization

### Analyze More/Fewer Files

```yaml
python main.py --repo ${{ github.server_url }}/${{ github.repository }} \
  --max-files 200  # Increase from default 100
```

### Disable LLM Analysis

```yaml
python main.py --repo ${{ github.server_url }}/${{ github.repository }} \
  --no-llm  # Skip AI-powered explanations
```

### Change Trigger Branches

```yaml
on:
  push:
    branches:
      - main
      - staging
      - production
```

### Schedule Regular Scans

```yaml
on:
  schedule:
    - cron: '0 0 * * 0'  # Every Sunday at midnight
    - cron: '0 0 * * 3'  # Every Wednesday at midnight
```

## 📊 Viewing Results

### 1. Check Workflow Status
Go to **Actions** tab in your repository

### 2. Download Reports
1. Click on a workflow run
2. Scroll to **Artifacts** section
3. Download `codeguardian-report`

### 3. View PR Comments
Pull requests will automatically receive a summary comment

## 🔒 Security Considerations

- API keys are stored as encrypted secrets
- Reports are private to repository members
- Critical issues fail the build to prevent merging vulnerable code

## 🐛 Troubleshooting

### Workflow Fails with "API Key Not Found"
- Verify `GROQ_API_KEY` is added to repository secrets
- Check secret name matches exactly (case-sensitive)

### No Report Generated
- Check if Python files exist in repository
- Verify `--max-files` limit isn't too low
- Review workflow logs for errors

### Build Always Fails
- Check if critical issues exist in codebase
- Temporarily remove the "Fail if critical" step while fixing issues

## 📚 Additional Resources

- [GitHub Actions Documentation](https://docs.github.com/en/actions)
- [CodeGuardian Documentation](../README.md)
- [Groq API Documentation](https://console.groq.com/docs)
