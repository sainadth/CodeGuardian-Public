"""
Test Coverage Agent - Multi-Language Test Coverage Analysis
Supports Python, JavaScript, TypeScript, Java, Go, and more
Note: Coverage analysis requires test execution and language-specific test runners
"""

from typing import List, Optional, Dict, Any
from pathlib import Path

from agents.base_agent import BaseAgent
from analyzers.coverage_analyzer import CoverageAnalyzer
from core.issue import Issue
from core.context import ProjectContext
from utils.language_detector import LanguageDetector


class TestCoverageAgent(BaseAgent):
    """
    Multi-Language Test Coverage Analysis Agent
    
    Supported Languages:
    - Python (.py) - Coverage.py (requires pytest/unittest)
    - JavaScript/TypeScript (.js, .ts) - Jest/NYC (future implementation)
    - Java (.java) - JaCoCo (future implementation)
    - Go (.go) - go test -cover (future implementation)
    - Other languages - Basic static analysis
    
    Note: Full coverage analysis requires test execution.
    Currently provides static analysis detecting missing tests.
    """
    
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
        Analyze test coverage (Multi-language support)
        
        Supports: Python (full coverage), other languages (static analysis)
        
        Args:
            file_path: Path to file to analyze
            context: Optional project context
            
        Returns:
            Dict with issues and metrics
        """
        # Check if file type is supported
        if not LanguageDetector.is_supported(file_path):
            file_ext = Path(file_path).suffix.lower()
            return {
                'agent': self.name,
                'issues': [],
                'issue_count': 0,
                'metrics': {'tool': 'None', 'reason': f'Unsupported file type: {file_ext}'}
            }
        
        lang_info = LanguageDetector.get_language_info(file_path)
        file_ext = Path(file_path).suffix.lower()
        
        # Coverage analysis is primarily for Python with Coverage.py
        # For other languages, provide informational message
        if file_ext != '.py':
            return {
                'agent': self.name,
                'issues': [],
                'issue_count': 0,
                'metrics': {
                    'tool': 'None', 
                    'language': lang_info['name'],
                    'reason': f'Coverage analysis for {lang_info["name"]} requires language-specific test runners and is not yet implemented. Supported: Python (Coverage.py)'
                }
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
