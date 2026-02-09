"""
Security Agent for CodeGuardian
Multi-language security analysis supporting 16+ languages.
Uses Bandit for Python, Semgrep for multi-language, and built-in patterns as universal fallback.
"""

from typing import Dict, Any, List, Optional
from pathlib import Path
from agents.base_agent import BaseAgent
from analyzers.bandit_analyzer import BanditAnalyzer
from analyzers.builtin_analyzer import BuiltinAnalyzer
from core.issue import Issue
from llm.groq_client import GroqClient
from utils.language_detector import LanguageDetector


class SecurityAgent(BaseAgent):
    """
    Multi-language Security Analysis Agent

    Tool selection priority:
      Python  -> Bandit + Builtin patterns
      JS/TS   -> Semgrep (if available) + Builtin patterns
      Others  -> Semgrep (if available) + Builtin patterns
    """

    def __init__(self, groq_api_key: Optional[str] = None, use_llm: bool = True, llm_client: Optional[GroqClient] = None):
        super().__init__("SecurityAgent")

        # Tier 1 - Static tools
        self.bandit = BanditAnalyzer()
        self.builtin = BuiltinAnalyzer()

        # Semgrep (optional)
        try:
            from analyzers.semgrep_analyzer import SemgrepAnalyzer
            self.semgrep = SemgrepAnalyzer()
            self.has_semgrep = True
        except Exception:
            self.semgrep = None
            self.has_semgrep = False

        # Tier 2 - LLM
        self.use_llm = use_llm
        self.llm = llm_client
        if self.use_llm and self.llm is None:
            try:
                self.llm = GroqClient(api_key=groq_api_key) if groq_api_key else GroqClient()
            except Exception:
                self.use_llm = False

    def analyze(self, file_path: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Analyze file for security vulnerabilities (all languages)."""
        context = context or {}

        if not LanguageDetector.is_supported(file_path):
            return self._empty("Unsupported file type")

        lang_id = LanguageDetector.detect(file_path)
        lang_info = LanguageDetector.get_language_info(file_path)
        lang_name = lang_info["name"] if lang_info else lang_id
        ext = Path(file_path).suffix.lower()
        tools_used = []
        raw_results: List[dict] = []

        # 1) Language-specific tool
        if ext == ".py":
            try:
                raw_results.extend(self.bandit.scan(file_path))
                tools_used.append("Bandit")
            except Exception as e:
                self.log(f"Bandit failed: {e}", "WARNING")
        elif self.has_semgrep:
            try:
                raw_results.extend(self.semgrep.scan(file_path))
                tools_used.append("Semgrep")
            except Exception as e:
                self.log(f"Semgrep failed: {e}", "WARNING")

        # 2) Built-in patterns (always runs)
        try:
            raw_results.extend(self.builtin.scan_security(file_path, lang_id))
            tools_used.append("Builtin")
        except Exception as e:
            self.log(f"Builtin scan failed: {e}", "WARNING")

        # Convert to Issue objects (with dedup)
        issues = self._convert_to_issues(raw_results, file_path, context)
        self.issues = issues
        tool_label = " + ".join(tools_used) if tools_used else "None"

        return {
            "agent": self.name,
            "issues": issues,
            "issue_count": len(issues),
            "metrics": {
                "tool": f"{tool_label} ({lang_name})",
                "files_scanned": 1,
                "vulnerabilities_by_severity": self._count_by_severity(issues),
            },
            "llm_enhanced": self.use_llm and self.llm is not None,
        }

    def _convert_to_issues(self, raw_list, file_path, context):
        issues = []
        seen = set()
        for raw in raw_list:
            if "error" in raw:
                continue
            line = raw.get("line_number") or raw.get("line", 0)
            msg = raw.get("message", "Security issue detected")
            itype = raw.get("type", "security_issue")
            dedup_key = (itype, line, msg[:60])
            if dedup_key in seen:
                continue
            seen.add(dedup_key)

            code = raw.get("code", raw.get("code_snippet", ""))
            if not code:
                code = self._get_code_snippet(file_path, line, context_lines=2)

            issue = Issue(
                type=itype,
                severity=raw.get("severity", "MEDIUM"),
                file_path=file_path,
                line_number=line,
                code_snippet=code,
                tool_message=msg,
                agent_name=self.name,
                category="security",
                confidence=raw.get("confidence"),
                cwe_id=raw.get("cwe_id"),
                rule_id=raw.get("rule_id") or raw.get("type"),
            )
            if self.use_llm and self.llm and issue.severity in ("CRITICAL", "HIGH"):
                try:
                    issue.explanation = self._generate_explanation(issue)
                    issue.fix_suggestion = self._suggest_fix(issue)
                    issue.contextual_severity = self._assess_contextual_severity(issue, context)
                except Exception:
                    pass
            issues.append(issue)
        return issues

    def _empty(self, reason):
        return {"agent": self.name, "issues": [], "issue_count": 0,
                "metrics": {"tool": "None", "reason": reason}, "llm_enhanced": False}

    def _count_by_severity(self, issues: List[Issue]) -> Dict[str, int]:
        counts = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}
        for i in issues:
            s = i.severity.upper()
            if s in counts:
                counts[s] += 1
        return counts

    def _generate_explanation(self, issue: Issue) -> str:
        prompt = f"""Explain this security issue concisely:
Type: {issue.type}  Severity: {issue.severity}  CWE: {issue.cwe_id or "N/A"}
Code: {issue.code_snippet}
Message: {issue.tool_message}
Provide: 1) What is wrong  2) Why dangerous  3) How to fix. Under 120 words."""
        return self.llm.generate(prompt, max_tokens=300)

    def _suggest_fix(self, issue: Issue) -> str:
        prompt = f"""Provide a secure code fix for:
{issue.code_snippet}
Issue: {issue.tool_message}
Provide ONLY the fixed code snippet:"""
        resp = self.llm.generate(prompt, max_tokens=200)
        if "```" in resp:
            parts = resp.split("```")
            if len(parts) >= 2:
                code = parts[1]
                for lang in ("python", "java", "javascript", "go", "rust", "c", "ruby", "php"):
                    if code.startswith(lang):
                        code = code.split("\n", 1)[-1]
                        break
                return code.strip()
        return resp.strip()

    def _assess_contextual_severity(self, issue: Issue, context: Dict) -> str:
        project_type = context.get("project_type", "web_application")
        data_sensitivity = context.get("data_sensitivity", "medium")
        prompt = f"""Should severity be adjusted?
Issue: {issue.type}  Severity: {issue.severity}
Project: {project_type}  Data: {data_sensitivity}
Answer: UPGRADE, DOWNGRADE, or KEEP. One word then one sentence."""
        resp = self.llm.generate(prompt, max_tokens=100)
        return self._parse_severity_adjustment(resp, issue.severity)

    def _parse_severity_adjustment(self, response: str, base: str) -> str:
        levels = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
        try:
            idx = levels.index(base.upper())
        except ValueError:
            return base
        r = response.upper()
        if "UPGRADE" in r and idx < 3:
            return levels[idx + 1]
        if "DOWNGRADE" in r and idx > 0:
            return levels[idx - 1]
        return base
