"""
ESLint Analyzer for JavaScript/TypeScript Code Quality
Supports .js, .jsx, .ts, .tsx files
"""

import subprocess
import json
from typing import List, Dict
from pathlib import Path


class ESLintAnalyzer:
    """Wrapper for ESLint code quality analysis tool"""
    
    def __init__(self):
        """Initialize ESLint analyzer"""
        self.tool_name = "eslint"
        self._check_installation()
    
    def _check_installation(self):
        """Check if ESLint is installed"""
        try:
            result = subprocess.run(
                ['npx', 'eslint', '--version'],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode != 0 and 'command not found' not in result.stderr.lower():
                # ESLint might not be installed locally, but npx can download it
                pass
        except FileNotFoundError:
            raise RuntimeError(
                "Node.js/npm is not installed. Install from: https://nodejs.org/"
            )
        except Exception as e:
            # Don't fail - npx will handle installation on first run
            pass
    
    def analyze(self, file_path: str, timeout: int = 60) -> List[Dict]:
        """
        Analyze JavaScript/TypeScript file for quality issues
        
        Args:
            file_path: Path to file to analyze
            timeout: Maximum time to wait for analysis (seconds)
            
        Returns:
            List of issues found
        """
        if not Path(file_path).exists():
            return [{"error": f"File not found: {file_path}"}]
        
        file_ext = Path(file_path).suffix.lower()
        if file_ext not in ['.js', '.jsx', '.ts', '.tsx', '.mjs', '.cjs']:
            return [{"error": f"Unsupported file type for ESLint: {file_ext}"}]
        
        try:
            # Run ESLint with JSON output
            result = subprocess.run(
                [
                    'npx',
                    'eslint',
                    '--format=json',
                    '--no-eslintrc',  # Don't use local config
                    '--config', self._get_default_config(),
                    file_path
                ],
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            # ESLint returns exit code 1 if issues found, which is expected
            if result.stdout:
                try:
                    eslint_output = json.loads(result.stdout)
                    return self._parse_results(eslint_output)
                except json.JSONDecodeError:
                    return [{"error": "Failed to parse ESLint output"}]
            
            return []
            
        except subprocess.TimeoutExpired:
            return [{"error": f"ESLint analysis timed out after {timeout} seconds"}]
        except FileNotFoundError:
            return [{"error": "Node.js/npm not found. Please install Node.js."}]
        except Exception as e:
            return [{"error": f"ESLint analysis failed: {str(e)}"}]
    
    def _get_default_config(self) -> str:
        """Get default ESLint configuration as JSON string"""
        config = {
            "env": {
                "browser": True,
                "es2021": True,
                "node": True
            },
            "extends": "eslint:recommended",
            "parserOptions": {
                "ecmaVersion": 12,
                "sourceType": "module"
            },
            "rules": {
                "no-unused-vars": "warn",
                "no-console": "warn",
                "no-debugger": "error",
                "no-eval": "error",
                "no-implied-eval": "error",
                "no-new-func": "error",
                "complexity": ["warn", 10],
                "max-depth": ["warn", 4],
                "max-lines-per-function": ["warn", 50]
            }
        }
        
        # Write config to temp file
        import tempfile
        fd, config_path = tempfile.mkstemp(suffix='.json', text=True)
        with open(config_path, 'w') as f:
            json.dump(config, f)
        
        return config_path
    
    def _parse_results(self, eslint_output: List[Dict]) -> List[Dict]:
        """
        Parse ESLint JSON output into standardized format
        
        Args:
            eslint_output: Raw ESLint JSON output
            
        Returns:
            List of standardized issue dictionaries
        """
        issues = []
        
        for file_result in eslint_output:
            file_path = file_result.get('filePath', 'unknown')
            messages = file_result.get('messages', [])
            
            for msg in messages:
                severity = self._map_severity(msg.get('severity', 1))
                
                issue = {
                    'file': file_path,
                    'line': msg.get('line', 0),
                    'column': msg.get('column', 0),
                    'severity': severity,
                    'message': msg.get('message', 'No message'),
                    'rule_id': msg.get('ruleId', 'unknown'),
                    'tool': 'ESLint',
                    'category': 'quality'
                }
                
                issues.append(issue)
        
        return issues
    
    def _map_severity(self, eslint_severity: int) -> str:
        """
        Map ESLint severity to CodeGuardian severity levels
        
        Args:
            eslint_severity: ESLint severity (1=warning, 2=error)
            
        Returns:
            CodeGuardian severity level
        """
        # ESLint: 1 = warning, 2 = error
        if eslint_severity == 2:
            return 'HIGH'
        elif eslint_severity == 1:
            return 'MEDIUM'
        return 'LOW'
