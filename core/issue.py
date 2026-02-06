"""
Base Issue class for CodeGuardian
Represents a code issue found by any agent
"""

from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any


@dataclass
class Issue:
    """Represents a code issue found by an agent"""
    
    # TIER 1: Static tool detection (Required)
    type: str                           # "SQL_INJECTION", "PEP8_VIOLATION"
    severity: str                       # "CRITICAL", "HIGH", "MEDIUM", "LOW"
    file_path: str
    line_number: int
    code_snippet: str
    tool_message: str                   # Raw message from Bandit/Pylint
    agent_name: str                     # Which agent found this
    category: str = "general"           # "security", "code_quality", "performance", "testing"
    
    # Additional detection metadata
    confidence: Optional[str] = None    # "HIGH", "MEDIUM", "LOW"
    cwe_id: Optional[str] = None        # Common Weakness Enumeration ID
    rule_id: Optional[str] = None       # Tool-specific rule ID
    column: Optional[int] = None        # Column number (optional)
    
    # TIER 2: LLM enhancement (Optional)
    explanation: Optional[str] = None
    fix_suggestion: Optional[str] = None
    learning_resources: Optional[List[str]] = field(default_factory=list)
    contextual_severity: Optional[str] = None
    
    # TIER 3: Orchestrator decision (Optional)
    final_priority: Optional[int] = None
    orchestrator_notes: Optional[str] = None
    debate_summary: Optional[str] = None
    
    @property
    def title(self) -> str:
        """Generate a human-readable title for the issue"""
        # Clean up the type for display
        return self.type.replace('_', ' ').title()
    
    @property
    def description(self) -> str:
        """Get issue description (explanation or tool message)"""
        return self.explanation or self.tool_message
    
    @property
    def recommendation(self) -> Optional[str]:
        """Get fix recommendation"""
        return self.fix_suggestion
    
    def __str__(self) -> str:
        """Human-readable string representation"""
        return (
            f"[{self.severity}] {self.type} at line {self.line_number}\n"
            f"  {self.tool_message}"
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return {
            'type': self.type,
            'severity': self.severity,
            'file_path': self.file_path,
            'line_number': self.line_number,
            'code_snippet': self.code_snippet,
            'tool_message': self.tool_message,
            'agent_name': self.agent_name,
            'category': self.category,
            'confidence': self.confidence,
            'cwe_id': self.cwe_id,
            'rule_id': self.rule_id,
            'column': self.column,
            'explanation': self.explanation,
            'fix_suggestion': self.fix_suggestion,
            'learning_resources': self.learning_resources,
            'contextual_severity': self.contextual_severity,
            'final_priority': self.final_priority,
            'orchestrator_notes': self.orchestrator_notes,
        }
    
    def get_severity_score(self) -> int:
        """Get numeric severity score for sorting"""
        severity = self.contextual_severity or self.severity
        return {
            'CRITICAL': 4,
            'HIGH': 3,
            'MEDIUM': 2,
            'LOW': 1
        }.get(severity.upper(), 0)
