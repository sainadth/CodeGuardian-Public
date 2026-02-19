# Phase 2 Activation Checklist

## Quick Setup (5 minutes)

### ☑️ Step 1: Get API Key
- [ ] Visit https://console.groq.com/keys
- [ ] Sign up (free account, no credit card)
- [ ] Create API key
- [ ] Copy key (starts with `gsk_`)

### ☑️ Step 2: Add to GitHub Secrets
- [ ] Go to GitHub repo Settings
- [ ] Click: Secrets and variables → Actions
- [ ] Click: New repository secret
- [ ] Name: `GROQ_API_KEY`
- [ ] Value: Paste your key
- [ ] Click: Add secret

### ☑️ Step 3: Copy Workflow File
- [ ] Download [codeguardian.yml](/.github/workflows/codeguardian.yml)
- [ ] Create folder: `.github/workflows/` (in repo root)
- [ ] Place file there as `.github/workflows/codeguardian.yml`

### ☑️ Step 4: Commit & Push
```bash
git add .github/workflows/codeguardian.yml
git commit -m "Enable CodeGuardian GitHub Actions"
git push origin main
```

### ✨ Done!
- Check **Actions** tab on GitHub
- See "CodeGuardian Analysis" running
- View results and PR comments in future!

---

## 📊 What Runs Automatically

| Event | Trigger | Result |
|-------|---------|--------|
| Push to main | Every commit | Analysis + Report |
| Pull Request | Every PR | Analysis + PR Comment |
| Manual | Actions → Run workflow | On-demand analysis |

---

## 📚 Full Setup Guide

👉 [Complete GitHub Actions Setup Guide](./GITHUB_ACTIONS_SETUP.md)

---

## ❓ Common Questions

**Q: Is it really free?**
A: Yes! GitHub Actions + Groq free tier = $0

**Q: What if I have a private repo?**
A: Works perfectly! Your code stays private, API key in secrets.

**Q: Will my repo be analyzed by others?**
A: No! CodeGuardian runs in your private GitHub Actions environment.

---

*Last Updated: January 30, 2026*
