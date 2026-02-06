"""
Quality Agent - Code Quality & Style Analysis
Uses Pylint for Python and Semgrep for multi-language quality checks
"""

from typing import List, Optional, Dict, Any
from pathlib import Path

from agents.base_agent import BaseAgent
from analyzers.pylint_analyzer import PylintAnalyzer
from analyzers.semgrep_analyzer import SemgrepAnalyzer
from core.issue import Issue
from core.context import ProjectContext
from llm.explanation_engine import ExplanationEngine


class QualityAgent(BaseAgent):
    """Agent for analyzing code quality and style"""
    
    def __init__(self, llm_client=None):
        """
        Initialize Quality Agent
        
        Args:
            llm_client: Optional LLM client for enhanced explanations
        """
        super().__init__("QualityAgent")
        self.pylint_analyzer = PylintAnalyzer()  # Python-only
        
        # Semgrep for multi-language support
        try:
            self.semgrep = SemgrepAnalyzer()
            self.has_semgrep = True
        except Exception:
            self.semgrep = None
            self.has_semgrep = False
        
        self.explanation_engine = ExplanationEngine(llm_client) if llm_client else None
    
    def analyze(
        self, 
        file_path: str, 
        context: Optional[ProjectContext] = None
    ) -> Dict[str, Any]:
        """
        Analyze code quality
        
        Args:
            file_path: Path to file to analyze
            context: Optional project context
            
        Returns:
            Dict with issues and metrics
        """
        file_ext = Path(file_path).suffix.lower()
        
        try:
            if file_ext == '.py':
                # Use Pylint for Python
                raw_issues = self.pylint_analyzer.analyze(file_path)
                tool_used = 'Pylint'
            elif self.has_semgrep and file_ext in ['.js', '.jsx', '.ts', '.tsx', '.java', '.go', '.rb', '.php']:
                # Use Semgrep for other languages (placeholder - would need specific quality rulesets)
                # For now, return empty results for non-Python files
                return {
                    'agent': self.name,
                    'issues': [],
                    'issue_count': 0,
                    'metrics': {'tool': 'None', 'reason': f'Quality checks for {file_ext} not yet implemented'}
                }
            else:
                return {
                    'agent': self.name,
                    'issues': [],
                    'issue_count': 0,
                    'metrics': {'tool': 'None'}
                }
            
            # Convert to Issue objects
            issues = []
            for raw in raw_issues:
                issue = self._create_issue(raw, file_path, context)
                
                # Enhance with LLM for HIGH/CRITICAL issues
                if self.explanation_engine and issue.severity in ['HIGH', 'CRITICAL']:
                    self._enhance_with_llm(issue, context)
                
                issues.append(issue)
            
            return {
                'agent': self.name,
                'issues': issues,
                'issue_count': len(issues),
                'metrics': {'tool': tool_used, 'files_scanned': 1}
            }
            
        except Exception as e:
            return {
                'agent': self.name,
                'issues': [],
                'issue_count': 0,
                'metrics': {'error': str(e)}
            }
    
    def _create_issue(
        self, 
        raw_issue: dict, 
        file_path: str,
        context: Optional[ProjectContext]
    ) -> Issue:
        """Create Issue object from Pylint output"""
        
        # Read code context
        code_snippet = self._get_code_snippet(
            file_path, 
            raw_issue['line'], 
            context_lines=2
        )
        
        issue = Issue(
            type=raw_issue.get('symbol', 'quality-issue'),
            severity=raw_issue['severity'],
            file_path=file_path,
            line_number=raw_issue['line'],
            code_snippet=code_snippet,
            tool_message=raw_issue['message'],
            agent_name=self.name,
            category='code_quality',
            column=raw_issue.get('column', 0),
            rule_id=raw_issue.get('message_id', '')
        )
        
        # Add metadata
        issue.metadata = {
            'message_id': raw_issue.get('message_id', ''),
            'symbol': raw_issue.get('symbol', ''),
            'tool': 'pylint'
        }
        
        return issue
    
    def _enhance_with_llm(self, issue: Issue, context: Optional[ProjectContext]):
        """Enhance issue with LLM-powered explanation and fix"""
        if not self.explanation_engine:
            return
        
        try:
            # Generate explanation
            explanation = self.explanation_engine.explain_issue(
                issue=issue,
                context=context
            )
            if explanation:
                issue.llm_explanation = explanation
            
            # Suggest fix
            fix = self.explanation_engine.suggest_fix(
                issue=issue,
                context=context
            )
            if fix:
                issue.llm_suggested_fix = fix
            
        except Exception as e:
            self.log(f"LLM enhancement failed: {e}", level="WARNING")
