"""
Radon Analyzer for Code Complexity and Maintainability
Measures cyclomatic complexity, maintainability index, and raw metrics
"""

import sys
import subprocess
import json
from typing import List, Dict, Any
from pathlib import Path


class RadonAnalyzer:
    """Wrapper for Radon complexity analysis tool"""
    
    def __init__(self):
        """Initialize Radon analyzer"""
        self.name = "Radon"
    
    def analyze(self, file_path: str) -> List[Dict[str, Any]]:
        """
        Run Radon complexity analysis on a Python file
        
        Args:
            file_path: Path to Python file to analyze
            
        Returns:
            List of complexity issues
        """
        if not Path(file_path).exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        issues = []
        
        # Analyze cyclomatic complexity
        issues.extend(self._analyze_complexity(file_path))
        
        # Analyze maintainability index
        issues.extend(self._analyze_maintainability(file_path))
        
        return issues
    
    def _analyze_complexity(self, file_path: str) -> List[Dict[str, Any]]:
        """
        Analyze cyclomatic complexity
        
        Complexity levels:
        A: 1-5 (simple)
        B: 6-10 (moderate)
        C: 11-20 (complex)
        D: 21-50 (very complex)
        F: 50+ (extremely complex)
        """
        try:
            result = subprocess.run(
                [sys.executable, "-m", "radon", "cc", file_path, "-j"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode != 0 or not result.stdout:
                return []
            
            data = json.loads(result.stdout)
            issues = []
            
            for file, functions in data.items():
                for func in functions:
                    complexity = func.get('complexity', 0)
                    rank = func.get('rank', 'A')
                    
                    # Report issues for C, D, F complexity
                    if rank in ['C', 'D', 'F']:
                        severity_map = {
                            'C': 'LOW',
                            'D': 'MEDIUM',
                            'F': 'HIGH'
                        }
                        
                        issues.append({
                            'file': file_path,
                            'line': func.get('lineno', 0),
                            'column': func.get('col_offset', 0),
                            'severity': severity_map.get(rank, 'LOW'),
                            'message': f"High cyclomatic complexity ({complexity}) in function '{func.get('name', 'unknown')}'",
                            'complexity': complexity,
                            'rank': rank,
                            'function': func.get('name', 'unknown'),
                            'category': 'performance',
                            'tool': 'radon'
                        })
            
            return issues
            
        except Exception as e:
            print(f"Warning: Radon complexity analysis failed: {e}")
            return []
    
    def _analyze_maintainability(self, file_path: str) -> List[Dict[str, Any]]:
        """
        Analyze maintainability index
        
        MI Score:
        100-20: Highly maintainable
        19-10: Moderately maintainable
        9-0: Difficult to maintain
        """
        try:
            result = subprocess.run(
                [sys.executable, "-m", "radon", "mi", file_path, "-j"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode != 0 or not result.stdout:
                return []
            
            data = json.loads(result.stdout)
            issues = []
            
            for file, mi_data in data.items():
                mi_score = mi_data.get('mi', 100)
                rank = mi_data.get('rank', 'A')
                
                # Report issues for low maintainability
                if mi_score < 20:
                    severity = 'HIGH' if mi_score < 10 else 'MEDIUM'
                    
                    issues.append({
                        'file': file_path,
                        'line': 1,
                        'column': 0,
                        'severity': severity,
                        'message': f"Low maintainability index ({mi_score:.1f}/100) - Code is difficult to maintain",
                        'mi_score': mi_score,
                        'rank': rank,
                        'category': 'performance',
                        'tool': 'radon'
                    })
            
            return issues
            
        except Exception as e:
            print(f"Warning: Radon maintainability analysis failed: {e}")
            return []
