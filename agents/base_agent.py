"""
Base Agent class for CodeGuardian
All specialist agents inherit from this
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
from core.issue import Issue


class BaseAgent(ABC):
    """Abstract base class for all specialist agents"""

    def __init__(self, name: str, groq_api_key: Optional[str] = None,
                 llm_client=None, use_llm: bool = True):
        self.name = name
        self.issues: List[Issue] = []
        self.use_llm = use_llm
        self.llm_client = llm_client
        self.explanation_engine = None

        if use_llm:
            self._init_llm(groq_api_key, llm_client)

    def _init_llm(self, groq_api_key: Optional[str], llm_client=None):
        """Initialize LLM client and explanation engine."""
        if llm_client:
            self.llm_client = llm_client
            try:
                from llm.explanation_engine import ExplanationEngine
                self.explanation_engine = ExplanationEngine(llm_client)
            except Exception:
                pass
        else:
            try:
                from llm.groq_client import GroqClient
                from llm.explanation_engine import ExplanationEngine
                client = GroqClient(api_key=groq_api_key) if groq_api_key else GroqClient()
                self.llm_client = client
                self.explanation_engine = ExplanationEngine(client)
            except Exception:
                self.use_llm = False
                self.llm_client = None

    def log(self, message: str, level: str = "INFO"):
        """Simple logging method."""
        if level == "ERROR":
            print(f"  {self.name}: {message}")
        elif level == "WARNING":
            print(f"  {self.name}: {message}")

    def _get_code_snippet(self, file_path: str, line_number: int, context_lines: int = 2) -> str:
        """Extract code snippet around a specific line."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()

            start = max(0, line_number - context_lines - 1)
            end = min(len(lines), line_number + context_lines)

            snippet_lines = []
            for i in range(start, end):
                line_num = i + 1
                line = lines[i].rstrip()
                snippet_lines.append(f"{line_num:4d} {line}")

            return '\n'.join(snippet_lines)
        except Exception as e:
            return f"[Could not read code: {e}]"

    def _empty(self, reason: str) -> Dict[str, Any]:
        """Return a standard empty result dict."""
        return {
            "agent": self.name,
            "issues": [],
            "issue_count": 0,
            "metrics": {"tool": "None", "reason": reason},
            "llm_enhanced": False,
        }

    def _count_by_severity(self, issues: List[Issue]) -> Dict[str, int]:
        """Count issues grouped by severity level."""
        counts = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}
        for issue in issues:
            key = str(issue.severity).upper()
            if key in counts:
                counts[key] += 1
        return counts

    def _detect_language(self, file_path: str) -> Optional[Tuple[str, str, str]]:
        """Detect language for a file. Returns (lang_id, lang_name, ext) or None."""
        from utils.language_detector import LanguageDetector
        if not LanguageDetector.is_supported(file_path):
            return None
        lang_id = LanguageDetector.detect(file_path)
        lang_info = LanguageDetector.get_language_info(file_path)
        lang_name = lang_info["name"] if lang_info else lang_id
        ext = Path(file_path).suffix.lower()
        return lang_id, lang_name, ext

    def _dedup_raw_issues(self, raw_list: List[dict]) -> List[dict]:
        """Filter raw issue dicts, removing errors and duplicates."""
        seen = set()
        result = []
        for raw in raw_list:
            if "error" in raw:
                continue
            line = raw.get("line") or raw.get("line_number", 0)
            msg = raw.get("message", "")
            itype = raw.get("symbol") or raw.get("type", "issue")
            key = (itype, line, msg[:60])
            if key not in seen:
                seen.add(key)
                result.append(raw)
        return result

    def _enhance_with_llm(self, issue: Issue, context: Any = None) -> None:
        """Enhance an issue with LLM explanation, fix suggestion, and code change."""
        if not self.explanation_engine:
            return
        try:
            explanation = self.explanation_engine.explain_issue(issue)
            if explanation:
                issue.explanation = explanation
            fix = self.explanation_engine.suggest_fix(issue)
            if fix:
                issue.fix_suggestion = fix
            code_fix = self.explanation_engine.suggest_code_fix(issue)
            if code_fix:
                issue.ai_code_change = code_fix
        except Exception as e:
            self.log(f"LLM enhancement failed: {e}", "WARNING")

    @abstractmethod
    def analyze(self, file_path: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Analyze code file. Returns dict with agent, issues, issue_count, metrics."""
        pass

    def get_issues(self) -> List[Issue]:
        """Get all issues found by this agent"""
        return self.issues

    def get_critical_issues(self) -> List[Issue]:
        """Get only critical severity issues"""
        return [i for i in self.issues if i.severity == 'CRITICAL']

    def get_high_issues(self) -> List[Issue]:
        """Get high severity issues"""
        return [i for i in self.issues if i.severity == 'HIGH']

    def clear_issues(self):
        """Clear all stored issues"""
        self.issues = []

    def __repr__(self) -> str:
        return f"<{self.name} issues={len(self.issues)}>"
