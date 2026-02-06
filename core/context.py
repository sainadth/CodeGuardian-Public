"""
Project Context Detection for CodeGuardian
Analyzes project to determine type, criticality, and other context
"""

import os
from pathlib import Path
from typing import Dict, Optional
from dataclasses import dataclass


@dataclass
class ProjectContext:
    """Represents the context of a project for analysis"""
    
    project_path: str = "."
    project_type: str = "web_application"  # medical_device, financial, etc.
    criticality: str = "medium"            # low, medium, high, critical
    is_public: bool = False
    data_sensitivity: str = "medium"       # low, medium, high
    
    # Additional metadata
    languages: list = None  # Multiple languages in project
    primary_language: str = "python"
    framework: Optional[str] = None
    
    def __post_init__(self):
        """Initialize after dataclass creation"""
        if self.languages is None:
            self.languages = []
    
    def __init__(self, project_path: str = "."):
        """Initialize project context from project path"""
        self.project_path = project_path
        self.project_type = "web_application"
        self.criticality = "medium"
        self.is_public = False
        self.data_sensitivity = "medium"
        self.languages = []
        self.primary_language = "unknown"
        self.framework = None
        
        # Auto-detect context
        self._detect_context()
    
    def _detect_context(self):
        """Detect project context from project directory"""
        path = Path(self.project_path)
        
        if not path.exists():
            return
        
        # Detect languages from file extensions
        self._detect_languages(path)
        
        # Detect framework
        self.framework = self._detect_framework(path)
        
        # Detect project type
        self.project_type = self._detect_project_type(path)
        
        # Check if public-facing
        self._detect_public_facing(path)
    
    def _detect_languages(self, project_root: Path):
        """Detect programming languages used in project"""
        extension_to_language = {
            '.py': 'python',
            '.js': 'javascript',
            '.jsx': 'javascript',
            '.ts': 'typescript',
            '.tsx': 'typescript',
            '.java': 'java',
            '.c': 'c',
            '.cpp': 'cpp',
            '.cc': 'cpp',
            '.cs': 'csharp',
            '.go': 'go',
            '.rb': 'ruby',
            '.php': 'php',
            '.rs': 'rust',
            '.kt': 'kotlin',
            '.swift': 'swift',
            '.scala': 'scala',
        }
        
        language_counts = {}
        
        # Count files by language
        for ext, lang in extension_to_language.items():
            files = list(project_root.rglob(f"*{ext}"))
            if files:
                language_counts[lang] = len(files)
        
        # Sort by file count
        if language_counts:
            self.languages = list(language_counts.keys())
            self.primary_language = max(language_counts.items(), key=lambda x: x[1])[0]
        else:
            self.primary_language = "unknown"
    
    def _detect_public_facing(self, project_root: Path):
        """Detect if project is public-facing"""
        # Check for web frameworks and API patterns
        indicators = ['api', 'route', 'endpoint', 'server', 'app']
        
        for py_file in list(project_root.rglob("*.py"))[:10]:  # Check first 10 files
            try:
                content = py_file.read_text().lower()
                if any(ind in content for ind in indicators):
                    self.is_public = True
                    break
            except:
                continue
    
    @classmethod
    def detect(cls, file_path: str) -> 'ProjectContext':
        """Detect project context from file path (legacy compatibility)"""
        # Find project root and create context
        path = Path(file_path)
        project_root = cls._find_project_root(path) or path.parent
        return cls(str(project_root))
    
    @staticmethod
    def _find_project_root(path: Path) -> Optional[Path]:
        """Find project root by looking for common markers"""
        current = path.parent if path.is_file() else path
        
        # Look for common project markers
        markers = [
            'setup.py', 'pyproject.toml', 'package.json', 
            'Cargo.toml', 'CMakeLists.txt', '.git'
        ]
        
        while current != current.parent:
            if any((current / marker).exists() for marker in markers):
                return current
            current = current.parent
        
        return None
    
    @staticmethod
    def _detect_framework(project_root: Path) -> Optional[str]:
        """Detect framework from project files"""
        
        # Python frameworks
        if (project_root / 'manage.py').exists():
            return 'django'
        
        # Check requirements.txt or pyproject.toml
        req_file = project_root / 'requirements.txt'
        if req_file.exists():
            content = req_file.read_text().lower()
            if 'flask' in content:
                return 'flask'
            elif 'fastapi' in content:
                return 'fastapi'
            elif 'django' in content:
                return 'django'
        
        # JavaScript frameworks
        package_json = project_root / 'package.json'
        if package_json.exists():
            try:
                import json
                data = json.loads(package_json.read_text())
                deps = {**data.get('dependencies', {}), 
                       **data.get('devDependencies', {})}
                
                if 'react' in deps:
                    return 'react'
                elif 'vue' in deps:
                    return 'vue'
                elif 'express' in deps:
                    return 'express'
            except:
                pass
        
        return None
    
    @staticmethod
    def _detect_project_type(project_root: Path) -> str:
        """Detect project type from clues in project"""
        
        # Check for medical/healthcare keywords
        for file in project_root.rglob('*.py'):
            if file.name.startswith('.'):
                continue
            try:
                content = file.read_text().lower()
                if any(kw in content for kw in ['hipaa', 'patient', 'medical_device']):
                    return 'medical_device'
                if any(kw in content for kw in ['payment', 'transaction', 'financial']):
                    return 'financial'
            except:
                continue
        
        return 'web_application'
    
    @staticmethod
    def _read_file_safe(file_path: str) -> Optional[str]:
        """Safely read file content"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except:
            return None
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'project_path': self.project_path,
            'project_type': self.project_type,
            'criticality': self.criticality,
            'is_public': self.is_public,
            'data_sensitivity': self.data_sensitivity,
            'primary_language': self.primary_language,
            'languages': self.languages,
            'framework': self.framework,
        }
