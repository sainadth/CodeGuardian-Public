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


class SecurityAgent(BaseAgent):
    """
    Multi-language Security Analysis Agent

    Tool selection priority:
      Python  -> Bandit + Builtin patterns
      JS/TS   -> Semgrep (if available) + Builtin patterns
      Others  -> Semgrep (if available) + Builtin patterns
    """

    def __init__(self, groq_api_key: Optional[str] = None, use_llm: bool = True,
                 llm_client=None):
        super().__init__("SecurityAgent", groq_api_key=groq_api_key,
                         llm_client=llm_client, use_llm=use_llm)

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

    def analyze(self, file_path: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Analyze file for security vulnerabilities (all languages)."""
        context = context or {}

        lang_info = self._detect_language(file_path)
        if lang_info is None:
            return self._empty("Unsupported file type")

        lang_id, lang_name, ext = lang_info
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
            "llm_enhanced": self.use_llm and self.llm_client is not None,
        }

    def _convert_to_issues(self, raw_list: List[dict], file_path: str,
                           context: Dict[str, Any]) -> List[Issue]:
        deduped = self._dedup_raw_issues(raw_list)
        issues = []

        for raw in deduped:
            line = raw.get("line_number") or raw.get("line", 0)
            msg = raw.get("message", "Security issue detected")
            itype = raw.get("type", "security_issue")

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
            if self.use_llm and self.llm_client and issue.severity in ("CRITICAL", "HIGH", "MEDIUM"):
                try:
                    issue.explanation = self._generate_explanation(issue)
                    issue.fix_suggestion = self._suggest_fix(issue)
                    issue.contextual_severity = self._assess_contextual_severity(issue, context)
                except Exception:
                    pass
            issues.append(issue)
        return issues

    # --- SecurityAgent-specific LLM methods (custom prompting) ---

    def _generate_explanation(self, issue: Issue) -> str:
        prompt = f"""Explain this security issue concisely:
Type: {issue.type}  Severity: {issue.severity}  CWE: {issue.cwe_id or "N/A"}
Code: {issue.code_snippet}
Message: {issue.tool_message}
Provide: 1) What is wrong  2) Why dangerous  3) How to fix. Under 120 words."""
        return self.llm_client.generate(prompt, max_tokens=300, purpose="security_explain")

    def _suggest_fix(self, issue: Issue) -> str:
        prompt = f"""Provide a secure code fix for:
{issue.code_snippet}
Issue: {issue.tool_message}
Provide ONLY the fixed code snippet:"""
        resp = self.llm_client.generate(prompt, max_tokens=200, purpose="security_fix")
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
        resp = self.llm_client.generate(prompt, max_tokens=100, purpose="security_severity")
        return self._parse_severity_adjustment(resp, str(issue.severity))

    @staticmethod
    def _parse_severity_adjustment(response: str, base: str) -> str:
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
