"""
ReviewAgent — generates an executive code health review from ranked issues.
"""

import json
import re
from typing import List, Dict, Any

from core.issue import Issue


REVIEW_PROMPT = """\
You are a senior engineering lead reviewing a code analysis report.

Top issues by priority (false positives excluded):
{top_issues}

Agent summary:
{agent_summary}

Verification breakdown:
  confirmed={confirmed}, likely={likely}, uncertain={uncertain}, false_positive={false_positive}

Hotspot files (most issues):
{hotspot_files}

Project context: {project_type}, sensitivity: {data_sensitivity}
Total files analyzed: {total_files}
Effective severity counts (excluding false positives):
  CRITICAL={critical}, HIGH={high}, MEDIUM={medium}, LOW={low}

Provide a concise engineering review as JSON only:
{{
  "health_score": <integer 0-100>,
  "grade": "<A|B|C|D|F>",
  "risk_summary": "<2-3 sentences>",
  "hotspot_files": ["<file>", ...],
  "top_fixes": ["<fix description>", ...],
  "positive_findings": ["<positive finding>", ...],
  "priority_areas": ["<area>", ...]
}}"""


def _count_sev(
    issues: List[Issue], exclude_status: str = "false_positive"
) -> Dict[str, int]:
    """Count severity occurrences, optionally excluding a verification status."""
    counts = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}
    for iss in issues:
        vs = getattr(iss, "verification_status", None) or (
            iss.get("verification_status") if isinstance(iss, dict) else None
        )
        if exclude_status and vs == exclude_status:
            continue
        sev = str(iss.severity).upper() if hasattr(iss, "severity") else str(iss.get("severity", "")).upper()
        if sev in counts:
            counts[sev] += 1
    return counts


def _ver_counts(issues: List[Issue]) -> Dict[str, int]:
    """Return verification status breakdown."""
    counts = {"confirmed": 0, "likely": 0, "uncertain": 0, "false_positive": 0}
    for iss in issues:
        vs = getattr(iss, "verification_status", None) or (
            iss.get("verification_status") if isinstance(iss, dict) else None
        )
        if vs in counts:
            counts[vs] += 1
    return counts


def _get_severity(iss) -> str:
    if hasattr(iss, "severity"):
        return str(iss.severity).upper()
    return str(iss.get("severity", "")).upper()


class ReviewAgent:
    def __init__(self, llm_client=None):
        self.llm_client = llm_client

    def review(
        self,
        ranked_issues: List[Issue],
        agent_counts: Dict[str, int],
        context_dict: Dict[str, Any],
        total_files: int,
    ) -> Dict[str, Any]:
        """
        Build an executive summary using the LLM.
        False positives are excluded from scoring; uncertain issues are down-weighted.
        Falls back to heuristic scoring if LLM is unavailable.
        """
        # Effective issues exclude confirmed false positives
        effective_issues = [
            i for i in ranked_issues
            if getattr(i, "verification_status", None) != "false_positive"
        ]
        sev_counts = _count_sev(effective_issues, exclude_status="false_positive")
        vc = _ver_counts(ranked_issues)

        if self.llm_client:
            try:
                return self._llm_review(
                    effective_issues, agent_counts, context_dict,
                    total_files, sev_counts, vc,
                )
            except Exception as e:
                print(f"  ReviewAgent LLM failed, using fallback: {e}")

        return self._fallback_review(effective_issues, sev_counts, total_files, vc)

    # ── LLM path ──────────────────────────────────────────────────────────

    def _llm_review(
        self,
        ranked_issues: List[Issue],
        agent_counts: Dict[str, int],
        context_dict: Dict[str, Any],
        total_files: int,
        sev_counts: Dict[str, int],
        vc: Dict[str, int] = None,
    ) -> Dict[str, Any]:
        top10 = ranked_issues[:10]
        top_issues_text = "\n".join(
            f"- [{_get_severity(i)}] {i.type if hasattr(i, 'type') else i.get('type','')} "
            f"in {i.file_path if hasattr(i, 'file_path') else i.get('file_path','')} "
            f"(priority={i.final_priority if hasattr(i, 'final_priority') else '?'}): "
            f"{(i.orchestrator_notes or '') if hasattr(i, 'orchestrator_notes') else ''}"
            for i in top10
        )

        agent_summary = ", ".join(f"{k}={v}" for k, v in agent_counts.items())

        # Compute hotspot files
        file_counts: Dict[str, int] = {}
        for iss in ranked_issues:
            fp = iss.file_path if hasattr(iss, "file_path") else iss.get("file_path", "")
            file_counts[fp] = file_counts.get(fp, 0) + 1
        hotspots = sorted(file_counts, key=lambda f: file_counts[f], reverse=True)[:5]

        vc = vc or {}
        prompt = REVIEW_PROMPT.format(
            top_issues=top_issues_text or "None",
            agent_summary=agent_summary,
            hotspot_files=", ".join(hotspots) or "None",
            project_type=context_dict.get("project_type", "general"),
            data_sensitivity=context_dict.get("data_sensitivity", "standard"),
            total_files=total_files,
            critical=sev_counts["CRITICAL"],
            high=sev_counts["HIGH"],
            medium=sev_counts["MEDIUM"],
            low=sev_counts["LOW"],
            confirmed=vc.get("confirmed", 0),
            likely=vc.get("likely", 0),
            uncertain=vc.get("uncertain", 0),
            false_positive=vc.get("false_positive", 0),
        )

        response = self.llm_client.generate(prompt, max_tokens=800, purpose="review_generate")
        text = response if isinstance(response, str) else str(response)
        m = re.search(r'\{.*\}', text, re.DOTALL)
        if m:
            data = json.loads(m.group())
            data["hotspot_files"] = data.get("hotspot_files") or hotspots
            return data

        raise ValueError("LLM did not return valid JSON")

    # ── Fallback ──────────────────────────────────────────────────────────

    def _fallback_review(
        self,
        ranked_issues: List[Issue],
        sev_counts: Dict[str, int],
        total_files: int,
        vc: Dict[str, int] = None,
    ) -> Dict[str, Any]:
        # Verification-weighted scoring: confirmed=1.0, likely=0.8, uncertain=0.5
        _VER_WEIGHT = {"confirmed": 1.0, "likely": 0.8, "uncertain": 0.5, None: 0.7}
        _SEV_PENALTY = {"CRITICAL": 15, "HIGH": 8, "MEDIUM": 3, "LOW": 1}

        weighted_penalty = 0.0
        for iss in ranked_issues:
            sev = str(iss.severity if hasattr(iss, "severity") else iss.get("severity", "")).upper()
            vs = getattr(iss, "verification_status", None) or (
                iss.get("verification_status") if isinstance(iss, dict) else None
            )
            # false_positives excluded upstream; still guard here
            if vs == "false_positive":
                continue
            penalty = _SEV_PENALTY.get(sev, 2)
            weight = _VER_WEIGHT.get(vs, 0.7)
            weighted_penalty += penalty * weight

        # Fall back to count-based if no issues were weighted
        c = sev_counts["CRITICAL"]
        h = sev_counts["HIGH"]
        m = sev_counts["MEDIUM"]
        l = sev_counts["LOW"]

        if weighted_penalty == 0 and (c + h + m + l) > 0:
            weighted_penalty = c * 15 + h * 8 + m * 3 + l * 1

        health_score = max(0, int(100 - weighted_penalty))
        if health_score >= 90:
            grade = "A"
        elif health_score >= 75:
            grade = "B"
        elif health_score >= 60:
            grade = "C"
        elif health_score >= 40:
            grade = "D"
        else:
            grade = "F"

        # Hotspot files
        file_counts: Dict[str, int] = {}
        for iss in ranked_issues:
            fp = iss.file_path if hasattr(iss, "file_path") else iss.get("file_path", "")
            file_counts[fp] = file_counts.get(fp, 0) + 1
        hotspots = sorted(file_counts, key=lambda f: file_counts[f], reverse=True)[:5]

        top_fixes = []
        for iss in ranked_issues[:5]:
            fs = (iss.fix_suggestion or iss.tool_message) if hasattr(iss, "fix_suggestion") else iss.get("fix_suggestion") or iss.get("tool_message", "")
            if fs:
                top_fixes.append(fs[:120])

        summary_parts = []
        if c > 0:
            summary_parts.append(f"{c} critical issue(s) require immediate attention.")
        if h > 0:
            summary_parts.append(f"{h} high severity issue(s) should be resolved soon.")
        if m + l > 0:
            summary_parts.append(f"{m + l} medium/low issues detected for code quality improvement.")
        if not summary_parts:
            summary_parts.append("No significant issues found.")

        return {
            "health_score": health_score,
            "grade": grade,
            "risk_summary": " ".join(summary_parts),
            "hotspot_files": hotspots,
            "top_fixes": top_fixes,
            "positive_findings": ["Static analysis completed across all agents."],
            "priority_areas": (
                ["Security hardening"] if c + h > 0 else []
            ) + (
                ["Code quality"] if m > 5 else []
            ),
        }
