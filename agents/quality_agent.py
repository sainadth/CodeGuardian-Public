"""
Quality Agent - Multi-Language Code Quality & Style Analysis
Uses Pylint for Python, ESLint for JS/TS, and Built-in patterns for ALL languages.
"""

from typing import List, Optional, Dict, Any
from pathlib import Path

from agents.base_agent import BaseAgent
from analyzers.pylint_analyzer import PylintAnalyzer
from analyzers.builtin_analyzer import BuiltinAnalyzer
from core.issue import Issue


class QualityAgent(BaseAgent):
    """
    Multi-Language Code Quality Analysis Agent

    Tool selection:
      Python      -> Pylint + Builtin
      JS/TS/JSX   -> ESLint (if available) + Builtin
      Others      -> Semgrep (if available) + Builtin
    """

    def __init__(self, groq_api_key=None, llm_client=None, use_llm: bool = True):
        super().__init__("QualityAgent", groq_api_key=groq_api_key,
                         llm_client=llm_client, use_llm=use_llm)

        # Python analyzer
        self.pylint_analyzer = PylintAnalyzer()

        # Built-in pattern analyzer (always available)
        self.builtin = BuiltinAnalyzer()

        # ESLint for JS/TS (optional)
        try:
            from analyzers.eslint_analyzer import ESLintAnalyzer
            self.eslint_analyzer = ESLintAnalyzer()
            self.has_eslint = True
        except Exception:
            self.eslint_analyzer = None
            self.has_eslint = False

        # Semgrep for multi-language (optional)
        try:
            from analyzers.semgrep_analyzer import SemgrepAnalyzer
            self.semgrep = SemgrepAnalyzer()
            self.has_semgrep = True
        except Exception:
            self.semgrep = None
            self.has_semgrep = False

    def analyze(self, file_path: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Analyze code quality for any supported language."""
        lang_info = self._detect_language(file_path)
        if lang_info is None:
            return self._empty(f"Unsupported file type: {Path(file_path).suffix}")

        lang_id, lang_name, ext = lang_info
        tools_used = []
        raw_results: list = []

        try:
            # 1) Language-specific tool
            if ext == ".py":
                try:
                    raw_results.extend(self.pylint_analyzer.analyze(file_path))
                    tools_used.append("Pylint")
                except Exception as e:
                    self.log(f"Pylint failed: {e}", "WARNING")

            elif ext in (".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs") and self.has_eslint:
                try:
                    raw_results.extend(self.eslint_analyzer.analyze(file_path))
                    tools_used.append("ESLint")
                except Exception as e:
                    self.log(f"ESLint failed: {e}", "WARNING")

            elif self.has_semgrep:
                try:
                    raw_results.extend(self.semgrep.scan(file_path))
                    tools_used.append("Semgrep")
                except Exception as e:
                    self.log(f"Semgrep failed: {e}", "WARNING")

            # 2) Built-in patterns (always runs)
            try:
                raw_results.extend(self.builtin.scan_quality(file_path, lang_id))
                tools_used.append("Builtin")
            except Exception:
                pass

            # Convert to Issue objects
            issues = self._convert_to_issues(raw_results, file_path, context)
            tool_label = " + ".join(tools_used) if tools_used else "None"

            return {
                "agent": self.name,
                "issues": issues,
                "issue_count": len(issues),
                "metrics": {"tool": f"{tool_label} ({lang_name})", "files_scanned": 1},
                "llm_enhanced": self.explanation_engine is not None,
            }

        except Exception as e:
            return {"agent": self.name, "issues": [], "issue_count": 0,
                    "metrics": {"error": str(e)}, "llm_enhanced": False}

    def _convert_to_issues(self, raw_list: List[dict], file_path: str,
                           context: Optional[Dict[str, Any]]) -> List[Issue]:
        """Convert heterogeneous raw results to Issue objects with dedup."""
        deduped = self._dedup_raw_issues(raw_list)
        issues = []

        for raw in deduped:
            line = raw.get("line") or raw.get("line_number", 0)
            msg = raw.get("message", "Quality issue detected")
            itype = raw.get("symbol") or raw.get("type", "quality-issue")
            severity = raw.get("severity", "LOW")
            rule_id = raw.get("message_id") or raw.get("rule_id") or raw.get("type", "")

            code = raw.get("code", "")
            if not code:
                code = self._get_code_snippet(file_path, line, context_lines=2)

            issue = Issue(
                type=itype,
                severity=severity,
                file_path=file_path,
                line_number=line,
                code_snippet=code,
                tool_message=msg,
                agent_name=self.name,
                category="code_quality",
                column=raw.get("column", 0),
                rule_id=rule_id,
            )

            # LLM enhancement for medium+ issues
            if self.explanation_engine and issue.severity in ("MEDIUM", "HIGH", "CRITICAL"):
                self._enhance_with_llm(issue, context)

            issues.append(issue)

        return issues
