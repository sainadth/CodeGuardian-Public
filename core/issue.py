"""
Base Issue class for CodeGuardian
Represents a code issue found by any agent
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional, List, Dict, Any


class Severity(str, Enum):
    """Issue severity levels. Extends str for backward-compatible comparisons."""
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"

    @classmethod
    def from_string(cls, value: str) -> "Severity":
        """Parse a severity string, defaulting to MEDIUM for invalid values."""
        try:
            return cls(value.upper())
        except (ValueError, AttributeError):
            return cls.MEDIUM


@dataclass
class Issue:
    """Represents a code issue found by an agent"""
    
    # TIER 1: Static tool detection (Required)
    type: str                           # "SQL_INJECTION", "PEP8_VIOLATION"
    severity: str                       # Severity enum or string ("CRITICAL", "HIGH", "MEDIUM", "LOW")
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
    fix_suggestion: Optional[str] = None    # human-readable recommendation
    ai_code_change: Optional[str] = None    # concrete before/after code snippet
    learning_resources: Optional[List[str]] = field(default_factory=list)
    contextual_severity: Optional[str] = None
    
    # Analyzer metadata (TC/SC, tool-specific data)
    metadata: Optional[Dict[str, Any]] = field(default_factory=dict)
    
    # TIER 3: Orchestrator decision (Optional)
    final_priority: Optional[int] = None
    orchestrator_notes: Optional[str] = None
    debate_summary: Optional[str] = None

    # TIER 4: Verification (Optional)
    # verification_status: "confirmed" | "likely" | "uncertain" | "false_positive"
    verification_status: Optional[str] = None
    verification_confidence: Optional[float] = None   # 0.0 – 1.0
    verification_reason: Optional[str] = None
    verification_evidence: Optional[List[str]] = field(default_factory=list)
    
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
            'severity': str(self.severity),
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
            'ai_code_change': self.ai_code_change,
            'learning_resources': self.learning_resources,
            'contextual_severity': self.contextual_severity,
            'metadata': self.metadata,
            'final_priority': self.final_priority,
            'orchestrator_notes': self.orchestrator_notes,
            'debate_summary': self.debate_summary,
            # Tier 4 — verification
            'verification_status': self.verification_status,
            'verification_confidence': self.verification_confidence,
            'verification_reason': self.verification_reason,
            'verification_evidence': self.verification_evidence,
        }
    
    def get_severity_score(self) -> int:
        """Get numeric severity score for sorting"""
        severity_str = self.contextual_severity or self.severity
        try:
            sev = Severity(severity_str.upper()) if isinstance(severity_str, str) else severity_str
        except (ValueError, AttributeError):
            return 0
        return {
            Severity.CRITICAL: 4,
            Severity.HIGH: 3,
            Severity.MEDIUM: 2,
            Severity.LOW: 1,
        }.get(sev, 0)
