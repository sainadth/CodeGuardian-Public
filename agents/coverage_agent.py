"""
Test Coverage Agent - Test Coverage Analysis
Uses Coverage.py for Python test coverage (requires test execution)
"""

from typing import List, Optional, Dict, Any
from pathlib import Path

from agents.base_agent import BaseAgent
from analyzers.coverage_analyzer import CoverageAnalyzer
from core.issue import Issue
from core.context import ProjectContext


class TestCoverageAgent(BaseAgent):
    """Agent for analyzing test coverage"""
    
    def __init__(self, llm_client=None):
        """
        Initialize Test Coverage Agent
        
        Args:
            llm_client: Optional LLM client (not used currently)
        """
        super().__init__("TestCoverageAgent")
        self.analyzer = CoverageAnalyzer()
    
    def analyze(
        self, 
        file_path: str, 
        context: Optional[ProjectContext] = None
    ) -> Dict[str, Any]:
        """
        Analyze test coverage
        
        Args:
            file_path: Path to file to analyze
            context: Optional project context
            
        Returns:
            Dict with issues and metrics
        """
        file_ext = Path(file_path).suffix.lower()
        
        # Coverage analysis requires test execution - only for Python for now
        if file_ext != '.py':
            return {
                'agent': self.name,
                'issues': [],
                'issue_count': 0,
                'metrics': {'tool': 'None', 'reason': f'Coverage checks for {file_ext} require test execution'}
            }
        
        try:
            # Run Coverage analysis
            raw_issues = self.analyzer.analyze(file_path)
            
            # Convert to Issue objects
            issues = []
            for raw in raw_issues:
                issue = self._create_issue(raw, file_path, context)
                issues.append(issue)
            
            return {
                'agent': self.name,
                'issues': issues,
                'issue_count': len(issues),
                'metrics': {'tool': 'Coverage.py', 'files_scanned': 1}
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
        """Create Issue object from Coverage output"""
        
        issue = Issue(
            type='missing-tests',
            severity=raw_issue['severity'],
            file_path=file_path,
            line_number=raw_issue['line'],
            code_snippet="",
            tool_message=raw_issue['message'],
            agent_name=self.name,
            category='testing',
            column=raw_issue.get('column', 0)
        )
        
        # Add metadata
        issue.metadata = {
            'coverage': raw_issue.get('coverage', 0),
            'tool': 'coverage'
        }
        
        return issue
