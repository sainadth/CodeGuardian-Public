"""
Performance Agent - Multi-Language Code Complexity & Maintainability Analysis
Uses Radon for Python complexity, built-in patterns for all languages.
"""

from typing import List, Optional, Dict, Any
from pathlib import Path

from agents.base_agent import BaseAgent
from analyzers.radon_analyzer import RadonAnalyzer
from analyzers.builtin_analyzer import BuiltinAnalyzer
from core.issue import Issue
from core.context import ProjectContext
from llm.explanation_engine import ExplanationEngine
from utils.language_detector import LanguageDetector


class PerformanceAgent(BaseAgent):
    """
    Multi-Language Performance & Complexity Analysis Agent

    Tool selection:
      Python  -> Radon (complexity + MI) + Builtin
      Others  -> Semgrep (if available) + Builtin
    """

    def __init__(self, groq_api_key=None, llm_client=None, use_llm: bool = True):
        super().__init__("PerformanceAgent")
        self.radon_analyzer = RadonAnalyzer()
        self.builtin = BuiltinAnalyzer()

        try:
            from analyzers.semgrep_analyzer import SemgrepAnalyzer
            self.semgrep = SemgrepAnalyzer()
            self.has_semgrep = True
        except Exception:
            self.semgrep = None
            self.has_semgrep = False

        # LLM enhancement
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
        """Analyze code complexity and performance for any supported language."""
        if not LanguageDetector.is_supported(file_path):
            return self._empty(f"Unsupported file type: {Path(file_path).suffix}")

        lang_id = LanguageDetector.detect(file_path)
        lang_info = LanguageDetector.get_language_info(file_path)
        lang_name = lang_info["name"] if lang_info else lang_id
        ext = Path(file_path).suffix.lower()
        tools_used = []
        raw_results: list = []

        try:
            # 1) Language-specific tool
            if ext == ".py":
                try:
                    raw_results.extend(self.radon_analyzer.analyze(file_path))
                    tools_used.append("Radon")
                except Exception as e:
                    self.log(f"Radon failed: {e}", "WARNING")
            elif self.has_semgrep:
                try:
                    raw_results.extend(self.semgrep.scan(file_path))
                    tools_used.append("Semgrep")
                except Exception as e:
                    self.log(f"Semgrep failed: {e}", "WARNING")

            # 2) Built-in patterns (always)
            try:
                raw_results.extend(self.builtin.scan_performance(file_path, lang_id))
                tools_used.append("Builtin")
            except Exception:
                pass

            issues = self._convert_to_issues(raw_results, file_path, context)
            tool_label = " + ".join(tools_used) if tools_used else "None"

            return {
                "agent": self.name,
                "issues": issues,
                "issue_count": len(issues),
                "metrics": {"tool": f"{tool_label} ({lang_name})", "files_scanned": 1},
            }

        except Exception as e:
            return {"agent": self.name, "issues": [], "issue_count": 0,
                    "metrics": {"error": str(e)}}

    def _convert_to_issues(self, raw_list, file_path, context):
        """Convert raw results (Radon/Semgrep/Builtin) to Issue objects."""
        issues = []
        seen = set()

        for raw in raw_list:
            if "error" in raw:
                continue

            line = raw.get("line") or raw.get("line_number", 0)
            msg = raw.get("message", "Performance issue detected")
            itype = raw.get("type", "complexity")
            severity = raw.get("severity", "LOW")

            dedup_key = (itype, line, msg[:60])
            if dedup_key in seen:
                continue
            seen.add(dedup_key)

            code = raw.get("code", "")
            if not code:
                code = self._get_code_snippet(file_path, line, context_lines=3)

            issue = Issue(
                type=itype,
                severity=severity,
                file_path=file_path,
                line_number=line,
                code_snippet=code,
                tool_message=msg,
                agent_name=self.name,
                category="performance",
                column=raw.get("column", 0),
                rule_id=raw.get("rule_id", ""),
            )

            # Add metadata
            issue.metadata = {
                "complexity": raw.get("complexity"),
                "rank": raw.get("rank"),
                "function": raw.get("function"),
                "mi_score": raw.get("mi_score"),
                "tool": raw.get("tool", "builtin"),
                "time_complexity": raw.get("time_complexity", ""),
                "space_complexity": raw.get("space_complexity", ""),
                "optimization_hint": raw.get("optimization_hint", ""),
            }

            if self.explanation_engine and issue.severity in ("MEDIUM", "HIGH", "CRITICAL"):
                self._enhance_with_llm(issue, context)

            issues.append(issue)

        return issues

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
