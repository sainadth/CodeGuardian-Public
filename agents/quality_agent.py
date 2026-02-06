"""
Quality Agent - Multi-Language Code Quality & Style Analysis
Supports Python, JavaScript, TypeScript, Java, Go, Rust, C/C++, and more
Uses Pylint for Python, ESLint for JS/TS, and Semgrep for all languages
"""

from typing import List, Optional, Dict, Any
from pathlib import Path

from agents.base_agent import BaseAgent
from analyzers.pylint_analyzer import PylintAnalyzer
from analyzers.eslint_analyzer import ESLintAnalyzer
from analyzers.semgrep_analyzer import SemgrepAnalyzer
from core.issue import Issue
from core.context import ProjectContext
from llm.explanation_engine import ExplanationEngine
from utils.language_detector import LanguageDetector


class QualityAgent(BaseAgent):
    """
    Multi-Language Code Quality Analysis Agent
    
    Supported Languages:
    - Python (.py) - Pylint
    - JavaScript/TypeScript (.js, .jsx, .ts, .tsx) - ESLint
    - Java (.java) - Semgrep
    - Go (.go) - Semgrep
    - Rust (.rs) - Semgrep
    - C/C++ (.c, .cpp, .h) - Semgrep
    - Ruby (.rb) - Semgrep
    - PHP (.php) - Semgrep
    - All other supported languages - Semgrep
    """
    
    def __init__(self, llm_client=None):
        """
        Initialize Quality Agent
        
        Args:
            llm_client: Optional LLM client for enhanced explanations
        """
        super().__init__("QualityAgent")
        
        # Language-specific analyzers
        self.pylint_analyzer = PylintAnalyzer()  # Python
        
        try:
            self.eslint_analyzer = ESLintAnalyzer()  # JavaScript/TypeScript
            self.has_eslint = True
        except Exception:
            self.eslint_analyzer = None
            self.has_eslint = False
        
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
        Analyze code quality (Multi-language support)
        
        Supports: Python, JavaScript, TypeScript, Java, Go, Rust, C/C++, Ruby, PHP, and more
        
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
                'metrics': {
                    'tool': 'None', 
                    'reason': f'Unsupported file type: {file_ext}'
                }
            }
        
        lang_info = LanguageDetector.get_language_info(file_path)
        file_ext = Path(file_path).suffix.lower()
        
        try:
            # Choose appropriate tool based on file type
            if file_ext == '.py':
                # Use Pylint for Python
                raw_issues = self.pylint_analyzer.analyze(file_path)
                tool_used = 'Pylint'
            elif file_ext in ['.js', '.jsx', '.ts', '.tsx', '.mjs', '.cjs'] and self.has_eslint:
                # Use ESLint for JavaScript/TypeScript
                raw_issues = self.eslint_analyzer.analyze(file_path)
                tool_used = f'ESLint ({lang_info["name"]})'
            elif self.has_semgrep:
                # Use Semgrep for other languages
                # Note: Semgrep has quality rules, but fewer than security rules
                raw_issues = self.semgrep.scan(file_path)
                tool_used = f'Semgrep ({lang_info["name"]})'
            else:
                return {
                    'agent': self.name,
                    'issues': [],
                    'issue_count': 0,
                    'metrics': {
                        'tool': 'None', 
                        'reason': 'No quality analyzer available. Install ESLint (npm) or Semgrep (pip)'
                    }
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
            explanation = self.explanation_engine.explain_issue(issue)
            if explanation:
                issue.llm_explanation = explanation
                # Also set as main explanation
                issue.explanation = explanation
            
            # Suggest fix
            fix = self.explanation_engine.suggest_fix(issue)
            if fix:
                issue.llm_suggested_fix = fix
                # Also set as main fix_suggestion
                issue.fix_suggestion = fix
            
        except Exception as e:
            self.log(f"LLM enhancement failed: {e}", level="WARNING")
