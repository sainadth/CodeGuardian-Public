"""
OrchestratorAgent — cross-agent dedup, proximity grouping, conflict resolution,
LLM debate, and priority scoring.
"""

import json
import re
from typing import List, Set, Dict, Optional

from core.issue import Issue, Severity

# Types that are semantically identical — normalize to the canonical form before dedup.
_TYPE_ALIASES: Dict[str, str] = {
    "fixme":      "todo_comment",
    "fix-me":     "todo_comment",
    "fix_me":     "todo_comment",
}

CONTEXT_MULT: Dict[str, float] = {
    "medical_device": 2.0,
    "financial":      1.8,
    "web_application": 1.2,
    "general":        1.0,
}

SEV_BASE: Dict[str, int] = {
    "CRITICAL": 4,
    "HIGH":     3,
    "MEDIUM":   2,
    "LOW":      1,
}

DEBATE_PROMPT = """\
You are a code security expert adjudicating a conflict between two agents.
Agent {a} says {severity_a}: "{message_a}"
Agent {b} says {severity_b}: "{message_b}"
Project: {project_type}, sensitivity: {data_sensitivity}.
Respond with JSON only: {{"severity": "CRITICAL|HIGH|MEDIUM|LOW", "reasoning": "one sentence"}}"""


def _sev_str(issue: Issue) -> str:
    return str(issue.severity).upper()


def _max_severity(s1: str, s2: str) -> str:
    order = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
    i1 = order.index(s1) if s1 in order else 1
    i2 = order.index(s2) if s2 in order else 1
    return order[max(i1, i2)]


class OrchestratorAgent:
    def __init__(self, llm_client=None):
        self.llm_client = llm_client

    # ── Public entry point ────────────────────────────────────────────────

    def orchestrate(
        self,
        all_issues: List[Issue],
        context_dict: dict,
        uncovered_files: Set[str],
    ) -> List[Issue]:
        """
        1. Dedup exact matches (file, line, type[:30]) — merge agent_name
        2. Group by proximity (±3 lines, same file)
        3. Conflict detection per group
        4. Resolution: LOW/MEDIUM → max severity; HIGH/CRITICAL → LLM debate
        5. Priority scoring (0–100)
        6. Set orchestrator_notes + final_priority
        7. Return sorted by final_priority desc
        """
        if not all_issues:
            return []

        # 1. Dedup
        deduped = self._dedup(all_issues)

        # 2. Group by proximity
        groups = self._group_by_proximity(deduped)

        # 3 + 4. Resolve conflicts per group
        project_type = context_dict.get("project_type", "general")
        data_sensitivity = context_dict.get("data_sensitivity", "standard")
        resolved: List[Issue] = []
        for group in groups:
            if len(group) == 1:
                resolved.append(group[0])
            else:
                resolved.extend(self._resolve_group(group, project_type, data_sensitivity))

        # 5 + 6. Priority scoring
        ctx_mult = CONTEXT_MULT.get(project_type, 1.0)
        for issue in resolved:
            sev = _sev_str(issue)
            base = SEV_BASE.get(sev, 1)

            # Count how many agents contributed to this issue's group
            agents_in_group = len(set(
                a.strip() for a in (issue.agent_name or "").split("+")
            ))
            agree_mult = min(2.0, 1.0 + 0.3 * (agents_in_group - 1))

            cov_mult = 1.2 if issue.file_path in uncovered_files else 1.0

            priority = min(100, int(base * agree_mult * ctx_mult * cov_mult * 10))
            issue.final_priority = priority

            agents_note = f"Agents: {issue.agent_name}" if issue.agent_name else ""
            priority_note = f"Priority score: {priority}/100"
            issue.orchestrator_notes = f"{priority_note}. {agents_note}".strip(". ")

        # 7. Sort
        resolved.sort(key=lambda i: (i.final_priority or 0), reverse=True)
        return resolved

    # ── Dedup ─────────────────────────────────────────────────────────────

    def _dedup(self, issues: List[Issue]) -> List[Issue]:
        # Normalize type aliases so semantically identical issues share a dedup key.
        for issue in issues:
            canonical = _TYPE_ALIASES.get(str(issue.type).lower())
            if canonical:
                issue.type = canonical
        seen: Dict[str, Issue] = {}
        for issue in issues:
            key = f"{issue.file_path}:{issue.line_number}:{issue.type[:30]}"
            if key in seen:
                existing = seen[key]
                # Merge agent names
                existing_agents = set(existing.agent_name.split("+"))
                existing_agents.add(issue.agent_name)
                existing.agent_name = "+".join(sorted(existing_agents))
                # Take higher severity
                existing.severity = _max_severity(_sev_str(existing), _sev_str(issue))
            else:
                seen[key] = issue
        return list(seen.values())

    # ── Proximity grouping ────────────────────────────────────────────────

    def _group_by_proximity(self, issues: List[Issue]) -> List[List[Issue]]:
        groups: List[List[Issue]] = []
        used = [False] * len(issues)

        for i, issue in enumerate(issues):
            if used[i]:
                continue
            group = [issue]
            used[i] = True
            for j, other in enumerate(issues):
                if used[j] or j == i:
                    continue
                if (other.file_path == issue.file_path and
                        abs((other.line_number or 0) - (issue.line_number or 0)) <= 3):
                    group.append(other)
                    used[j] = True
            groups.append(group)
        return groups

    # ── Conflict resolution ───────────────────────────────────────────────

    def _resolve_group(
        self, group: List[Issue], project_type: str, data_sensitivity: str
    ) -> List[Issue]:
        """Detect multi-agent conflicts and resolve them."""
        agent_names = [i.agent_name for i in group]
        unique_agents = set(agent_names)

        if len(unique_agents) < 2:
            return group

        # Highest severity in group
        max_sev = max(group, key=lambda i: SEV_BASE.get(_sev_str(i), 0))
        max_sev_str = _sev_str(max_sev)

        if max_sev_str in ("HIGH", "CRITICAL") and self.llm_client:
            # LLM debate for the two highest-severity conflicting issues
            sorted_group = sorted(
                group, key=lambda i: SEV_BASE.get(_sev_str(i), 0), reverse=True
            )
            a, b = sorted_group[0], sorted_group[1]
            resolved_sev, summary = self._llm_debate(
                a, b, project_type, data_sensitivity
            )
            # Apply resolved severity to the primary issue
            a.severity = resolved_sev
            a.debate_summary = summary
            # Merge remaining into primary
            for other in sorted_group[1:]:
                a.agent_name = "+".join(sorted(set(
                    a.agent_name.split("+") + other.agent_name.split("+")
                )))
            return [a]
        else:
            # LOW/MEDIUM: take max severity, merge agents into primary
            primary = max(group, key=lambda i: SEV_BASE.get(_sev_str(i), 0))
            for other in group:
                if other is primary:
                    continue
                primary.agent_name = "+".join(sorted(set(
                    primary.agent_name.split("+") + other.agent_name.split("+")
                )))
            return [primary]

    def _llm_debate(
        self, a: Issue, b: Issue, project_type: str, data_sensitivity: str
    ):
        """Ask LLM to adjudicate between two conflicting issues."""
        prompt = DEBATE_PROMPT.format(
            a=a.agent_name, severity_a=_sev_str(a), message_a=a.tool_message[:200],
            b=b.agent_name, severity_b=_sev_str(b), message_b=b.tool_message[:200],
            project_type=project_type, data_sensitivity=data_sensitivity,
        )
        try:
            response = self.llm_client.generate(
                prompt, max_tokens=200, purpose="orchestrator_debate"
            )
            text = response if isinstance(response, str) else str(response)
            # Extract JSON from response
            m = re.search(r'\{.*\}', text, re.DOTALL)
            if m:
                data = json.loads(m.group())
                sev = data.get("severity", _sev_str(a)).upper()
                if sev not in ("CRITICAL", "HIGH", "MEDIUM", "LOW"):
                    sev = _sev_str(a)
                reasoning = data.get("reasoning", "")
                summary = f"LLM adjudicated {_sev_str(a)} vs {_sev_str(b)} → {sev}. {reasoning}"
                return sev, summary
        except Exception as e:
            print(f"  OrchestratorAgent LLM debate failed: {e}")

        # Fallback: take max severity
        return _max_severity(_sev_str(a), _sev_str(b)), None
