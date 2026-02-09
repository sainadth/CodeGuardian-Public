"""
Language Detection and Multi-Language Support Utilities
"""

from pathlib import Path
from typing import Dict, List, Optional


class LanguageDetector:
    """Detect programming language from file extension and provide tool mappings"""
    
    # Language groups and file extensions
    LANGUAGES = {
        'python': {
            'extensions': ['.py', '.pyw', '.pyx'],
            'name': 'Python',
            'tools': {
                'security': ['bandit', 'semgrep'],
                'quality': ['pylint', 'semgrep'],
                'performance': ['radon'],
                'coverage': ['coverage']
            }
        },
        'javascript': {
            'extensions': ['.js', '.mjs', '.cjs'],
            'name': 'JavaScript',
            'tools': {
                'security': ['semgrep', 'eslint'],
                'quality': ['eslint'],
                'performance': ['eslint'],
                'coverage': ['jest', 'nyc']
            }
        },
        'typescript': {
            'extensions': ['.ts', '.tsx'],
            'name': 'TypeScript',
            'tools': {
                'security': ['semgrep', 'eslint'],
                'quality': ['eslint'],
                'performance': ['eslint'],
                'coverage': ['jest', 'nyc']
            }
        },
        'jsx': {
            'extensions': ['.jsx'],
            'name': 'React/JSX',
            'tools': {
                'security': ['semgrep', 'eslint'],
                'quality': ['eslint'],
                'performance': ['eslint'],
                'coverage': ['jest']
            }
        },
        'java': {
            'extensions': ['.java'],
            'name': 'Java',
            'tools': {
                'security': ['semgrep'],
                'quality': ['semgrep'],
                'performance': ['semgrep'],
                'coverage': ['jacoco']
            }
        },
        'go': {
            'extensions': ['.go'],
            'name': 'Go',
            'tools': {
                'security': ['semgrep', 'gosec'],
                'quality': ['semgrep'],
                'performance': ['semgrep'],
                'coverage': ['go-test']
            }
        },
        'rust': {
            'extensions': ['.rs'],
            'name': 'Rust',
            'tools': {
                'security': ['semgrep'],
                'quality': ['clippy'],
                'performance': ['clippy'],
                'coverage': ['tarpaulin']
            }
        },
        'cpp': {
            'extensions': ['.cpp', '.cc', '.cxx', '.c++', '.hpp', '.h', '.hxx'],
            'name': 'C++',
            'tools': {
                'security': ['semgrep'],
                'quality': ['cppcheck'],
                'performance': ['cppcheck'],
                'coverage': ['gcov']
            }
        },
        'c': {
            'extensions': ['.c', '.h'],
            'name': 'C',
            'tools': {
                'security': ['semgrep'],
                'quality': ['cppcheck'],
                'performance': ['cppcheck'],
                'coverage': ['gcov']
            }
        },
        'ruby': {
            'extensions': ['.rb'],
            'name': 'Ruby',
            'tools': {
                'security': ['semgrep', 'brakeman'],
                'quality': ['rubocop'],
                'performance': ['semgrep'],
                'coverage': ['simplecov']
            }
        },
        'php': {
            'extensions': ['.php'],
            'name': 'PHP',
            'tools': {
                'security': ['semgrep'],
                'quality': ['phpcs'],
                'performance': ['semgrep'],
                'coverage': ['phpunit']
            }
        },
        'csharp': {
            'extensions': ['.cs'],
            'name': 'C#',
            'tools': {
                'security': ['semgrep'],
                'quality': ['semgrep'],
                'performance': ['semgrep'],
                'coverage': ['coverlet']
            }
        },
        'kotlin': {
            'extensions': ['.kt', '.kts'],
            'name': 'Kotlin',
            'tools': {
                'security': ['semgrep'],
                'quality': ['ktlint'],
                'performance': ['semgrep'],
                'coverage': ['jacoco']
            }
        },
        'swift': {
            'extensions': ['.swift'],
            'name': 'Swift',
            'tools': {
                'security': ['semgrep'],
                'quality': ['swiftlint'],
                'performance': ['semgrep'],
                'coverage': ['xcov']
            }
        },
        'scala': {
            'extensions': ['.scala'],
            'name': 'Scala',
            'tools': {
                'security': ['semgrep'],
                'quality': ['scalastyle'],
                'performance': ['semgrep'],
                'coverage': ['scoverage']
            }
        },
        'shell': {
            'extensions': ['.sh', '.bash'],
            'name': 'Shell',
            'tools': {
                'security': ['semgrep'],
                'quality': ['shellcheck'],
                'performance': [],
                'coverage': []
            }
        }
    }
    
    @classmethod
    def detect(cls, file_path: str) -> Optional[str]:
        """
        Detect language from file extension
        
        Args:
            file_path: Path to file
            
        Returns:
            Language identifier (e.g., 'python', 'javascript') or None
        """
        ext = Path(file_path).suffix.lower()
        
        for lang_id, lang_info in cls.LANGUAGES.items():
            if ext in lang_info['extensions']:
                return lang_id
        
        return None
    
    @classmethod
    def get_language_info(cls, file_path: str) -> Optional[Dict]:
        """
        Get language information for a file
        
        Args:
            file_path: Path to file
            
        Returns:
            Dictionary with language info or None
        """
        lang_id = cls.detect(file_path)
        if lang_id:
            info = cls.LANGUAGES[lang_id].copy()
            info['id'] = lang_id
            return info
        return None
    
    @classmethod
    def get_tools_for_category(cls, file_path: str, category: str) -> List[str]:
        """
        Get available tools for a specific category and file type
        
        Args:
            file_path: Path to file
            category: Category ('security', 'quality', 'performance', 'coverage')
            
        Returns:
            List of tool names
        """
        lang_info = cls.get_language_info(file_path)
        if lang_info and category in lang_info['tools']:
            return lang_info['tools'][category]
        return []
    
    @classmethod
    def is_supported(cls, file_path: str) -> bool:
        """
        Check if file type is supported
        
        Args:
            file_path: Path to file
            
        Returns:
            True if supported, False otherwise
        """
        # Exclude non-code files
        excluded_extensions = ['.json', '.md', '.txt', '.xml', '.yaml', '.yml', '.toml', '.ini', '.cfg']
        ext = Path(file_path).suffix.lower()
        if ext in excluded_extensions:
            return False
        return cls.detect(file_path) is not None
    
    @classmethod
    def get_all_supported_extensions(cls) -> List[str]:
        """
        Get list of all supported file extensions
        
        Returns:
            List of file extensions
        """
        extensions = []
        for lang_info in cls.LANGUAGES.values():
            extensions.extend(lang_info['extensions'])
        return sorted(set(extensions))
    
    @classmethod
    def get_language_stats(cls, file_paths: List[str]) -> Dict[str, int]:
        """
        Get statistics about languages in a list of files
        
        Args:
            file_paths: List of file paths
            
        Returns:
            Dictionary mapping language names to file counts
        """
        stats = {}
        for file_path in file_paths:
            lang_info = cls.get_language_info(file_path)
            if lang_info:
                lang_name = lang_info['name']
                stats[lang_name] = stats.get(lang_name, 0) + 1
        return stats
