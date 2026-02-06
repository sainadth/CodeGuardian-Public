"""
Base Agent class for CodeGuardian
All specialist agents inherit from this
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any
from pathlib import Path
from core.issue import Issue


class BaseAgent(ABC):
    """Abstract base class for all specialist agents"""
    
    def __init__(self, name: str):
        """
        Initialize agent
        
        Args:
            name: Name of the agent (e.g., "SecurityAgent")
        """
        self.name = name
        self.issues: List[Issue] = []
    
    def log(self, message: str, level: str = "INFO"):
        """
        Simple logging method
        
        Args:
            message: Message to log
            level: Log level (INFO, WARNING, ERROR)
        """
        # Simple print for now - can be enhanced with proper logging later
        if level == "ERROR":
            print(f"❌ {self.name}: {message}")
        elif level == "WARNING":
            print(f"⚠️  {self.name}: {message}")
        # Suppress INFO logs by default for cleaner output
    
    def _get_code_snippet(self, file_path: str, line_number: int, context_lines: int = 2) -> str:
        """
        Extract code snippet around a specific line
        
        Args:
            file_path: Path to file
            line_number: Line number (1-indexed)
            context_lines: Number of lines before/after to include
            
        Returns:
            Code snippet with line numbers
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            start = max(0, line_number - context_lines - 1)
            end = min(len(lines), line_number + context_lines)
            
            snippet_lines = []
            for i in range(start, end):
                line_num = i + 1
                line = lines[i].rstrip()
                snippet_lines.append(f"{line_num:4d} {line}")
            
            return '\n'.join(snippet_lines)
        except Exception as e:
            return f"[Could not read code: {e}]"
    
    @abstractmethod
    def analyze(self, file_path: str, context: Any = None) -> Any:
        """
        Analyze code file
        
        Args:
            file_path: Path to file to analyze
            context: Project context
            
        Returns:
            Analysis results (format depends on agent)
        """
        pass
    
    def get_issues(self) -> List[Issue]:
        """Get all issues found by this agent"""
        return self.issues
    
    def get_critical_issues(self) -> List[Issue]:
        """Get only critical severity issues"""
        return [i for i in self.issues if i.severity == 'CRITICAL']
    
    def get_high_issues(self) -> List[Issue]:
        """Get high severity issues"""
        return [i for i in self.issues if i.severity == 'HIGH']
    
    def clear_issues(self):
        """Clear all stored issues"""
        self.issues = []
    
    def __repr__(self) -> str:
        return f"<{self.name} issues={len(self.issues)}>"
