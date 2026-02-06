"""
VerdictResponse - Data structure for AI detection verdicts
"""

from dataclasses import dataclass, asdict, field
from typing import List, Dict, Any, Optional


@dataclass
class DetectionEvidence:
    """Individual piece of evidence supporting or refuting AI detection."""
    evidence_type: str
    evidence_found: bool
    confidence: float
    detection_method: str
    details: str


@dataclass
class VerdictResponse:
    """Complete response from forensic verdict engine."""
    verdict: str
    color: str
    confidence: float
    scenario: str
    scenario_description: str
    reason: str
    ai_evidence: List[Dict[str, Any]] = field(default_factory=list)
    authentic_evidence: List[Dict[str, Any]] = field(default_factory=list)
    metadata_context: List[Dict[str, Any]] = field(default_factory=list)
    detection_methods_used: List[str] = field(default_factory=list)
    detected_platform: Optional[str] = None
    has_metadata: bool = False
    metadata_stripped: bool = False
    is_screenshot: bool = False
    screenshot_of_real: bool = False
    forensic_markers: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for API responses."""
        return asdict(self)
    
    def to_json(self) -> Dict[str, Any]:
        """Convert to JSON-serializable dictionary."""
        return self.to_dict()



