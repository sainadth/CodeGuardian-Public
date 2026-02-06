# Multi-Language Support Guide

CodeGuardian now supports **15+ programming languages** for comprehensive code analysis!

## 🌐 Supported Languages

### Fully Supported
- ✅ **Python** (.py) - All agents fully supported
- ✅ **JavaScript** (.js, .mjs, .cjs) - Security, Quality, Performance
- ✅ **TypeScript** (.ts, .tsx) - Security, Quality, Performance
- ✅ **Java** (.java) - Security, Quality, Performance
- ✅ **Go** (.go) - Security, Quality, Performance
- ✅ **Rust** (.rs) - Security, Quality, Performance
- ✅ **C/C++** (.c, .cpp, .h, .hpp) - Security, Quality, Performance

### Partially Supported (Security & Basic Quality)
- 🟡 **Ruby** (.rb)
- 🟡 **PHP** (.php)
- 🟡 **C#** (.cs)
- 🟡 **Kotlin** (.kt, .kts)
- 🟡 **Swift** (.swift)
- 🟡 **Scala** (.scala)
- 🟡 **React/JSX** (.jsx)

---

## 🔧 Analysis Tools by Language

### Python
| Agent | Tool | Coverage |
|-------|------|----------|
| Security | Bandit + Semgrep | ⭐⭐⭐⭐⭐ |
| Quality | Pylint | ⭐⭐⭐⭐⭐ |
| Performance | Radon | ⭐⭐⭐⭐⭐ |
| Coverage | Coverage.py | ⭐⭐⭐⭐⭐ |

### JavaScript/TypeScript
| Agent | Tool | Coverage |
|-------|------|----------|
| Security | Semgrep | ⭐⭐⭐⭐ |
| Quality | ESLint | ⭐⭐⭐⭐ |
| Performance | ESLint + Semgrep | ⭐⭐⭐ |
| Coverage | Not yet implemented | 🟡 |

**Required:** Node.js and npm/npx

### Java
| Agent | Tool | Coverage |
|-------|------|----------|
| Security | Semgrep | ⭐⭐⭐⭐ |
| Quality | Semgrep | ⭐⭐⭐ |
| Performance | Semgrep | ⭐⭐⭐ |
| Coverage | Not yet implemented | 🟡 |

### Go, Rust, C/C++, Ruby, PHP, C#, Kotlin, Swift, Scala
| Agent | Tool | Coverage |
|-------|------|----------|
| Security | Semgrep | ⭐⭐⭐⭐ |
| Quality | Semgrep | ⭐⭐⭐ |
| Performance | Semgrep | ⭐⭐⭐ |
| Coverage | Not yet implemented | 🟡 |

---

## 📦 Installation

### 1. Python Dependencies (Required)
```bash
pip install -r requirements.txt
```

This installs:
- `bandit` - Python security
- `semgrep` - Multi-language security & quality
- `pylint` - Python quality
- `radon` - Python complexity
- Other core dependencies

### 2. JavaScript/TypeScript Support (Optional)
For ESLint support (better JS/TS quality analysis):

```bash
# Install Node.js from https://nodejs.org/
# Then ESLint will be auto-downloaded via npx on first use
```

Or install globally:
```bash
npm install -g eslint
```

---

## 🚀 Usage Examples

### Analyze Python File
```bash
python main.py examples/vulnerable_code.py
```

### Analyze JavaScript File
```bash
# Create a sample JS file
echo "var password = '12345'; eval(userInput);" > test.js

# Analyze it
python main.py test.js
```

### Analyze TypeScript File
```bash
python main.py src/App.tsx
```

### Analyze Java File
```bash
python main.py src/Main.java
```

### Analyze Entire Multi-Language Repository
```bash
python main.py --repo https://github.com/user/multi-lang-project
```

---

## 🎯 Agent Capabilities by Language

### SecurityAgent
**Detects:**
- SQL Injection (all languages)
- XSS vulnerabilities (JS, TS, PHP, Ruby)
- Command Injection (all languages)
- Hardcoded secrets (all languages)
- Weak cryptography (all languages)
- Path traversal (all languages)
- OWASP Top 10 issues

**Languages:** Python, JavaScript, TypeScript, Java, Go, Rust, C/C++, Ruby, PHP, C#, Kotlin, Swift, Scala

### QualityAgent
**Detects:**
- Code smells
- Style violations
- Best practice violations
- Unused variables
- Magic numbers
- Complexity issues

**Best Support:** Python (Pylint), JavaScript/TypeScript (ESLint)
**Good Support:** All Semgrep-supported languages

### PerformanceAgent
**Detects:**
- High cyclomatic complexity
- Deep nesting
- Long functions
- Code duplication
- Maintainability issues

**Best Support:** Python (Radon)
**Good Support:** All Semgrep-supported languages

### CoverageAgent
**Current Support:** Python only (Coverage.py)
**Future:** JavaScript (Jest/NYC), Java (JaCoCo), Go (go test)

---

## 🔍 Detection Capabilities

### What CodeGuardian Can Detect Across All Languages

#### Security Issues ✅
- ✅ SQL Injection
- ✅ Cross-Site Scripting (XSS)
- ✅ Command Injection
- ✅ Hardcoded Passwords/Secrets
- ✅ Weak Cryptography
- ✅ Path Traversal
- ✅ Insecure Deserialization
- ✅ SSRF (Server-Side Request Forgery)
- ✅ XXE (XML External Entities)
- ✅ Authentication/Authorization Flaws

#### Code Quality Issues ✅
- ✅ Unused Variables
- ✅ Dead Code
- ✅ Code Duplication
- ✅ Long Functions
- ✅ Magic Numbers
- ✅ Naming Conventions
- ✅ Comment Quality

#### Performance Issues ✅
- ✅ High Complexity Functions
- ✅ Deep Nesting
- ✅ Inefficient Loops
- ✅ Resource Leaks
- ✅ Blocking Operations

---

## 🛠️ Tool Comparison

### Semgrep (Multi-Language)
**Pros:**
- Supports 15+ languages
- Fast pattern matching
- Community rulesets
- Regular updates

**Cons:**
- Less detailed than language-specific tools
- May have false positives
- Requires internet for rule updates

### Language-Specific Tools

**Python:** Bandit, Pylint, Radon
- More accurate
- Language-specific patterns
- No network required

**JavaScript/TypeScript:** ESLint
- Industry standard
- Extensive plugin ecosystem
- Configurable rules

---

## 📊 Example Multi-Language Analysis

### Project Structure
```
my-app/
├── backend/
│   ├── api.py          # Python
│   └── utils.py        # Python
├── frontend/
│   ├── App.tsx         # TypeScript
│   └── api.ts          # TypeScript
└── services/
    └── Worker.java     # Java
```

### Command
```bash
python main.py --repo https://github.com/user/my-app
```

### Output
```
📊 Language Distribution:
   - Python: 45 files
   - TypeScript: 32 files
   - Java: 8 files

🔍 Analysis Results:
   SecurityAgent: 12 issues found
   QualityAgent: 28 issues found
   PerformanceAgent: 7 issues found
   CoverageAgent: 3 files missing tests

📁 Report: reports/abc123_report.json
```

---

## 🎓 Best Practices

### 1. Install Semgrep for Multi-Language Support
```bash
pip install semgrep
```

### 2. For Best JavaScript/TypeScript Analysis
```bash
# Ensure Node.js is installed
node --version

# ESLint will auto-install via npx
```

### 3. Run Analysis on Entire Repos
```bash
# Analyzes all supported file types
python main.py --repo https://github.com/user/repo
```

### 4. Use LLM Enhancement for Critical Issues
```bash
# Set your Groq API key
echo "GROQ_API_KEY=your_key" > .env

# Run with LLM (default)
python main.py multi-lang-file.js
```

---

## 🔧 Troubleshooting

### "Semgrep not available"
```bash
pip install semgrep
```

### "Node.js/npm not found" (for ESLint)
1. Install Node.js from https://nodejs.org/
2. Verify: `node --version`
3. ESLint will auto-download via npx

### "Unsupported file type"
Check if your file extension is in the supported list above. If it should be supported, please create an issue.

### False Positives
Some Semgrep rules may have false positives. We're continuously improving rule selection.

---

## 🚀 Future Enhancements

### Planned Support
- 🔜 **Coverage Analysis:** JavaScript (Jest), Java (JaCoCo), Go (go test)
- 🔜 **Language-Specific Tools:** Clippy (Rust), RuboCop (Ruby), PHPStan (PHP)
- 🔜 **Performance:** ESLint complexity plugins for JS/TS
- 🔜 **More Languages:** Elixir, Haskell, OCaml

---

## 📚 Additional Resources

- [Semgrep Documentation](https://semgrep.dev/docs/)
- [ESLint Documentation](https://eslint.org/docs/)
- [Bandit Documentation](https://bandit.readthedocs.io/)
- [Pylint Documentation](https://pylint.readthedocs.io/)

---

## ✅ Language Support Matrix

| Language | Security | Quality | Performance | Coverage |
|----------|----------|---------|-------------|----------|
| Python | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| JavaScript | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ | 🟡 |
| TypeScript | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ | 🟡 |
| Java | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ | 🟡 |
| Go | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ | 🟡 |
| Rust | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ | 🟡 |
| C/C++ | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ | 🟡 |
| Ruby | ⭐⭐⭐ | ⭐⭐ | ⭐⭐ | 🟡 |
| PHP | ⭐⭐⭐ | ⭐⭐ | ⭐⭐ | 🟡 |
| C# | ⭐⭐⭐ | ⭐⭐ | ⭐⭐ | 🟡 |
| Kotlin | ⭐⭐⭐ | ⭐⭐ | ⭐⭐ | 🟡 |
| Swift | ⭐⭐⭐ | ⭐⭐ | ⭐⭐ | 🟡 |
| Scala | ⭐⭐⭐ | ⭐⭐ | ⭐⭐ | 🟡 |

**Legend:**
- ⭐⭐⭐⭐⭐ Excellent (Language-specific tools)
- ⭐⭐⭐⭐ Very Good (Semgrep + specialized tools)
- ⭐⭐⭐ Good (Semgrep patterns)
- ⭐⭐ Basic (Limited patterns)
- 🟡 Planned/Limited

---

**Built with ❤️ supporting 15+ languages**
