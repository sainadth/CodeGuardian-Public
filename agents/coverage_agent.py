"""
Test Coverage Agent - Multi-Language Test Coverage Analysis
Python: Coverage.py  |  Other languages: static test-file detection
"""

from typing import List, Optional, Dict, Any
from pathlib import Path

from agents.base_agent import BaseAgent
from analyzers.coverage_analyzer import CoverageAnalyzer
from core.issue import Issue
from core.context import ProjectContext
from llm.explanation_engine import ExplanationEngine
from utils.language_detector import LanguageDetector


# Map language -> common test file patterns
TEST_PATTERNS = {
    "python":     [("test_{name}", "tests/test_{name}")],
    "javascript": [("{name}.test.js", "{name}.spec.js", "__tests__/{name}")],
    "typescript": [("{name}.test.ts", "{name}.spec.ts", "__tests__/{name}")],
    "jsx":        [("{name}.test.jsx", "{name}.spec.jsx")],
    "java":       [("{name}Test.java", "test/{name}Test.java")],
    "go":         [("{name}_test.go",)],
    "rust":       [],  # Rust uses inline #[test]
    "cpp":        [("test_{name}",)],
    "c":          [("test_{name}",)],
    "csharp":     [("{name}Tests.cs",)],
    "ruby":       [("{name}_spec.rb", "spec/{name}_spec.rb")],
    "php":        [("{name}Test.php",)],
    "kotlin":     [("{name}Test.kt",)],
    "swift":      [("{name}Tests.swift",)],
    "scala":      [("{name}Spec.scala",)],
    "shell":      [],
}


class TestCoverageAgent(BaseAgent):
    """
    Multi-Language Test Coverage Agent
    Python: full Coverage.py analysis
    Others: static detection of missing test files + inline test markers
    """

    def __init__(self, groq_api_key=None, llm_client=None, use_llm: bool = True):
        super().__init__("TestCoverageAgent")
        self.analyzer = CoverageAnalyzer()
        self.explanation_engine = None

        if use_llm:
            if llm_client:
                self.explanation_engine = ExplanationEngine(llm_client)
            else:
                try:
                    from llm.groq_client import GroqClient
                    client = GroqClient(api_key=groq_api_key) if groq_api_key else GroqClient()
                    self.explanation_engine = ExplanationEngine(client)
                except Exception:
                    self.explanation_engine = None

    def analyze(self, file_path: str, context: Optional[ProjectContext] = None) -> Dict[str, Any]:
        """Analyze test coverage for any supported language."""
        if not LanguageDetector.is_supported(file_path):
            return self._empty(f"Unsupported: {Path(file_path).suffix}")

        lang_id = LanguageDetector.detect(file_path)
        lang_info = LanguageDetector.get_language_info(file_path)
        lang_name = lang_info["name"] if lang_info else lang_id
        ext = Path(file_path).suffix.lower()

        try:
            # Python: use Coverage.py
            if ext == ".py":
                raw_issues = self.analyzer.analyze(file_path)
                issues = [self._create_issue(r, file_path, context) for r in raw_issues]
                return {
                    "agent": self.name,
                    "issues": issues,
                    "issue_count": len(issues),
                    "metrics": {"tool": "Coverage.py", "files_scanned": 1},
                }

            # Other languages: static test-file detection
            issues = self._check_test_exists(file_path, lang_id, lang_name)

            # Check for inline tests (Rust #[test], Go func Test...)
            issues.extend(self._check_inline_tests(file_path, lang_id))

            for issue in issues:
                if issue.severity in ("MEDIUM", "HIGH", "CRITICAL"):
                    self._enhance_with_llm(issue, context)

            return {
                "agent": self.name,
                "issues": issues,
                "issue_count": len(issues),
                "metrics": {"tool": f"Static ({lang_name})", "files_scanned": 1},
            }

        except Exception as e:
            return {"agent": self.name, "issues": [], "issue_count": 0,
                    "metrics": {"error": str(e)}}

    def _check_test_exists(self, file_path, lang_id, lang_name):
        """Check if a corresponding test file exists."""
        path = Path(file_path)
        name = path.stem
        parent = path.parent
        patterns = TEST_PATTERNS.get(lang_id, [])

        if not patterns:
            return []  # language has no convention or uses inline tests

        for pattern_group in patterns:
            if isinstance(pattern_group, str):
                pattern_group = (pattern_group,)
            for pat in pattern_group:
                test_name = pat.format(name=name)
                candidates = [
                    parent / test_name,
                    parent / "tests" / test_name,
                    parent / "test" / test_name,
                    parent.parent / "tests" / test_name,
                    parent.parent / "test" / test_name,
                ]
                if any(c.exists() for c in candidates):
                    return []

        return [Issue(
            type="missing_tests",
            severity="MEDIUM",
            file_path=file_path,
            line_number=1,
            code_snippet="",
            tool_message=f"No test file found for {path.name}. {lang_name} convention: {', '.join(str(p) for pg in patterns for p in (pg if isinstance(pg, tuple) else (pg,)))}",
            agent_name=self.name,
            category="testing",
            rule_id="missing_tests",
        )]

    def _check_inline_tests(self, file_path, lang_id):
        """Check for inline test annotations (Rust, Go, etc.)."""
        if lang_id not in ("rust", "go"):
            return []

        try:
            with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()
        except Exception:
            return []

        if lang_id == "rust" and "#[test]" in content:
            return []  # has tests
        if lang_id == "go" and "func Test" in content:
            return []  # has tests

        if lang_id == "rust":
            return [Issue(
                type="no_inline_tests",
                severity="LOW",
                file_path=file_path,
                line_number=1,
                code_snippet="",
                tool_message="No #[test] functions found. Consider adding unit tests.",
                agent_name=self.name,
                category="testing",
                rule_id="no_inline_tests",
            )]
        if lang_id == "go" and not file_path.endswith("_test.go"):
            return [Issue(
                type="no_test_file",
                severity="LOW",
                file_path=file_path,
                line_number=1,
                code_snippet="",
                tool_message="No corresponding _test.go file found.",
                agent_name=self.name,
                category="testing",
                rule_id="no_test_file",
            )]
        return []

    def _create_issue(self, raw, file_path, context=None):
        issue = Issue(
            type="missing-tests",
            severity=raw.get("severity", "MEDIUM"),
            file_path=file_path,
            line_number=raw.get("line", 1),
            code_snippet="",
            tool_message=raw.get("message", ""),
            agent_name=self.name,
            category="testing",
            column=raw.get("column", 0),
            rule_id="missing_tests",
        )
        if issue.severity in ("MEDIUM", "HIGH", "CRITICAL"):
            self._enhance_with_llm(issue, context)
        return issue

    def _enhance_with_llm(self, issue, context):
        if not self.explanation_engine:
            return
        try:
            explanation = self.explanation_engine.explain_issue(issue)
            if explanation:
                issue.explanation = explanation
            fix = self.explanation_engine.suggest_fix(issue)
            if fix:
                issue.fix_suggestion = fix
        except Exception as e:
            self.log(f"LLM enhancement failed: {e}", "WARNING")

    def _empty(self, reason):
        return {"agent": self.name, "issues": [], "issue_count": 0,
                "metrics": {"tool": "None", "reason": reason}}
