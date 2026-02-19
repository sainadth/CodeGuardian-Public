"""
Built-in Code Analyzer for CodeGuardian
Regex-based pattern matching for common issues across ALL programming languages.
This is the fallback analyzer that always works — no external tools needed.
"""

import re
from pathlib import Path
from typing import List, Dict, Any


class BuiltinAnalyzer:
    """
    Language-aware regex pattern analyzer.
    Catches common security, quality, and performance issues across all languages
    without requiring any external tools.
    """

    # ── Security patterns per language ──────────────────────────────────────
    SECURITY_PATTERNS = {
        # Universal patterns (apply to most languages)
        "_universal": [
            {
                "pattern": r"(?i)(password|passwd|secret|api_key|apikey|token|auth_token)\s*[=:]\s*['\"][^'\"]+['\"]",
                "type": "hardcoded_secret",
                "message": "Hardcoded secret or credential detected. Use environment variables instead.",
                "severity": "HIGH",
            },
            {
                "pattern": r"(?i)(TODO|FIXME|HACK|XXX|TEMP)\s*:?\s*.*(?:security|auth|password|encrypt|vuln)",
                "type": "security_todo",
                "message": "Unresolved security-related TODO/FIXME comment found.",
                "severity": "MEDIUM",
            },
            {
                "pattern": r"(?i)https?://[^\s'\"]+(?:password|token|key|secret|api)=[^\s'\"&]+",
                "type": "secret_in_url",
                "message": "Sensitive data found in URL string. This may be logged or cached.",
                "severity": "HIGH",
            },
        ],
        "python": [
            {
                "pattern": r"eval\s*\(",
                "type": "dangerous_eval",
                "message": "Use of eval() can execute arbitrary code. Avoid or use ast.literal_eval().",
                "severity": "HIGH",
            },
            {
                "pattern": r"exec\s*\(",
                "type": "dangerous_exec",
                "message": "Use of exec() can execute arbitrary code. Avoid if possible.",
                "severity": "HIGH",
            },
            {
                "pattern": r"subprocess\.(?:call|run|Popen)\s*\([^)]*shell\s*=\s*True",
                "type": "shell_injection",
                "message": "subprocess with shell=True is vulnerable to shell injection attacks.",
                "severity": "CRITICAL",
            },
            {
                "pattern": r"os\.system\s*\(",
                "type": "os_system_call",
                "message": "os.system() is vulnerable to command injection. Use subprocess instead.",
                "severity": "HIGH",
            },
            {
                "pattern": r"pickle\.loads?\s*\(",
                "type": "insecure_deserialization",
                "message": "pickle.load() can execute arbitrary code. Use JSON or safer alternatives.",
                "severity": "HIGH",
            },
            {
                "pattern": r"yaml\.load\s*\([^)]*(?!Loader)",
                "type": "unsafe_yaml",
                "message": "yaml.load() without Loader is unsafe. Use yaml.safe_load() instead.",
                "severity": "HIGH",
            },
            {
                "pattern": r"\.format\s*\(.*\)\s*.*(?:execute|cursor|query)",
                "type": "sql_injection",
                "message": "String formatting in SQL queries is vulnerable to SQL injection. Use parameterized queries.",
                "severity": "CRITICAL",
            },
            {
                "pattern": r"from\s+Crypto\b|import\s+md5|import\s+sha\b",
                "type": "weak_crypto",
                "message": "Potentially using weak/deprecated cryptographic module.",
                "severity": "MEDIUM",
            },
            {
                "pattern": r"assert\s+",
                "type": "assert_in_production",
                "message": "assert statements are removed with -O flag. Don't use for security checks.",
                "severity": "LOW",
            },
        ],
        "javascript": [
            {
                "pattern": r"eval\s*\(",
                "type": "dangerous_eval",
                "message": "eval() can execute arbitrary code. Avoid or use safer alternatives.",
                "severity": "HIGH",
            },
            {
                "pattern": r"document\.write\s*\(",
                "type": "dom_xss",
                "message": "document.write() is vulnerable to XSS. Use DOM manipulation methods.",
                "severity": "HIGH",
            },
            {
                "pattern": r"innerHTML\s*=",
                "type": "xss_innerhtml",
                "message": "innerHTML can lead to XSS. Use textContent or sanitize input first.",
                "severity": "MEDIUM",
            },
            {
                "pattern": r"new\s+Function\s*\(",
                "type": "dynamic_function",
                "message": "new Function() is similar to eval(). Avoid dynamic code execution.",
                "severity": "HIGH",
            },
            {
                "pattern": r"setTimeout\s*\(\s*['\"]",
                "type": "string_timeout",
                "message": "setTimeout with string argument acts like eval(). Use a function instead.",
                "severity": "MEDIUM",
            },
            {
                "pattern": r"(?:crypto\.createHash|createHmac)\s*\(\s*['\"](?:md5|sha1)['\"]",
                "type": "weak_hash",
                "message": "MD5/SHA1 are weak hash algorithms. Use SHA-256 or stronger.",
                "severity": "MEDIUM",
            },
            {
                "pattern": r"(?:\.env|process\.env)\b.*(?:console\.log|print)",
                "type": "env_logging",
                "message": "Logging environment variables may expose secrets.",
                "severity": "MEDIUM",
            },
        ],
        "typescript": [],  # inherits javascript
        "jsx": [],  # inherits javascript
        "java": [
            {
                "pattern": r"Runtime\.getRuntime\(\)\.exec\s*\(",
                "type": "command_injection",
                "message": "Runtime.exec() may be vulnerable to command injection.",
                "severity": "HIGH",
            },
            {
                "pattern": r"Statement\s+\w+\s*=.*createStatement",
                "type": "sql_injection",
                "message": "Use PreparedStatement instead of Statement for SQL queries.",
                "severity": "HIGH",
            },
            {
                "pattern": r"\".*\"\s*\+\s*\w+.*(?:executeQuery|executeUpdate|execute)\s*\(",
                "type": "sql_injection",
                "message": "String concatenation in SQL is vulnerable. Use parameterized queries.",
                "severity": "CRITICAL",
            },
            {
                "pattern": r"new\s+Random\(\)",
                "type": "weak_random",
                "message": "java.util.Random is not cryptographically secure. Use SecureRandom.",
                "severity": "MEDIUM",
            },
            {
                "pattern": r"catch\s*\(\s*Exception\s+\w+\s*\)\s*\{\s*\}",
                "type": "empty_catch",
                "message": "Empty catch block silently swallows exceptions.",
                "severity": "MEDIUM",
            },
            {
                "pattern": r"ObjectInputStream\s*\(",
                "type": "insecure_deserialization",
                "message": "ObjectInputStream can lead to deserialization attacks. Validate input.",
                "severity": "HIGH",
            },
        ],
        "go": [
            {
                "pattern": r"fmt\.Sprintf\s*\(.*\+.*\).*(?:Query|Exec)\s*\(",
                "type": "sql_injection",
                "message": "String formatting in SQL queries. Use parameterized queries.",
                "severity": "CRITICAL",
            },
            {
                "pattern": r"exec\.Command\s*\(",
                "type": "command_injection",
                "message": "exec.Command may be vulnerable to command injection if input is unsanitized.",
                "severity": "HIGH",
            },
            {
                "pattern": r"http\.ListenAndServe\s*\(",
                "type": "no_tls",
                "message": "Using HTTP without TLS. Consider http.ListenAndServeTLS for production.",
                "severity": "MEDIUM",
            },
            {
                "pattern": r"defer\s+\w+\.Close\(\)",
                "type": "deferred_close_no_err",
                "message": "Deferred Close() without error check. Consider handling the error.",
                "severity": "LOW",
            },
        ],
        "rust": [
            {
                "pattern": r"unsafe\s*\{",
                "type": "unsafe_block",
                "message": "Unsafe block found. Review for memory safety violations.",
                "severity": "MEDIUM",
            },
            {
                "pattern": r"\.unwrap\(\)",
                "type": "unwrap_panic",
                "message": "unwrap() will panic on None/Err. Use match, if let, or ? operator.",
                "severity": "LOW",
            },
            {
                "pattern": r"std::mem::transmute",
                "type": "transmute_use",
                "message": "std::mem::transmute is extremely unsafe. Ensure this is necessary.",
                "severity": "HIGH",
            },
        ],
        "cpp": [
            {
                "pattern": r"\bgets\s*\(",
                "type": "buffer_overflow",
                "message": "gets() has no bounds checking. Use fgets() instead.",
                "severity": "CRITICAL",
            },
            {
                "pattern": r"\bstrcpy\s*\(",
                "type": "buffer_overflow",
                "message": "strcpy() has no bounds checking. Use strncpy() or strlcpy().",
                "severity": "HIGH",
            },
            {
                "pattern": r"\bsprintf\s*\(",
                "type": "format_string",
                "message": "sprintf() can cause buffer overflow. Use snprintf() instead.",
                "severity": "HIGH",
            },
            {
                "pattern": r"\bsystem\s*\(",
                "type": "command_injection",
                "message": "system() is vulnerable to command injection.",
                "severity": "HIGH",
            },
            {
                "pattern": r"\bmalloc\s*\([^)]*\)(?!.*free)",
                "type": "memory_leak",
                "message": "malloc() without corresponding free() may cause memory leak.",
                "severity": "MEDIUM",
            },
        ],
        "c": [],  # inherits cpp
        "csharp": [
            {
                "pattern": r"Process\.Start\s*\(",
                "type": "command_injection",
                "message": "Process.Start() may be vulnerable to command injection.",
                "severity": "HIGH",
            },
            {
                "pattern": r"SqlCommand\s*\(.*\+",
                "type": "sql_injection",
                "message": "String concatenation in SqlCommand. Use parameterized queries.",
                "severity": "CRITICAL",
            },
            {
                "pattern": r"BinaryFormatter\s*\(",
                "type": "insecure_deserialization",
                "message": "BinaryFormatter is insecure. Use System.Text.Json instead.",
                "severity": "HIGH",
            },
        ],
        "ruby": [
            {
                "pattern": r"system\s*\(",
                "type": "command_injection",
                "message": "system() is vulnerable to command injection. Use shellescape.",
                "severity": "HIGH",
            },
            {
                "pattern": r"send\s*\(\s*params",
                "type": "mass_assignment",
                "message": "Dynamic send() with user params can invoke arbitrary methods.",
                "severity": "HIGH",
            },
            {
                "pattern": r"\.html_safe",
                "type": "xss_html_safe",
                "message": "html_safe bypasses XSS protection. Ensure content is sanitized.",
                "severity": "MEDIUM",
            },
        ],
        "php": [
            {
                "pattern": r"\$_(?:GET|POST|REQUEST|COOKIE)\s*\[",
                "type": "unsanitized_input",
                "message": "Direct use of superglobal input without sanitization.",
                "severity": "MEDIUM",
            },
            {
                "pattern": r"mysql_query\s*\(",
                "type": "deprecated_mysql",
                "message": "mysql_* functions are deprecated. Use PDO or mysqli.",
                "severity": "HIGH",
            },
            {
                "pattern": r"eval\s*\(",
                "type": "dangerous_eval",
                "message": "eval() executes arbitrary PHP code. Avoid if possible.",
                "severity": "CRITICAL",
            },
            {
                "pattern": r"shell_exec\s*\(|exec\s*\(|system\s*\(|passthru\s*\(",
                "type": "command_injection",
                "message": "Shell execution function detected. Sanitize inputs.",
                "severity": "HIGH",
            },
        ],
        "kotlin": [
            {
                "pattern": r"Runtime\.getRuntime\(\)\.exec\s*\(",
                "type": "command_injection",
                "message": "Runtime.exec() may be vulnerable to command injection.",
                "severity": "HIGH",
            },
            {
                "pattern": r"!!\s*$|!!\.",
                "type": "null_assertion",
                "message": "Non-null assertion (!!) will throw NPE. Use safe calls (?.) instead.",
                "severity": "LOW",
            },
        ],
        "swift": [
            {
                "pattern": r"try!\s+",
                "type": "force_try",
                "message": "Force try will crash on error. Use try/catch or try? instead.",
                "severity": "MEDIUM",
            },
            {
                "pattern": r"as!\s+",
                "type": "force_cast",
                "message": "Force cast will crash on failure. Use as? instead.",
                "severity": "LOW",
            },
        ],
        "scala": [
            {
                "pattern": r"\.asInstanceOf\[",
                "type": "unsafe_cast",
                "message": "asInstanceOf is an unsafe cast. Use pattern matching instead.",
                "severity": "LOW",
            },
        ],
        "shell": [
            {
                "pattern": r"eval\s+",
                "type": "shell_eval",
                "message": "eval in shell scripts can execute arbitrary commands.",
                "severity": "HIGH",
            },
            {
                "pattern": r"\$\{?\w+\}?\s*(?:&&|;|\|)",
                "type": "unquoted_variable",
                "message": "Unquoted variable in command context. Quote variables to prevent injection.",
                "severity": "MEDIUM",
            },
        ],
    }

    # ── Quality patterns ────────────────────────────────────────────────────
    QUALITY_PATTERNS = {
        "_universal": [
            {
                "pattern": r"(?i)#\s*(?:TODO|FIXME|HACK|XXX|TEMP)\b",
                "type": "todo_comment",
                "message": "Unresolved TODO/FIXME comment found.",
                "severity": "LOW",
            },
            {
                "pattern": r"(?m)^.{200,}$",
                "type": "long_line",
                "message": "Line exceeds 200 characters. Consider breaking it up.",
                "severity": "LOW",
            },
        ],
        "python": [
            {
                "pattern": r"except\s*:\s*$",
                "type": "bare_except",
                "message": "Bare except catches all exceptions including SystemExit. Be specific.",
                "severity": "MEDIUM",
            },
            {
                "pattern": r"import\s+\*",
                "type": "wildcard_import",
                "message": "Wildcard imports make it unclear which names are in scope.",
                "severity": "MEDIUM",
            },
            {
                "pattern": r"print\s*\(",
                "type": "print_statement",
                "message": "print() found. Consider using logging module for production code.",
                "severity": "LOW",
            },
            {
                "pattern": r"global\s+\w+",
                "type": "global_variable",
                "message": "Global variable usage. Consider passing as parameter instead.",
                "severity": "LOW",
            },
        ],
        "javascript": [
            {
                "pattern": r"\bvar\s+",
                "type": "var_usage",
                "message": "Use 'const' or 'let' instead of 'var' for block scoping.",
                "severity": "LOW",
            },
            {
                "pattern": r"==(?!=)",
                "type": "loose_equality",
                "message": "Use === instead of == to avoid type coercion.",
                "severity": "LOW",
            },
            {
                "pattern": r"console\.(log|warn|error|debug)\s*\(",
                "type": "console_statement",
                "message": "console statement found. Remove or use proper logging in production.",
                "severity": "LOW",
            },
            {
                "pattern": r"\.then\s*\([^)]*\)(?!.*\.catch)",
                "type": "unhandled_promise",
                "message": "Promise chain without .catch(). Add error handling.",
                "severity": "MEDIUM",
            },
        ],
        "typescript": [],  # inherits javascript
        "jsx": [],  # inherits javascript
        "java": [
            {
                "pattern": r"System\.out\.print",
                "type": "sysout_usage",
                "message": "Use a logging framework (SLF4J/Log4j) instead of System.out.",
                "severity": "LOW",
            },
            {
                "pattern": r"catch\s*\(\s*Exception\s+\w+\s*\)\s*\{",
                "type": "broad_catch",
                "message": "Catching generic Exception. Catch specific exception types.",
                "severity": "MEDIUM",
            },
            {
                "pattern": r"@SuppressWarnings",
                "type": "suppress_warnings",
                "message": "SuppressWarnings annotation hides potential issues.",
                "severity": "LOW",
            },
        ],
        "go": [
            {
                "pattern": r"if\s+err\s*!=\s*nil\s*\{[^}]*\}",
                "type": "error_handling",
                "message": "Error handling block found. Ensure errors are properly propagated.",
                "severity": "LOW",
            },
            {
                "pattern": r"fmt\.Print",
                "type": "fmt_print",
                "message": "Use structured logging instead of fmt.Print in production.",
                "severity": "LOW",
            },
        ],
        "rust": [
            {
                "pattern": r"\.unwrap\(\)",
                "type": "unwrap_usage",
                "message": "unwrap() will panic. Use expect(), match, or ? operator.",
                "severity": "MEDIUM",
            },
            {
                "pattern": r"#\[allow\(",
                "type": "allow_lint",
                "message": "Suppressed lint warning. Review if this is intentional.",
                "severity": "LOW",
            },
            {
                "pattern": r"\.clone\(\)",
                "type": "excessive_clone",
                "message": "clone() may be unnecessary. Consider borrowing instead.",
                "severity": "LOW",
            },
        ],
        "cpp": [
            {
                "pattern": r"using\s+namespace\s+std",
                "type": "using_namespace_std",
                "message": "Avoid 'using namespace std' in headers. Use std:: prefix.",
                "severity": "LOW",
            },
            {
                "pattern": r"new\s+\w+",
                "type": "raw_new",
                "message": "Prefer smart pointers (unique_ptr/shared_ptr) over raw new.",
                "severity": "MEDIUM",
            },
        ],
        "c": [],
        "csharp": [],
        "ruby": [],
        "php": [],
        "kotlin": [],
        "swift": [],
        "scala": [],
        "shell": [],
    }

    # ── Performance patterns ────────────────────────────────────────────────
    PERFORMANCE_PATTERNS = {
        "_universal": [
            {
                "pattern": r"(?:for|while)\s+.*:\s*\n\s+.*(?:for|while)\s+.*:\s*\n\s+.*(?:for|while)\s+",
                "type": "triple_nested_loop",
                "message": "Triple-nested loop detected → O(n³) time complexity. Consider flattening, using matrix operations, or algorithmic redesign.",
                "severity": "HIGH",
                "tc": "O(n³)", "sc": "O(1)",
                "suggestion": "Use numpy vectorized operations, itertools.product, or rethink the algorithm to reduce nesting.",
            },
        ],
        "python": [
            # ── Iteration anti-patterns ──
            {
                "pattern": r"for\s+\w+\s+in\s+range\s*\(\s*len\s*\(",
                "type": "range_len_loop",
                "message": "Use enumerate() instead of range(len()) for cleaner O(n) iteration.",
                "severity": "LOW",
                "tc": "O(n)", "sc": "O(1)",
                "suggestion": "Replace `for i in range(len(lst))` with `for i, val in enumerate(lst)`.",
            },
            {
                "pattern": r"\+\s*=\s*['\"]",
                "type": "string_concatenation_loop",
                "message": "String += in loop is O(n²) due to immutable string copies. Use ''.join() for O(n).",
                "severity": "MEDIUM",
                "tc": "O(n²)", "sc": "O(n)",
                "suggestion": "Collect parts in a list and call ''.join(parts) once.",
            },
            {
                "pattern": r"(?:for|while)\s+.*:\s*\n\s+.*(?:for|while)\s+",
                "type": "nested_loop",
                "message": "Nested loop detected → O(n²). Check if a dict/set lookup can reduce to O(n).",
                "severity": "MEDIUM",
                "tc": "O(n²)", "sc": "O(1)–O(n)",
                "suggestion": "Use a hash set/dict to replace one loop with O(1) lookups, reducing overall to O(n).",
            },
            # ── Algorithmic anti-patterns ──
            {
                "pattern": r"if\s+\w+\s+not\s+in\s+\w+\s*:\s*\n\s+\w+\.append",
                "type": "list_membership_in_loop",
                "message": "`x not in list` is O(n) per check; inside a loop → O(n²). Use a set for O(1) membership.",
                "severity": "MEDIUM",
                "tc": "O(n²)", "sc": "O(n)",
                "suggestion": "Use `seen = set()` and `if x not in seen: seen.add(x)` for O(n) overall.",
            },
            {
                "pattern": r"sorted\s*\([^)]+\)",
                "type": "sort_in_loop",
                "message": "sorted() is O(n log n). If called inside a loop it becomes O(m · n log n). Sort once or use heapq.nlargest().",
                "severity": "MEDIUM",
                "tc": "O(n log n) per call", "sc": "O(n)",
                "suggestion": "Sort once before the loop, or use heapq.nlargest(k, data) for top-k in O(n log k).",
            },
            {
                "pattern": r"def\s+(\w+)\s*\([^)]*\).*\n(?:.*\n)*?\s+return\s+\1\s*\(",
                "type": "recursive_no_memo",
                "message": "Recursive function without memoisation may have exponential O(2^n) time. Use @functools.lru_cache or iterative DP.",
                "severity": "HIGH",
                "tc": "O(2^n) worst case", "sc": "O(n) stack",
                "suggestion": "Add @functools.lru_cache(maxsize=None) or convert to iterative bottom-up DP for O(n).",
            },
            {
                "pattern": r"re\.compile\s*\(",
                "type": "regex_compile_in_loop",
                "message": "re.compile() inside a loop recompiles the pattern each iteration. Move it outside the loop.",
                "severity": "MEDIUM",
                "tc": "O(m) compile per iteration", "sc": "O(1)",
                "suggestion": "Compile the regex once before the loop: `PATTERN = re.compile(...)` at module level.",
            },
            # ── Data-structure anti-patterns ──
            {
                "pattern": r"if\s+\w+\s+in\s+\w+\s*:",
                "type": "membership_check",
                "message": "`x in list` is O(n). If used repeatedly, convert the list to a set for O(1) lookups.",
                "severity": "LOW",
                "tc": "O(n) per lookup", "sc": "O(n) for set conversion",
                "suggestion": "Convert to set: `lookup_set = set(my_list)` then `if x in lookup_set`.",
            },
            {
                "pattern": r"\[.*for\s+\w+\s+in\s+range\s*\(\s*\d{6,}",
                "type": "large_list_comprehension",
                "message": "List comprehension over a very large range builds the entire list in memory. Use a generator expression instead.",
                "severity": "MEDIUM",
                "tc": "O(n)", "sc": "O(n) → O(1) with generator",
                "suggestion": "Replace `[expr for x in range(N)]` with `(expr for x in range(N))` or use itertools.",
            },
            {
                "pattern": r"copy\.deepcopy\s*\(",
                "type": "deep_copy",
                "message": "copy.deepcopy() is slow (recursive). Use shallow copy, dict spread, or dataclass replace if possible.",
                "severity": "LOW",
                "tc": "O(n) where n = object graph size", "sc": "O(n)",
                "suggestion": "If the object has no nested mutables, use `copy.copy()` or `{**d}` for dicts.",
            },
            # ── Blocking / concurrency ──
            {
                "pattern": r"time\.sleep\s*\(",
                "type": "blocking_sleep",
                "message": "time.sleep() blocks the thread. Use asyncio.sleep() in async code.",
                "severity": "LOW",
                "tc": "wall-clock delay", "sc": "O(1)",
                "suggestion": "In async code: `await asyncio.sleep(n)`. In threads: consider `threading.Event().wait(n)`.",
            },
            {
                "pattern": r"\.read\(\)\s*$",
                "type": "read_entire_file",
                "message": "file.read() loads entire file into memory → O(n) space. Process line-by-line for large files.",
                "severity": "MEDIUM",
                "tc": "O(n)", "sc": "O(n) → O(1) with line iteration",
                "suggestion": "Use `for line in file:` to iterate lazily with O(1) memory per line.",
            },
            # ── Design pattern hints ──
            {
                "pattern": r"class\s+\w+.*:\s*\n(?:\s+.*\n){0,5}\s+def\s+__init__\s*\(self(?:,\s*\w+){8,}",
                "type": "god_class",
                "message": "Class __init__ has 8+ parameters — possible God Class anti-pattern. Apply Single Responsibility Principle.",
                "severity": "MEDIUM",
                "tc": "N/A", "sc": "N/A",
                "suggestion": "Split into smaller classes each with a single responsibility (SRP). Consider Builder or Facade pattern.",
            },
            {
                "pattern": r"(?:global\s+\w+)",
                "type": "global_variable_perf",
                "message": "Global variable access is slower than local access in Python. Cache in a local variable if used in a tight loop.",
                "severity": "LOW",
                "tc": "~2× slower than local", "sc": "O(1)",
                "suggestion": "Assign to a local: `local_var = GLOBAL_VAR` before the loop.",
            },
            {
                "pattern": r"map\s*\(\s*lambda",
                "type": "map_lambda",
                "message": "map(lambda ...) is less readable and marginally slower than a list comprehension.",
                "severity": "LOW",
                "tc": "O(n)", "sc": "O(n)",
                "suggestion": "Replace `map(lambda x: expr, data)` with `[expr for x in data]`.",
            },
            {
                "pattern": r"merged\s*=\s*merged\s*\+\s*",
                "type": "list_concatenation_loop",
                "message": "List concatenation with `+` in a loop creates a new list each time → O(n²). Use .extend().",
                "severity": "MEDIUM",
                "tc": "O(n²)", "sc": "O(n)",
                "suggestion": "Use `merged.extend(other_list)` which is O(k) per call, or itertools.chain().",
            },
            {
                "pattern": r"if\s+\w+\s+in\s+\w+\s*:\s*\n\s+\w+\[\w+\]\s*=\s*\w+\[\w+\]\s*\+",
                "type": "manual_counter",
                "message": "Manual dict counting pattern. Use collections.Counter or collections.defaultdict(int).",
                "severity": "LOW",
                "tc": "O(n)", "sc": "O(k) unique keys",
                "suggestion": "Replace with `from collections import Counter; counts = Counter(words)`.",
            },
            # ── Specific algorithm detections ──
            {
                "pattern": r"for\s+\w+\s+in\s+range\s*\(\s*\w+\s*\)\s*:\s*\n\s+for\s+\w+\s+in\s+range\s*\(\s*\d+\s*,\s*\w+",
                "type": "bubble_sort_pattern",
                "message": "Bubble-sort-like O(n²) pattern detected. Python's sorted() uses Timsort at O(n log n).",
                "severity": "HIGH",
                "tc": "O(n²) avg & worst", "sc": "O(1)",
                "suggestion": "Use `sorted(arr)` (Timsort, O(n log n)) or `arr.sort()` for in-place.",
            },
            {
                "pattern": r"for\s+\w+\s+in\s+\w+\s*:\s*\n\s+if\s+\w+\s*==\s*\w+",
                "type": "linear_search",
                "message": "Linear search O(n). If the data is sorted, use bisect.bisect_left() for O(log n). For unsorted, use a set/dict.",
                "severity": "LOW",
                "tc": "O(n)", "sc": "O(1)",
                "suggestion": "Sorted data: `bisect.bisect_left(data, target)`. Unsorted: convert to `set(data)` for O(1) lookup.",
            },
            {
                "pattern": r"class\s+\w+[^:]*:\s*(?:\s*\"\"\"[\s\S]*?\"\"\")?(?:\s*\n\s+(?:def\s+\w+|[\w_]+\s*=)){15,}",
                "type": "large_class",
                "message": "Class with 15+ methods/attributes. Possible God Object anti-pattern — violates Single Responsibility Principle.",
                "severity": "MEDIUM",
                "tc": "N/A", "sc": "N/A",
                "suggestion": "Apply SRP: extract related methods into separate classes. Consider Facade, Strategy, or Mediator patterns.",
            },
            {
                "pattern": r"if\s+.*:\s*\n\s+if\s+.*:\s*\n\s+if\s+.*:\s*\n\s+if\s+",
                "type": "deep_nesting",
                "message": "4+ levels of nesting increases cyclomatic complexity. Refactor with early returns, guard clauses, or Strategy pattern.",
                "severity": "MEDIUM",
                "tc": "N/A", "sc": "N/A",
                "suggestion": "Use guard clauses (early return), extract methods, or apply Strategy/State pattern to reduce nesting.",
            },
            {
                "pattern": r"class\s+\w+[^:]*:(?:\s*\n\s+.*){0,3}\s+def\s+__init__\s*\([^)]*\)(?:\s*\n\s+.*){0,20}(?!.*__slots__)",
                "type": "no_slots",
                "message": "Class without __slots__. Each instance carries a __dict__ overhead (~64 bytes). Use __slots__ for data-heavy classes.",
                "severity": "LOW",
                "tc": "N/A", "sc": "~64 bytes/instance saved with __slots__",
                "suggestion": "Add `__slots__ = ('x', 'y', 'z')` to the class body for memory savings on many instances.",
            },
        ],
        "javascript": [
            {
                "pattern": r"document\.querySelector(?:All)?\s*\(.*\)\s*(?:.*\n)*?.*document\.querySelector",
                "type": "redundant_dom_query",
                "message": "Multiple DOM queries for same selector. Cache the result — DOM lookup is O(n) on the DOM tree.",
                "severity": "LOW",
                "tc": "O(n) per query", "sc": "O(1)",
                "suggestion": "Cache: `const el = document.querySelector(sel);` and reuse `el`.",
            },
            {
                "pattern": r"JSON\.parse\s*\(\s*JSON\.stringify\s*\(",
                "type": "parse_stringify_clone",
                "message": "JSON parse/stringify for deep cloning is O(n) and loses functions/dates. Use structuredClone().",
                "severity": "LOW",
                "tc": "O(n)", "sc": "O(n)",
                "suggestion": "Use `structuredClone(obj)` (built-in) or a library like lodash.cloneDeep().",
            },
            {
                "pattern": r"\.indexOf\s*\([^)]+\)\s*(?:!==?\s*-1|>=?\s*0)",
                "type": "indexOf_membership",
                "message": "Array.indexOf() is O(n). For repeated checks, convert to a Set for O(1) lookups.",
                "severity": "LOW",
                "tc": "O(n) per call", "sc": "O(n) for Set",
                "suggestion": "Convert: `const lookupSet = new Set(arr);` then `lookupSet.has(val)`.",
            },
            {
                "pattern": r"\.includes\s*\(",
                "type": "array_includes",
                "message": "Array.includes() is O(n). For frequent lookups, use a Set for O(1).",
                "severity": "LOW",
                "tc": "O(n) per call", "sc": "O(n) for Set",
                "suggestion": "Convert: `const s = new Set(arr);` then `s.has(val)`.",
            },
            {
                "pattern": r"for\s*\([^)]*\)\s*\{[^}]*for\s*\(",
                "type": "nested_loop_js",
                "message": "Nested loop → O(n²). Consider using a Map/Set to reduce to O(n).",
                "severity": "MEDIUM",
                "tc": "O(n²)", "sc": "O(1)–O(n)",
                "suggestion": "Use a Map or Set to index one array, then single-loop the other for O(n).",
            },
            {
                "pattern": r"new\s+RegExp\s*\(",
                "type": "regexp_in_loop",
                "message": "new RegExp() in a loop recompiles on each iteration. Cache the regex outside.",
                "severity": "LOW",
                "tc": "O(m) compile per iteration", "sc": "O(1)",
                "suggestion": "Move `const re = new RegExp(pattern);` outside the loop.",
            },
            {
                "pattern": r"async\s+.*\bawait\b.*\bfor\b|\bfor\b.*\bawait\b",
                "type": "sequential_await",
                "message": "Sequential await in a loop. Independent promises should use Promise.all() for parallelism.",
                "severity": "MEDIUM",
                "tc": "O(n × latency) → O(latency) with Promise.all", "sc": "O(n)",
                "suggestion": "Use `await Promise.all(items.map(i => asyncOp(i)))` for parallel execution.",
            },
        ],
        "typescript": [],
        "jsx": [],
        "java": [
            {
                "pattern": r"String\s*\+\s*=",
                "type": "string_concat_loop",
                "message": "String += in loop creates new String objects each time → O(n²). Use StringBuilder for O(n).",
                "severity": "MEDIUM",
                "tc": "O(n²)", "sc": "O(n)",
                "suggestion": "Use `StringBuilder sb = new StringBuilder(); sb.append(s);` for O(n).",
            },
            {
                "pattern": r"synchronized\s*\(",
                "type": "synchronized_block",
                "message": "Synchronized block — lock contention can degrade to O(threads × n). Consider ConcurrentHashMap or ReentrantLock.",
                "severity": "LOW",
                "tc": "O(n) with contention overhead", "sc": "O(1)",
                "suggestion": "Use java.util.concurrent structures: ConcurrentHashMap, AtomicInteger, or ReentrantReadWriteLock.",
            },
            {
                "pattern": r"\.contains\s*\([^)]+\).*(?:ArrayList|LinkedList|List)",
                "type": "list_contains",
                "message": "List.contains() is O(n). Use HashSet for O(1) membership checks.",
                "severity": "MEDIUM",
                "tc": "O(n) per call", "sc": "O(n) for HashSet",
                "suggestion": "Convert: `Set<T> set = new HashSet<>(list);` then `set.contains(val)`.",
            },
            {
                "pattern": r"for\s*\([^)]*\)\s*\{[^}]*for\s*\(",
                "type": "nested_loop_java",
                "message": "Nested loop → O(n²). Index one collection with a HashMap for O(n).",
                "severity": "MEDIUM",
                "tc": "O(n²)", "sc": "O(n)",
                "suggestion": "Use a HashMap to index one collection, reducing inner loop to O(1) lookup.",
            },
            {
                "pattern": r"new\s+\w+\(",
                "type": "object_creation_in_loop",
                "message": "Object creation inside a loop increases GC pressure. Consider object pooling or reuse.",
                "severity": "LOW",
                "tc": "O(n) allocations", "sc": "O(n) until GC",
                "suggestion": "Reuse objects where possible, or pre-allocate. Consider the Flyweight pattern for many similar objects.",
            },
        ],
        "go": [
            {
                "pattern": r"append\s*\(\s*\w+\s*,",
                "type": "slice_append",
                "message": "Slice append may trigger reallocation (O(n) copy). Pre-allocate with make([]T, 0, capacity).",
                "severity": "LOW",
                "tc": "Amortized O(1), O(n) on resize", "sc": "O(n)",
                "suggestion": "Pre-allocate: `result := make([]T, 0, expectedLen)` to avoid resizing.",
            },
            {
                "pattern": r"for\s+.*range\s+.*\{[^}]*for\s+.*range",
                "type": "nested_range_go",
                "message": "Nested range loop → O(n²). Consider using a map for O(n).",
                "severity": "MEDIUM",
                "tc": "O(n²)", "sc": "O(n)",
                "suggestion": "Index one slice into a map, then single-loop the other.",
            },
        ],
        "rust": [
            {
                "pattern": r"\.clone\(\)",
                "type": "unnecessary_clone",
                "message": "clone() performs a deep copy. Consider borrowing (&T) to avoid O(n) copy overhead.",
                "severity": "LOW",
                "tc": "O(n) where n = data size", "sc": "O(n)",
                "suggestion": "Use references (&T) or Cow<T> to avoid cloning when possible.",
            },
            {
                "pattern": r"\.collect::<Vec",
                "type": "collect_vec",
                "message": "Collecting into a Vec allocates. Chain iterator operations before collecting to avoid intermediate allocations.",
                "severity": "LOW",
                "tc": "O(n)", "sc": "O(n)",
                "suggestion": "Chain `.filter().map().collect()` in one pass rather than multiple collects.",
            },
        ],
        "cpp": [
            {
                "pattern": r"std::endl",
                "type": "endl_usage",
                "message": "std::endl flushes the buffer (expensive I/O). Use '\\n' for better performance.",
                "severity": "LOW",
                "tc": "O(1) but with I/O flush overhead", "sc": "O(1)",
                "suggestion": "Replace `std::endl` with `'\\n'` unless you specifically need a flush.",
            },
            {
                "pattern": r"push_back\s*\(",
                "type": "push_back_no_reserve",
                "message": "push_back() may trigger reallocation. Use reserve() if size is known.",
                "severity": "LOW",
                "tc": "Amortized O(1), O(n) on resize", "sc": "O(n)",
                "suggestion": "Call `vec.reserve(expected_size)` before the loop.",
            },
            {
                "pattern": r"std::find\s*\(",
                "type": "linear_find_cpp",
                "message": "std::find() is O(n). Use std::unordered_set for O(1) average lookup.",
                "severity": "LOW",
                "tc": "O(n)", "sc": "O(n) for unordered_set",
                "suggestion": "Use `std::unordered_set<T>` and `.count(val)` for O(1) average lookup.",
            },
        ],
        "c": [],
        "csharp": [
            {
                "pattern": r"List<.*>\.Contains\s*\(",
                "type": "list_contains_cs",
                "message": "List.Contains() is O(n). Use HashSet<T> for O(1) lookups.",
                "severity": "MEDIUM",
                "tc": "O(n)", "sc": "O(n)",
                "suggestion": "Convert: `var set = new HashSet<T>(list);` then `set.Contains(val)`.",
            },
        ],
        "ruby": [
            {
                "pattern": r"\.include\?\s*\(",
                "type": "array_include_ruby",
                "message": "Array#include? is O(n). Use a Set for O(1) lookups.",
                "severity": "LOW",
                "tc": "O(n)", "sc": "O(n) for Set",
                "suggestion": "Convert: `lookup = Set.new(array)` then `lookup.include?(val)`.",
            },
        ],
        "php": [
            {
                "pattern": r"in_array\s*\(",
                "type": "in_array_php",
                "message": "in_array() is O(n). Use array_flip() + isset() for O(1) lookups on large arrays.",
                "severity": "LOW",
                "tc": "O(n)", "sc": "O(n) for flip",
                "suggestion": "Flip: `$lookup = array_flip($arr);` then `isset($lookup[$val])`.",
            },
        ],
        "kotlin": [],
        "swift": [],
        "scala": [],
        "shell": [],
    }

    def __init__(self):
        self.name = "BuiltinAnalyzer"

    def _get_patterns(self, lang_id: str, pattern_set: dict) -> list:
        """Get patterns for a language, including inherited and universal."""
        patterns = list(pattern_set.get("_universal", []))

        # Inheritance: typescript/jsx inherit from javascript, c inherits from cpp
        inherit_map = {
            "typescript": "javascript",
            "jsx": "javascript",
            "c": "cpp",
        }

        lang_patterns = pattern_set.get(lang_id, [])
        patterns.extend(lang_patterns)

        parent = inherit_map.get(lang_id)
        if parent and not lang_patterns:
            patterns.extend(pattern_set.get(parent, []))

        return patterns

    def scan_security(self, file_path: str, lang_id: str) -> List[Dict[str, Any]]:
        """Scan file for security issues."""
        return self._scan(file_path, lang_id, self.SECURITY_PATTERNS, "security")

    def scan_quality(self, file_path: str, lang_id: str) -> List[Dict[str, Any]]:
        """Scan file for quality issues."""
        return self._scan(file_path, lang_id, self.QUALITY_PATTERNS, "code_quality")

    def scan_performance(self, file_path: str, lang_id: str) -> List[Dict[str, Any]]:
        """Scan file for performance issues."""
        return self._scan(file_path, lang_id, self.PERFORMANCE_PATTERNS, "performance")

    def _scan(self, file_path: str, lang_id: str, pattern_set: dict, category: str) -> List[Dict[str, Any]]:
        """Run regex patterns against file and return standardized issues."""
        patterns = self._get_patterns(lang_id, pattern_set)
        if not patterns:
            return []

        try:
            with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                lines = f.readlines()
        except Exception:
            return []

        full_text = "".join(lines)
        issues = []
        seen = set()  # deduplicate by (type, line)

        # Pass 1: single-line patterns (no \n literal in pattern)
        single_line_patterns = [p for p in patterns if "\\n" not in p["pattern"] and "\n" not in p["pattern"]]
        for i, line_text in enumerate(lines, 1):
            for p in single_line_patterns:
                if re.search(p["pattern"], line_text):
                    key = (p["type"], i)
                    if key in seen:
                        continue
                    seen.add(key)

                    # Extract a snippet: the matching line +/- 1
                    start = max(0, i - 2)
                    end = min(len(lines), i + 1)
                    snippet_lines = []
                    for j in range(start, end):
                        snippet_lines.append(f"{j+1:4d} {lines[j].rstrip()}")
                    snippet = "\n".join(snippet_lines)

                    issues.append({
                        "type": p["type"],
                        "severity": p["severity"],
                        "line": i,
                        "column": 0,
                        "code": snippet,
                        "message": p["message"],
                        "confidence": "MEDIUM",
                        "category": category,
                        "tool": "builtin",
                        "rule_id": p["type"],
                        "time_complexity": p.get("tc", ""),
                        "space_complexity": p.get("sc", ""),
                        "optimization_hint": p.get("suggestion", ""),
                    })

        # Pass 2: multiline patterns (patterns containing \n or \\n for newlines)
        multi_line_patterns = [p for p in patterns if "\\n" in p["pattern"] or "\n" in p["pattern"]]
        for p in multi_line_patterns:
            for match in re.finditer(p["pattern"], full_text):
                # Find the line number of the match start
                line_num = full_text[:match.start()].count("\n") + 1
                key = (p["type"], line_num)
                if key in seen:
                    continue
                seen.add(key)

                start = max(0, line_num - 2)
                end = min(len(lines), line_num + 3)
                snippet_lines = []
                for j in range(start, end):
                    snippet_lines.append(f"{j+1:4d} {lines[j].rstrip()}")
                snippet = "\n".join(snippet_lines)

                issues.append({
                    "type": p["type"],
                    "severity": p["severity"],
                    "line": line_num,
                    "column": 0,
                    "code": snippet,
                    "message": p["message"],
                    "confidence": "MEDIUM",
                    "category": category,
                    "tool": "builtin",
                    "rule_id": p["type"],
                    "time_complexity": p.get("tc", ""),
                    "space_complexity": p.get("sc", ""),
                    "optimization_hint": p.get("suggestion", ""),
                })

        return issues
