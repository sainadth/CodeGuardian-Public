"""
Pylint Analyzer for Code Quality
Detects code smells, style violations, and maintainability issues
"""

import sys
import json
import subprocess
from typing import List, Dict, Any
from pathlib import Path


class PylintAnalyzer:
    """Wrapper for Pylint static analysis tool"""
    
    def __init__(self):
        """Initialize Pylint analyzer"""
        self.name = "Pylint"
        self.version = self._get_version()
    
    def _get_version(self) -> str:
        """Get Pylint version"""
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pylint", "--version"],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode == 0:
                # Extract version from output
                for line in result.stdout.split('\n'):
                    if 'pylint' in line.lower():
                        return line.strip()
            return "unknown"
        except Exception:
            return "unknown"
    
    def analyze(self, file_path: str) -> List[Dict[str, Any]]:
        """
        Run Pylint analysis on a Python file
        
        Args:
            file_path: Path to Python file to analyze
            
        Returns:
            List of issues found by Pylint
        """
        if not Path(file_path).exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        try:
            # Run pylint with JSON output
            result = subprocess.run(
                [
                    sys.executable, "-m", "pylint",
                    file_path,
                    "--output-format=json",
                    "--disable=C0114,C0115,C0116",  # Disable docstring warnings for demo
                    "--max-line-length=100"
                ],
                capture_output=True,
                text=True,
                timeout=60
            )
            
            # Pylint returns non-zero for issues found, which is normal
            if result.stdout:
                issues = json.loads(result.stdout)
                return self._parse_issues(issues)
            
            return []
            
        except subprocess.TimeoutExpired:
            raise RuntimeError(f"Pylint analysis timeout for {file_path}")
        except json.JSONDecodeError as e:
            raise RuntimeError(f"Failed to parse Pylint output: {e}")
        except Exception as e:
            raise RuntimeError(f"Pylint analysis failed: {e}")
    
    def _parse_issues(self, raw_issues: List[Dict]) -> List[Dict[str, Any]]:
        """
        Parse Pylint JSON output into standardized format
        
        Args:
            raw_issues: Raw Pylint JSON output
            
        Returns:
            Standardized issue list
        """
        parsed = []
        
        for issue in raw_issues:
            # Map Pylint severity to our severity levels
            severity_map = {
                'fatal': 'CRITICAL',
                'error': 'HIGH',
                'warning': 'MEDIUM',
                'convention': 'LOW',
                'refactor': 'LOW',
                'info': 'INFO'
            }
            
            parsed.append({
                'file': issue.get('path', ''),
                'line': issue.get('line', 0),
                'column': issue.get('column', 0),
                'severity': severity_map.get(issue.get('type', '').lower(), 'INFO'),
                'message': issue.get('message', ''),
                'message_id': issue.get('message-id', ''),
                'symbol': issue.get('symbol', ''),
                'category': 'code_quality',
                'tool': 'pylint'
            })
        
        return parsed
