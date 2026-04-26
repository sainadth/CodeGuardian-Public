"""
VerificationAgent — classifies each issue's correctness confidence.

Statuses
--------
confirmed     : Strong evidence the issue is a real finding.
likely        : Probably real; some uncertainty remains.
uncertain     : Cannot determine without deeper context.
false_positive: Evidence suggests the issue is NOT real.

The agent uses heuristic rules for all issues and optionally asks an LLM
to adjudicate top-priority CRITICAL/HIGH issues when a client is available.
"""

import json
import re
from typing import List, Dict, Any

from core.issue import Issue


# ── Heuristic thresholds ─────────────────────────────────────────────────────

_SEV_WEIGHT: Dict[str, float] = {
    "CRITICAL": 1.0,
    "HIGH": 0.85,
    "MEDIUM": 0.65,
    "LOW": 0.45,
}

_VERIFY_PROMPT = """\
You are a code review expert verifying whether a reported issue is a genuine \
finding or a potential false positive.

Issue type  : {issue_type}
Severity    : {severity}
File        : {file_path}  line {line_number}
Tool message: {tool_message}
Code snippet: {code_snippet}

Classify this issue and respond with JSON only:
{{"status": "confirmed|likely|uncertain|false_positive",
  "confidence": <float 0.0-1.0>,
  "reason": "<one concise sentence>"}}
"""

# Max issues to send to LLM for verification (cost control)
_LLM_VERIFY_LIMIT = 8


class VerificationAgent:
    def __init__(self, llm_client=None):
        self.llm_client = llm_client

    # ── Public entry point ────────────────────────────────────────────────────

    def verify(
        self,
        issues: List[Issue],
        context_dict: Dict[str, Any],
    ) -> List[Issue]:
        """
        Assign verification_status, verification_confidence, and
        verification_reason to every issue.  Returns the same list
        (mutates in place to keep memory efficient).
        """
        if not issues:
            return issues

        # Heuristic pass for all issues
        for iss in issues:
            self._heuristic_verify(iss)

        # LLM pass for top-priority uncertain/unconfirmed CRITICAL/HIGH issues
        if self.llm_client:
            candidates = [
                i for i in issues
                if str(i.severity).upper() in ("CRITICAL", "HIGH")
                and i.verification_status in ("likely", "uncertain")
            ]
            # Sort by priority, take top N
            candidates.sort(key=lambda x: x.final_priority or 0, reverse=True)
            for iss in candidates[:_LLM_VERIFY_LIMIT]:
                self._llm_verify(iss)

        return issues

    # ── Heuristic verification ────────────────────────────────────────────────

    def _heuristic_verify(self, issue: Issue) -> None:
        """Rule-based verification — no LLM required."""
        sev = str(issue.severity).upper()
        agent = (issue.agent_name or "").lower()
        multiple_agents = "+" in (issue.agent_name or "")
        has_debate = bool(issue.debate_summary)
        agent_confidence = str(issue.confidence or "").upper()

        # Multi-agent agreement is a strong correctness signal
        if multiple_agents and has_debate:
            self._set(issue, "confirmed", 0.92,
                      "Multiple agents detected and LLM adjudicated this finding.")
            return

        if multiple_agents:
            self._set(issue, "confirmed", 0.85,
                      "Independently detected by multiple specialist agents.")
            return

        if has_debate:
            self._set(issue, "confirmed", 0.88,
                      "LLM debate resolved severity — finding is credible.")
            return

        # High agent-level confidence
        if agent_confidence == "HIGH":
            self._set(issue, "confirmed", 0.80,
                      "Agent reported high confidence on this finding.")
            return

        # Dependency audit findings (structural, not code-level) are likely real
        # but we don't have the actual code to confirm them
        if "dependency" in agent or "audit" in agent:
            self._set(issue, "likely", 0.70,
                      "Dependency-level finding — structurally valid but code-unconfirmed.")
            return

        # Severity-based fallback
        base_confidence = _SEV_WEIGHT.get(sev, 0.6)

        if sev in ("CRITICAL", "HIGH"):
            if agent_confidence == "MEDIUM":
                self._set(issue, "likely", min(0.78, base_confidence + 0.05),
                          "High-severity finding with medium tool confidence.")
            else:
                self._set(issue, "likely", base_confidence,
                          "High-severity finding from a single agent.")
        elif sev == "MEDIUM":
            if issue.explanation:
                self._set(issue, "likely", 0.65,
                          "Medium-severity with LLM explanation — likely valid.")
            else:
                self._set(issue, "uncertain", 0.50,
                          "Medium-severity without additional context.")
        else:  # LOW
            if not issue.explanation:
                self._set(issue, "uncertain", 0.40,
                          "Low-severity finding with no supporting explanation.")
            else:
                self._set(issue, "likely", 0.55,
                          "Low-severity with explanation — probably valid.")

    # ── LLM verification ─────────────────────────────────────────────────────

    def _llm_verify(self, issue: Issue) -> None:
        """Ask the LLM to verify a single issue; update fields if successful."""
        prompt = _VERIFY_PROMPT.format(
            issue_type=issue.type,
            severity=issue.severity,
            file_path=issue.file_path,
            line_number=issue.line_number,
            tool_message=(issue.tool_message or "")[:300],
            code_snippet=(issue.code_snippet or "")[:400],
        )
        try:
            response = self.llm_client.generate(
                prompt, max_tokens=200, purpose="verify_issue"
            )
            text = response if isinstance(response, str) else str(response)
            m = re.search(r"\{.*\}", text, re.DOTALL)
            if not m:
                return
            data = json.loads(m.group())
            status = data.get("status", "").lower()
            if status not in ("confirmed", "likely", "uncertain", "false_positive"):
                return
            confidence = float(data.get("confidence", 0.7))
            reason = str(data.get("reason", ""))
            self._set(issue, status, confidence,
                      f"LLM verification: {reason}" if reason else "LLM verified.")
        except Exception as e:
            print(f"  VerificationAgent LLM call failed for {issue.type}: {e}")

    # ── Helper ────────────────────────────────────────────────────────────────

    @staticmethod
    def _set(
        issue: Issue,
        status: str,
        confidence: float,
        reason: str,
    ) -> None:
        issue.verification_status = status
        issue.verification_confidence = round(confidence, 2)
        issue.verification_reason = reason
