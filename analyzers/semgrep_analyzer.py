"""
Semgrep Static Analysis Wrapper for CodeGuardian
Multi-language security vulnerability detection
"""

import subprocess
import json
import sys
import os
from typing import List, Dict
from pathlib import Path


class SemgrepAnalyzer:
    """Wrapper for Semgrep multi-language security analysis tool"""
    
    def __init__(self):
        """Initialize Semgrep analyzer"""
        self.tool_name = "semgrep"
        self.semgrep_path = self._find_semgrep()
        self._check_installation()
    
    def _find_semgrep(self):
        """Find the semgrep/pysemgrep executable"""
        # Try common locations - pysemgrep.exe is the actual executable
        possible_paths = [
            'pysemgrep',  # If it's in PATH
            'semgrep',  # Fallback to semgrep
            os.path.join(os.path.dirname(sys.executable), 'pysemgrep.exe'),  # Same dir as python
            os.path.join(os.path.dirname(sys.executable), 'Scripts', 'pysemgrep.exe'),  # Scripts dir
            os.path.join(os.path.expanduser('~'), 'AppData', 'Roaming', 'Python', f'Python{sys.version_info.major}{sys.version_info.minor}', 'Scripts', 'pysemgrep.exe'),  # User Scripts
        ]
        
        for path in possible_paths:
            try:
                result = subprocess.run(
                    [path, '--version'],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                if result.returncode == 0:
                    return path
            except (FileNotFoundError, subprocess.TimeoutExpired):
                continue
        
        return 'pysemgrep'  # Fallback to hoping it's in PATH
    
    def _check_installation(self):
        """Check if Semgrep is installed"""
        try:
            result = subprocess.run(
                [self.semgrep_path, '--version'],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode != 0:
                raise RuntimeError("Semgrep not working properly")
        except subprocess.TimeoutExpired:
            raise RuntimeError("Semgrep version check timed out")
        except FileNotFoundError:
            raise RuntimeError(
                "Semgrep is not installed. Install it with: pip install semgrep"
            )
        except Exception as e:
            raise RuntimeError(f"Semgrep check failed: {e}")
    
    def scan(self, file_path: str, timeout: int = 60) -> List[Dict]:
        """
        Scan file for security vulnerabilities using Semgrep
        
        Args:
            file_path: Path to file to analyze (supports Python, JS, TS, Java, etc.)
            timeout: Maximum time to wait for analysis (seconds)
            
        Returns:
            List of issues found
        """
        if not Path(file_path).exists():
            return [{"error": f"File not found: {file_path}"}]
        
        try:
            # Use Semgrep with auto config (pulls security rules from registry)
            result = subprocess.run(
                [
                    self.semgrep_path,
                    '--config=auto',  # Auto-detect language and use security rules
                    '--json',
                    '--quiet',  # Suppress progress output
                    '--no-git-ignore',  # Scan all files
                    file_path
                ],
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            # Parse JSON output
            if result.stdout:
                data = json.loads(result.stdout)
                return self._parse_results(data, file_path)
            else:
                # No output usually means no issues found
                return []
            
        except subprocess.TimeoutExpired:
            return [{"error": f"Semgrep timeout after {timeout}s"}]
        except json.JSONDecodeError as e:
            return [{"error": f"Failed to parse Semgrep output: {e}"}]
        except Exception as e:
            return [{"error": f"Semgrep scan failed: {e}"}]
    
    def _parse_results(self, data: Dict, file_path: str) -> List[Dict]:
        """
        Parse Semgrep JSON output
        
        Args:
            data: Semgrep JSON output
            file_path: Path to analyzed file
            
        Returns:
            Standardized list of issues
        """
        issues = []
        
        # Semgrep results are in data['results']
        for result in data.get('results', []):
            # Map Semgrep severity to CodeGuardian severity
            severity_map = {
                'ERROR': 'HIGH',
                'WARNING': 'MEDIUM',
                'INFO': 'LOW'
            }
            
            semgrep_severity = result.get('extra', {}).get('severity', 'WARNING')
            severity = severity_map.get(semgrep_severity, 'MEDIUM')
            
            # Get CWE if available
            cwe_id = None
            metadata = result.get('extra', {}).get('metadata', {})
            if 'cwe' in metadata:
                cwe_list = metadata['cwe']
                if isinstance(cwe_list, list) and cwe_list:
                    cwe_id = f"CWE-{cwe_list[0]}"
            
            # Extract code snippet
            code_snippet = result.get('extra', {}).get('lines', '')
            
            issue = {
                'type': result.get('check_id', 'UNKNOWN').split('.')[-1].upper().replace('-', '_'),
                'severity': severity,
                'line_number': result.get('start', {}).get('line', 0),
                'code': code_snippet.strip() if code_snippet else '',
                'message': result.get('extra', {}).get('message', 'Security issue detected'),
                'confidence': 'HIGH',  # Semgrep has high confidence in its findings
                'cwe_id': cwe_id,
                'rule_id': result.get('check_id', ''),
                'category': self._categorize_issue(result.get('check_id', ''))
            }
            
            issues.append(issue)
        
        return issues
    
    def _categorize_issue(self, check_id: str) -> str:
        """
        Categorize issue based on Semgrep rule ID
        
        Args:
            check_id: Semgrep rule identifier
            
        Returns:
            Issue category
        """
        check_id_lower = check_id.lower()
        
        if any(word in check_id_lower for word in ['sql', 'injection', 'xss', 'csrf', 'ssrf']):
            return 'injection'
        elif any(word in check_id_lower for word in ['auth', 'session', 'password', 'token']):
            return 'authentication'
        elif any(word in check_id_lower for word in ['crypto', 'encrypt', 'hash', 'random']):
            return 'cryptography'
        elif any(word in check_id_lower for word in ['path', 'traversal', 'file']):
            return 'path_traversal'
        elif any(word in check_id_lower for word in ['command', 'exec', 'shell']):
            return 'command_injection'
        elif any(word in check_id_lower for word in ['dos', 'regex', 'redos']):
            return 'denial_of_service'
        else:
            return 'security'
    
    def get_language_support(self) -> List[str]:
        """
        Get list of supported languages
        
        Returns:
            List of supported language extensions
        """
        return [
            '.py',   # Python
            '.js',   # JavaScript
            '.jsx',  # React
            '.ts',   # TypeScript
            '.tsx',  # TypeScript React
            '.java', # Java
            '.c',    # C
            '.cpp',  # C++
            '.go',   # Go
            '.rb',   # Ruby
            '.php',  # PHP
            '.rs',   # Rust
            '.kt',   # Kotlin
            '.swift',# Swift
            '.scala',# Scala
            '.cs',   # C#
            '.yaml', # YAML
            '.json', # JSON
        ]


def is_supported_by_semgrep(file_path: str) -> bool:
    """
    Check if file is supported by Semgrep
    
    Args:
        file_path: Path to file
        
    Returns:
        True if file extension is supported
    """
    analyzer = SemgrepAnalyzer()
    ext = Path(file_path).suffix.lower()
    return ext in analyzer.get_language_support()
