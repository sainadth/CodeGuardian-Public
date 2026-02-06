"""
Performance Agent - Multi-Language Code Complexity & Maintainability Analysis
Supports Python, JavaScript, TypeScript, Java, Go, Rust, C/C++, and more
Uses Radon for Python complexity, Semgrep for multi-language complexity patterns
"""

from typing import List, Optional, Dict, Any
from pathlib import Path

from agents.base_agent import BaseAgent
from analyzers.radon_analyzer import RadonAnalyzer
from analyzers.semgrep_analyzer import SemgrepAnalyzer
from core.issue import Issue
from core.context import ProjectContext
from llm.explanation_engine import ExplanationEngine
from utils.language_detector import LanguageDetector


class PerformanceAgent(BaseAgent):
    """
    Multi-Language Performance & Complexity Analysis Agent
    
    Supported Languages:
    - Python (.py) - Radon (cyclomatic complexity, maintainability index)
    - JavaScript/TypeScript - Semgrep (complexity patterns)
    - Java, Go, Rust, C/C++, Ruby, PHP - Semgrep (complexity patterns)
    - All other supported languages - Semgrep
    """
    
    def __init__(self, llm_client=None):
        """
        Initialize Performance Agent
        
        Args:
            llm_client: Optional LLM client for enhanced explanations
        """
        super().__init__("PerformanceAgent")
        self.radon_analyzer = RadonAnalyzer()  # Python complexity
        
        # Semgrep for multi-language complexity detection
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
        Analyze code complexity and maintainability (Multi-language support)
        
        Supports: Python, JavaScript, TypeScript, Java, Go, Rust, C/C++, and more
        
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
        
        try:
            # Choose appropriate tool based on file type
            if file_ext == '.py':
                # Use Radon for Python (best complexity analysis)
                raw_issues = self.radon_analyzer.analyze(file_path)
                tool_used = 'Radon'
            elif self.has_semgrep:
                # Use Semgrep for complexity patterns in other languages
                # Note: Semgrep can detect high complexity patterns but not as detailed as Radon
                raw_issues = self.semgrep.scan(file_path)
                tool_used = f'Semgrep ({lang_info["name"]})'
            else:
                return {
                    'agent': self.name,
                    'issues': [],
                    'issue_count': 0,
                    'metrics': {'tool': 'None', 'reason': 'No performance analyzer available'}
                }
            
            # Convert to Issue objects
            issues = []
            for raw in raw_issues:
                issue = self._create_issue(raw, file_path, context)
                
                # Enhance with LLM for HIGH issues
                if self.explanation_engine and issue.severity in ['HIGH', 'CRITICAL']:
                    self._enhance_with_llm(issue, context)
                
                issues.append(issue)
            
            return {
                'agent': self.name,
                'issues': issues,
                'issue_count': len(issues),
                'metrics': {'tool': 'Radon', 'files_scanned': 1}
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
        """Create Issue object from Radon output"""
        
        # Read code context
        code_snippet = self._get_code_snippet(
            file_path, 
            raw_issue['line'], 
            context_lines=3
        )
        
        issue = Issue(
            type='complexity',
            severity=raw_issue['severity'],
            file_path=file_path,
            line_number=raw_issue['line'],
            code_snippet=code_snippet,
            tool_message=raw_issue['message'],
            agent_name=self.name,
            category='performance',
            column=raw_issue.get('column', 0)
        )
        
        # Add metadata
        issue.metadata = {
            'complexity': raw_issue.get('complexity'),
            'rank': raw_issue.get('rank'),
            'function': raw_issue.get('function'),
            'mi_score': raw_issue.get('mi_score'),
            'tool': 'radon'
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
