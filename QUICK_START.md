# 🚀 CodeGuardian Quick Start Guide

**Congratulations!** Your MVP is up and running! 🎉

---

## ✅ What's Working Now

✅ **Project Structure** - All folders and files created  
✅ **Security Agent** - Bandit integration working  
✅ **Groq LLM Client** - Ready for API integration  
✅ **Issue Detection** - Finding 6 security issues in example code  
✅ **Context Detection** - Auto-detecting project type and sensitivity  
✅ **Colored Output** - Beautiful terminal formatting  

---

## 🧪 Test It Now (Without LLM)

```bash
# Activate virtual environment
cd D:\San\CodeGuardian
venv\Scripts\activate

# Test on vulnerable code (NO API key needed)
python main.py examples/vulnerable_code.py --no-llm
```

**Expected Output:**
- ✅ 6 security issues detected
- 🟡 2 HIGH (command injection, weak MD5)
- 🔵 2 MEDIUM (SQL injection, exec)
- 🟢 2 LOW (hardcoded password, weak random)

---

## 🔑 Enable LLM Features (Optional)

### Step 1: Get FREE Groq API Key
1. Visit: https://console.groq.com/keys
2. Sign up (free, no credit card)
3. Create API key
4. Copy the key

### Step 2: Add to .env File
```bash
# Edit .env file
notepad .env

# Add your key:
GROQ_API_KEY=gsk_your_key_here
```

### Step 3: Test with LLM Enhancements
```bash
python main.py examples/vulnerable_code.py
```

**You'll get:**
- ✅ All basic detections
- 🤖 AI-powered explanations
- 💡 Fix suggestions
- 📚 Learning resources
- 🎯 Context-aware severity

---

## 📝 Test on Your Own Code

```bash
# Analyze any Python file
python main.py path/to/your_file.py

# Or without LLM
python main.py path/to/your_file.py --no-llm
```

---

## 🎯 Current Capabilities

### TIER 1: Detection (Working!)
- ✅ Bandit security scanner
- ✅ OWASP Top 10 detection
- ✅ CWE mapping
- ✅ Severity classification

### TIER 2: Intelligence (Ready, needs API key)
- 🔑 LLM explanations (Groq)
- 🔑 Fix suggestions
- 🔑 Context-aware severity
- 🔑 Learning resources

### TIER 3: Orchestration (Coming Soon)
- 🔜 Multi-agent debate
- 🔜 Conflict resolution
- 🔜 Consensus building

---

## 📊 What the Output Means

```
🔴 CRITICAL - Fix immediately! (None in example)
🟡 HIGH     - Security risk, fix soon (2 found)
🔵 MEDIUM   - Should be fixed (2 found)
🟢 LOW      - Minor issue (2 found)
```

---

## 🛠️ Next Steps

### Week 1 (Current):
- [x] Security Agent working
- [x] Bandit integration
- [x] Basic testing
- [ ] Get Groq API key and test LLM features

### Week 2:
- [ ] Add Quality Agent (Pylint)
- [ ] Add Performance Agent (Radon)
- [ ] Test on real codebases

### Week 3-4:
- [ ] Multi-agent orchestrator
- [ ] Conflict detection
- [ ] Basic debate mechanism

---

## 🐛 Troubleshooting

### "Bandit is not installed"
```bash
venv\Scripts\python.exe -m pip install bandit
```

### "File not found"
Make sure you're in the CodeGuardian directory:
```bash
cd D:\San\CodeGuardian
```

### "LLM features not working"
1. Check .env file has GROQ_API_KEY
2. Get free key from https://console.groq.com/keys
3. Or use `--no-llm` flag

---

## 📚 Files Created

```
CodeGuardian/
├── agents/
│   ├── security_agent.py      ✅ Working!
│   └── base_agent.py
├── analyzers/
│   └── bandit_analyzer.py     ✅ Working!
├── llm/
│   ├── groq_client.py         ✅ Ready
│   └── explanation_engine.py
├── core/
│   ├── issue.py
│   └── context.py
├── examples/
│   └── vulnerable_code.py     ✅ Test file
├── main.py                    ✅ Working!
├── requirements.txt
└── .env                       📝 Add API key here
```

---

## 💡 Tips

1. **Start without LLM** - Test basic detection first
2. **Use example code** - `vulnerable_code.py` has 6+ issues
3. **Check .env** - Make sure API key is set correctly
4. **Read output** - Each issue shows location, CWE, and code

---

## 🎓 Learning Resources

- **OWASP Top 10:** https://owasp.org/www-project-top-ten/
- **CWE Database:** https://cwe.mitre.org/
- **Groq Docs:** https://console.groq.com/docs/quickstart
- **Bandit Docs:** https://bandit.readthedocs.io/

---

## 📞 Need Help?

1. Check [README.md](README.md) for full documentation
2. Review [project.md](project.md) for architecture details
3. See [FEATURE_RATINGS.md](FEATURE_RATINGS.md) for roadmap

---

**Status:** ✅ Week 1 MVP Complete!

**Next:** Get Groq API key to unlock LLM features, then move to Week 2 (Quality & Performance agents)

🎉 **Great start! Your multi-agent code review system is live!** 🎉
