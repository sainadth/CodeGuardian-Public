"""
Security Agent for CodeGuardian
Uses Bandit for Python and Semgrep for multi-language security analysis
"""

from typing import Dict, Any, List, Optional
from pathlib import Path
from agents.base_agent import BaseAgent
from analyzers.bandit_analyzer import BanditAnalyzer
from analyzers.semgrep_analyzer import SemgrepAnalyzer
from core.issue import Issue
from llm.groq_client import GroqClient


class SecurityAgent(BaseAgent):
    """
    Security analysis agent - TIER 1 (Bandit) + TIER 2 (LLM) Hybrid
    
    Responsibilities:
    - Detect OWASP Top 10 vulnerabilities
    - Identify injection attacks (SQL, XSS, CSRF)
    - Validate cryptographic implementations
    - Check authentication/authorization flaws
    - Provide LLM-enhanced explanations
    """
    
    def __init__(self, use_llm: bool = True, llm_client: Optional[GroqClient] = None):
        """
        Initialize Security Agent
        
        Args:
            use_llm: Whether to use LLM for explanations (default: True)
            llm_client: Custom LLM client (optional, creates default if None)
        """
        super().__init__("SecurityAgent")
        
        # TIER 1: Static analysis tools
        self.bandit = BanditAnalyzer()  # Python-only
        
        # Semgrep for multi-language support
        try:
            self.semgrep = SemgrepAnalyzer()
            self.has_semgrep = True
        except Exception as e:
            print(f"Warning: Semgrep not available: {e}")
            self.semgrep = None
            self.has_semgrep = False
        
        # TIER 2: LLM enhancement (optional)
        self.use_llm = use_llm
        self.llm = llm_client
        
        # Lazy load LLM only when needed
        if self.use_llm and self.llm is None:
            try:
                self.llm = GroqClient()
            except Exception as e:
                print(f"Warning: LLM not available: {e}")
                self.use_llm = False
    
    def analyze(self, file_path: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Analyze file for security vulnerabilities
        
        Args:
            file_path: Path to file to analyze (Python, JS, TS, etc.)
            context: Project context (type, criticality, etc.)
            
        Returns:
            Analysis results with issues and metrics
        """
        context = context or {}
        file_ext = Path(file_path).suffix.lower()
        
        # Choose appropriate tool based on file type
        if file_ext == '.py':
            # Use Bandit for Python files
            scan_results = self.bandit.scan(file_path)
            tool_used = 'Bandit'
        elif self.has_semgrep:
            # Use Semgrep for all other languages
            scan_results = self.semgrep.scan(file_path)
            tool_used = 'Semgrep'
        else:
            # No suitable tool available
            return {
                'agent': self.name,
                'issues': [],
                'issue_count': 0,
                'metrics': {'tool': 'None', 'reason': 'No suitable security scanner available'},
                'llm_enhanced': False
            }
        
        # Convert to Issue objects
        issues: List[Issue] = []
        for result in scan_results:
            if 'error' in result:
                # Silent error logging
                continue
            
            issue = Issue(
                type=result['type'],
                severity=result['severity'],
                file_path=file_path,
                line_number=result['line_number'],
                code_snippet=result['code'],
                tool_message=result['message'],
                agent_name=self.name,
                category='security',
                confidence=result.get('confidence'),
                cwe_id=result.get('cwe_id'),
                rule_id=result.get('type')
            )
            
            # TIER 2: LLM enhancement (optional)
            if self.use_llm and self.llm and issue.severity in ['CRITICAL', 'HIGH']:
                try:
                    issue.explanation = self._generate_explanation(issue)
                    issue.fix_suggestion = self._suggest_fix(issue)
                    issue.contextual_severity = self._assess_contextual_severity(
                        issue, context
                    )
                except Exception as e:
                    # Silent error - continue without LLM enhancement
                    pass
            
            issues.append(issue)
        
        self.issues = issues
        llm_enhanced = self.use_llm and self.llm is not None
        
        return {
            'agent': self.name,
            'issues': issues,
            'issue_count': len(issues),
            'metrics': {
                'tool': tool_used,
                'files_scanned': 1,
                'vulnerabilities_by_severity': self._count_by_severity(issues)
            },
            'llm_enhanced': llm_enhanced
        }
    
    def _generate_explanation(self, issue: Issue) -> str:
        """Generate human-friendly explanation using LLM"""
        
        prompt = f"""Explain this security issue in simple, clear terms:

Issue Type: {issue.type}
Severity: {issue.severity}
CWE: {issue.cwe_id or 'Not specified'}
Code:
```python
{issue.code_snippet}
```
Line: {issue.line_number}
Message: {issue.tool_message}

Provide a concise explanation with:
1. What's wrong (1-2 sentences)
2. Why it's dangerous (real-world impact)
3. How to fix it (specific guidance)

Keep it under 150 words and actionable."""

        return self.llm.generate(prompt, max_tokens=300)
    
    def _suggest_fix(self, issue: Issue) -> str:
        """Generate code fix suggestion using LLM"""
        
        prompt = f"""Provide a secure code fix for this vulnerability:

Vulnerable Code:
```python
{issue.code_snippet}
```

Issue: {issue.tool_message}

Provide ONLY the fixed code snippet (no explanation, just code):
```python
"""

        response = self.llm.generate(prompt, max_tokens=200)
        
        # Extract code from response
        if '```python' in response:
            code = response.split('```python')[1].split('```')[0].strip()
            return code
        elif '```' in response:
            code = response.split('```')[1].split('```')[0].strip()
            return code
        
        return response.strip()
    
    def _assess_contextual_severity(
        self, 
        issue: Issue, 
        context: Dict[str, Any]
    ) -> str:
        """Assess severity based on project context using LLM"""
        
        project_type = context.get('project_type', 'web_application')
        is_public = context.get('is_public', False)
        data_sensitivity = context.get('data_sensitivity', 'medium')
        
        prompt = f"""Assess if this security issue's severity should be adjusted based on context:

Issue: {issue.type}
Base Severity: {issue.severity}
Location: {issue.file_path}:{issue.line_number}

Project Context:
- Type: {project_type}
- Public-facing: {is_public}
- Data sensitivity: {data_sensitivity}

Should severity be UPGRADED, DOWNGRADED, or KEPT the same?
Answer with just one word: UPGRADE, DOWNGRADE, or KEEP

Then briefly explain why in one sentence."""

        response = self.llm.generate(prompt, max_tokens=100)
        return self._parse_severity_adjustment(response, issue.severity)
    
    def _parse_severity_adjustment(self, response: str, base_severity: str) -> str:
        """Parse LLM response for severity adjustment"""
        
        response = response.upper()
        severity_levels = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
        
        try:
            current_index = severity_levels.index(base_severity.upper())
        except ValueError:
            return base_severity
        
        if "UPGRADE" in response and current_index < 3:
            return severity_levels[current_index + 1]
        elif "DOWNGRADE" in response and current_index > 0:
            return severity_levels[current_index - 1]
        else:
            return base_severity
