"""
GitHub Repository Utilities
Clones and analyzes entire GitHub repositories
"""

import os
import shutil
import subprocess
import tempfile
import stat
from pathlib import Path
from typing import List, Optional
from urllib.parse import urlparse


class GitHubRepoAnalyzer:
    """Utility for cloning and analyzing GitHub repositories"""
    
    def __init__(self, temp_dir: Optional[str] = None):
        """
        Initialize GitHub repo analyzer
        
        Args:
            temp_dir: Optional temporary directory for cloning repos
        """
        self.temp_dir = temp_dir or tempfile.gettempdir()
        self.cloned_repos = []
    
    @staticmethod
    def _handle_remove_readonly(func, path, exc):
        """
        Error handler for Windows read-only files
        """
        os.chmod(path, stat.S_IWRITE)
        func(path)
    
    def clone_repo(self, repo_url: str) -> str:
        """
        Clone a GitHub repository
        
        Args:
            repo_url: GitHub repository URL (https://github.com/user/repo.git)
            
        Returns:
            Path to cloned repository
        """
        # Parse repo URL to get repo name
        parsed = urlparse(repo_url)
        repo_name = Path(parsed.path).stem
        
        # Create clone directory
        clone_path = Path(self.temp_dir) / "codeguardian_repos" / repo_name
        
        # Remove if already exists (handle Windows read-only files)
        if clone_path.exists():
            print(f"Removing existing clone at {clone_path}")
            shutil.rmtree(clone_path, onerror=self._handle_remove_readonly)
        
        clone_path.parent.mkdir(parents=True, exist_ok=True)
        
        print(f"📥 Cloning repository: {repo_url}")
        print(f"   Destination: {clone_path}")
        
        try:
            # Clone the repository
            result = subprocess.run(
                ["git", "clone", "--depth", "1", repo_url, str(clone_path)],
                capture_output=True,
                text=True,
                timeout=300  # 5 minutes timeout
            )
            
            if result.returncode != 0:
                raise RuntimeError(f"Git clone failed: {result.stderr}")
            
            print(f"✅ Repository cloned successfully")
            self.cloned_repos.append(clone_path)
            return str(clone_path)
            
        except subprocess.TimeoutExpired:
            raise RuntimeError("Repository clone timeout (5 minutes)")
        except FileNotFoundError:
            raise RuntimeError(
                "Git is not installed. Please install Git: https://git-scm.com/downloads"
            )
        except Exception as e:
            raise RuntimeError(f"Failed to clone repository: {e}")
    
    def get_source_files(self, repo_path: str, exclude_dirs: Optional[List[str]] = None) -> List[str]:
        """
        Find all source code files in repository (multi-language)
        
        Args:
            repo_path: Path to repository
            exclude_dirs: Directories to exclude (default: common exclusions)
            
        Returns:
            List of source file paths
        """
        if exclude_dirs is None:
            exclude_dirs = [
                '.git', '__pycache__', '.venv', 'venv', 'env',
                'node_modules', '.tox', '.pytest_cache', 'build',
                'dist', '*.egg-info', '.mypy_cache', '.coverage',
                'htmlcov', 'site-packages', 'target', 'bin', 'obj'
            ]
        
        # Supported file extensions for various languages
        source_extensions = {
            # Python
            '.py',
            # JavaScript/TypeScript
            '.js', '.jsx', '.ts', '.tsx', '.mjs', '.cjs',
            # Java
            '.java',
            # C/C++
            '.c', '.cpp', '.cc', '.cxx', '.h', '.hpp',
            # C#
            '.cs',
            # Go
            '.go',
            # Ruby
            '.rb',
            # PHP
            '.php',
            # Rust
            '.rs',
            # Kotlin
            '.kt', '.kts',
            # Swift
            '.swift',
            # Scala
            '.scala',
            # Shell
            '.sh', '.bash',
            # YAML/JSON (config files)
            '.yaml', '.yml', '.json'
        }
        
        source_files = []
        repo_path = Path(repo_path)
        
        print(f"🔍 Scanning for source code files...")
        
        for file_path in repo_path.rglob("*"):
            # Skip directories
            if not file_path.is_file():
                continue
                
            # Check if file extension is supported
            if file_path.suffix.lower() not in source_extensions:
                continue
            
            # Check if file is in excluded directory
            if any(excluded in file_path.parts for excluded in exclude_dirs):
                continue
            
            source_files.append(str(file_path))
        
        # Group by language for reporting
        by_extension = {}
        for f in source_files:
            ext = Path(f).suffix
            by_extension[ext] = by_extension.get(ext, 0) + 1
        
        print(f"   Found {len(source_files)} source files:")
        for ext, count in sorted(by_extension.items(), key=lambda x: x[1], reverse=True):
            print(f"     {ext}: {count} files")
        
        return source_files
    
    def get_python_files(self, repo_path: str, exclude_dirs: Optional[List[str]] = None) -> List[str]:
        """
        Find all Python files in repository (legacy compatibility)
        
        Args:
            repo_path: Path to repository
            exclude_dirs: Directories to exclude
            
        Returns:
            List of Python file paths
        """
        all_files = self.get_source_files(repo_path, exclude_dirs)
        python_files = [f for f in all_files if f.endswith('.py')]
        return python_files
    
    def cleanup(self):
        """Clean up cloned repositories"""
        for repo_path in self.cloned_repos:
            if Path(repo_path).exists():
                try:
                    shutil.rmtree(repo_path, onerror=self._handle_remove_readonly)
                    print(f"🗑️  Cleaned up: {repo_path}")
                except Exception as e:
                    print(f"⚠️  Warning: Could not clean up {repo_path}: {e}")
        
        self.cloned_repos = []
    
    @staticmethod
    def is_valid_github_url(url: str) -> bool:
        """
        Check if URL is a valid GitHub repository URL
        
        Args:
            url: URL to validate
            
        Returns:
            True if valid GitHub URL
        """
        try:
            parsed = urlparse(url)
            return (
                parsed.netloc in ['github.com', 'www.github.com'] and
                len(parsed.path.strip('/').split('/')) >= 2
            )
        except Exception:
            return False
    
    @staticmethod
    def extract_repo_info(url: str) -> dict:
        """
        Extract repository owner and name from GitHub URL
        
        Args:
            url: GitHub repository URL
            
        Returns:
            Dictionary with 'owner' and 'repo' keys
        """
        parsed = urlparse(url)
        parts = parsed.path.strip('/').split('/')
        
        return {
            'owner': parts[0] if len(parts) > 0 else None,
            'repo': parts[1].replace('.git', '') if len(parts) > 1 else None,
            'full_name': f"{parts[0]}/{parts[1].replace('.git', '')}" if len(parts) > 1 else None
        }
