"""
SARIF 2.1.0 generator for CodeGuardian issues.
"""

from typing import List, Dict, Any


LEVEL_MAP = {
    "CRITICAL": "error",
    "HIGH":     "error",
    "MEDIUM":   "warning",
    "LOW":      "note",
}


def generate_sarif(issues: List[Dict[str, Any]], tool_name: str = "CodeGuardian") -> Dict[str, Any]:
    """Generate SARIF 2.1.0 compatible output from a list of issue dicts."""
    rules: Dict[str, Dict] = {}
    results: List[Dict] = []

    for issue in issues:
        issue_type = issue.get("type", "ISSUE")
        rule_id = issue.get("rule_id") or f"CG-{issue_type[:20]}"

        if rule_id not in rules:
            rules[rule_id] = {
                "id": rule_id,
                "name": issue_type,
                "shortDescription": {"text": issue_type.replace("_", " ").title()},
            }

        sev = str(issue.get("severity", "")).upper()
        level = LEVEL_MAP.get(sev, "warning")

        line = issue.get("line_number") or issue.get("line") or 1
        if not isinstance(line, int) or line < 1:
            line = 1

        results.append({
            "ruleId": rule_id,
            "level": level,
            "message": {"text": issue.get("tool_message") or issue.get("description") or ""},
            "locations": [{
                "physicalLocation": {
                    "artifactLocation": {
                        "uri": issue.get("file_path") or issue.get("file") or "",
                    },
                    "region": {"startLine": line},
                }
            }],
        })

    return {
        "$schema": "https://raw.githubusercontent.com/oasis-tcs/sarif-spec/master/Schemata/sarif-schema-2.1.0.json",
        "version": "2.1.0",
        "runs": [{
            "tool": {
                "driver": {
                    "name": tool_name,
                    "version": "1.0.0",
                    "rules": list(rules.values()),
                }
            },
            "results": results,
        }],
    }
