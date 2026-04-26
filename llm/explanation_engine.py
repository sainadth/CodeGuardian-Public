"""
LLM-powered Explanation Engine (TIER 2)
Generates human-friendly explanations and fix suggestions
"""

from typing import Dict, Any, Optional
from core.issue import Issue
from llm.groq_client import GroqClient


class ExplanationEngine:
    """TIER 2: LLM-powered explanation and enhancement"""
    
    def __init__(self, llm_client: Optional[GroqClient] = None):
        """
        Initialize explanation engine
        
        Args:
            llm_client: LLM client to use (creates default if None)
        """
        self.llm = llm_client or GroqClient()
    
    def explain_issue(self, issue: Issue, context: Optional[Any] = None) -> str:
        """Generate comprehensive explanation for an issue"""
        
        prompt = self._build_explanation_prompt(issue)
        return self.llm.generate(prompt, max_tokens=400, purpose="explain_issue")
    
    def suggest_fix(self, issue: Issue, context: Optional[Any] = None) -> str:
        """Return a 1-2 sentence human-readable fix recommendation."""
        prompt = self._build_fix_prompt(issue)
        return self.llm.generate(prompt, max_tokens=200, purpose="suggest_fix").strip()

    def suggest_code_fix(self, issue: Issue, context: Optional[Any] = None) -> str:
        """Return a concrete code-level change snippet."""
        prompt = self._build_code_fix_prompt(issue)
        return self._extract_code(self.llm.generate(prompt, max_tokens=300, purpose="suggest_code_fix"))
    
    def suggest_learning_resources(self, issue: Issue) -> list:
        """Suggest learning resources for this issue type"""
        
        # Predefined resources for common issues
        resources_map = {
            'SQL_INJECTION': [
                'https://owasp.org/www-community/attacks/SQL_Injection',
                'https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html'
            ],
            'XSS': [
                'https://owasp.org/www-community/attacks/xss/',
                'https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html'
            ],
            'HARDCODED_PASSWORD': [
                'https://cwe.mitre.org/data/definitions/798.html',
                'https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html'
            ],
        }
        
        # Check for partial matches
        for key, resources in resources_map.items():
            if key in issue.type.upper():
                return resources
        
        # Default OWASP resource
        return ['https://owasp.org/www-project-top-ten/']
    
    def assess_contextual_severity(
        self, 
        issue: Issue, 
        context: Dict[str, Any]
    ) -> str:
        """Adjust severity based on project context"""
        
        prompt = self._build_severity_prompt(issue, context)
        response = self.llm.generate(prompt, max_tokens=150, purpose="assess_severity")
        
        return self._parse_severity_adjustment(response, issue.severity)
    
    def _build_explanation_prompt(self, issue: Issue) -> str:
        """Build prompt for issue explanation"""
        
        return f"""You are a code security expert. Explain this issue clearly and concisely:

Issue Type: {issue.type}
Severity: {issue.severity}
Code:
```
{issue.code_snippet}
```
Line: {issue.line_number}
Message: {issue.tool_message}

Provide:
1. **What's Wrong:** Explain the issue in 1-2 sentences
2. **Why It Matters:** Real-world security impact
3. **How to Fix:** Specific, actionable fix guidance
4. **Prevention:** How to avoid this in future

Keep response under 200 words, clear and actionable."""
    
    def _build_fix_prompt(self, issue: Issue) -> str:
        """Build prompt for a human-readable fix recommendation."""
        return f"""You are a code quality expert. In 1-2 concise sentences, give a specific actionable fix for this issue.
Do NOT write code. Write a clear English recommendation only.

Issue type: {issue.type}
Message: {issue.tool_message}
Code:
```
{issue.code_snippet}
```

Recommendation (1-2 sentences, specific to this issue):"""

    def _build_code_fix_prompt(self, issue: Issue) -> str:
        """Build prompt for a concrete code-change snippet."""
        return f"""Generate a before/after code fix for this issue.

Issue: {issue.tool_message}
Code:
```
{issue.code_snippet}
```

Output ONLY a short before/after snippet (max 8 lines). No prose, just code."""
    
    def _build_severity_prompt(
        self, 
        issue: Issue, 
        context: Dict[str, Any]
    ) -> str:
        """Build prompt for severity assessment"""
        
        return f"""Assess if this issue's severity should be adjusted for this context:

Issue: {issue.type} (Base: {issue.severity})
Location: {issue.file_path}

Context:
- Project Type: {context.get('project_type', 'unknown')}
- Public API: {context.get('is_public', False)}
- Data Sensitivity: {context.get('data_sensitivity', 'medium')}
- Criticality: {context.get('criticality', 'medium')}

Answer: UPGRADE, DOWNGRADE, or KEEP
Reason: One sentence explaining why."""
    
    def _extract_code(self, response: str) -> str:
        """Extract code from markdown-wrapped response"""
        
        if '```' in response:
            # Extract from code block
            parts = response.split('```')
            if len(parts) >= 3:
                code = parts[1]
                # Remove language identifier
                if code.startswith('python') or code.startswith('py'):
                    code = '\n'.join(code.split('\n')[1:])
                return code.strip()
        
        return response.strip()
    
    def _parse_severity_adjustment(self, response: str, base_severity: str) -> str:
        """Parse severity adjustment from LLM response"""
        
        response = response.upper()
        severity_levels = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
        
        try:
            current_index = severity_levels.index(base_severity.upper())
        except ValueError:
            return base_severity
        
        if "UPGRADE" in response and current_index < 3:
            new_severity = severity_levels[current_index + 1]
            return new_severity
        elif "DOWNGRADE" in response and current_index > 0:
            new_severity = severity_levels[current_index - 1]
            return new_severity
        
        return base_severity
