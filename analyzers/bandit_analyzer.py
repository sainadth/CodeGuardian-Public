"""
Bandit Static Analysis Wrapper for CodeGuardian
Detects security vulnerabilities in Python code
"""

import subprocess
import json
from typing import List, Dict, Optional
from pathlib import Path


class BanditAnalyzer:
    """Wrapper for Bandit security analysis tool"""
    
    def __init__(self):
        """Initialize Bandit analyzer"""
        self.tool_name = "bandit"
        self._check_installation()
    
    def _check_installation(self):
        """Check if Bandit is installed"""
        try:
            # Try importing bandit to check if it's installed
            import bandit
        except ImportError:
            raise RuntimeError(
                "Bandit is not installed. Install it with: pip install bandit"
            )
    
    def scan(self, file_path: str, timeout: int = 30) -> List[Dict]:
        """
        Scan file for security vulnerabilities
        
        Args:
            file_path: Path to Python file to analyze
            timeout: Maximum time to wait for analysis (seconds)
            
        Returns:
            List of issues found
        """
        if not Path(file_path).exists():
            return [{"error": f"File not found: {file_path}"}]
        
        try:
            # Use sys.executable to ensure we use the same Python as this script
            import sys
            result = subprocess.run(
                [sys.executable, '-m', 'bandit', '-f', 'json', file_path],
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            # Bandit returns exit code 1 when it finds issues
            # That's expected, not an error
            data = json.loads(result.stdout)
            return self._parse_results(data, file_path)
            
        except subprocess.TimeoutExpired:
            return [{"error": f"Bandit timeout after {timeout}s"}]
        except json.JSONDecodeError as e:
            return [{"error": f"Failed to parse Bandit output: {e}"}]
        except Exception as e:
            return [{"error": f"Bandit analysis failed: {e}"}]
    
    def _parse_results(self, data: Dict, file_path: str) -> List[Dict]:
        """Parse Bandit JSON output into standardized format"""
        issues = []
        
        for result in data.get('results', []):
            issue = {
                'type': result.get('test_id', 'UNKNOWN'),
                'severity': result.get('issue_severity', 'MEDIUM').upper(),
                'confidence': result.get('issue_confidence', 'MEDIUM').upper(),
                'line_number': result.get('line_number', 0),
                'code': result.get('code', '').strip(),
                'message': result.get('issue_text', ''),
                'file_path': file_path,
                'tool': 'bandit',
            }
            
            # Add CWE ID if available
            cwe = result.get('issue_cwe', {})
            if isinstance(cwe, dict) and 'id' in cwe:
                issue['cwe_id'] = f"CWE-{cwe['id']}"
            
            issues.append(issue)
        
        return issues
    
    def get_metrics(self, file_path: str) -> Dict:
        """Get analysis metrics"""
        results = self.scan(file_path)
        
        severity_counts = {
            'CRITICAL': 0,
            'HIGH': 0,
            'MEDIUM': 0,
            'LOW': 0
        }
        
        for result in results:
            severity = result.get('severity', 'MEDIUM')
            if severity in severity_counts:
                severity_counts[severity] += 1
        
        return {
            'total_issues': len(results),
            'severity_counts': severity_counts,
            'tool': 'bandit'
        }
