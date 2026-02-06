"""
Mathematical Utility Functions (NO VERDICT LOGIC)
These are pure helper functions that DO NOT make verdict decisions.
Evidence extraction only.
"""

import logging

logger = logging.getLogger(__name__)


def safe_float(value, default=0.0):
    """
    Convert value to float safely.
    Returns default if conversion fails.
    """
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def clamp01(value):
    """
    Clamp value between 0.0 and 1.0.
    """
    return max(0.0, min(1.0, float(value)))


def build_universal_verdict(signals, has_provenance=False, provenance_score=0.0, is_recompressed=False, **kwargs):
    """
    EVIDENCE EXTRACTION ONLY - NO VERDICT LOGIC.
    
    This function ONLY calculates statistical metrics from signals.
    It NEVER makes verdict decisions.
    All verdicts MUST come from verdict_engine.py decide_verdict().
    
    Returns:
        Evidence dictionary with statistical metrics ONLY.
        Verdict fields are explicitly set to None to force callers to use verdict_engine.py
    """
    # Calculate mean of signals
    if not signals:
        ai_mean = 0.0
    else:
        ai_mean = sum(signals) / len(signals)
    
    # Calculate variance
    if len(signals) > 1:
        variance = sum((x - ai_mean) ** 2 for x in signals) / len(signals)
    else:
        variance = 0.0
    
    # Return ONLY statistical evidence - NEVER verdicts
    # Callers MUST use verdict_engine.py for verdict decisions
    return {
        "verdict": None,  # BLOCKED: Must use verdict_engine.py
        "final_verdict": None,  # BLOCKED: Must use verdict_engine.py
        "ai_mean": ai_mean,
        "confidence": ai_mean,
        "ai_variance": variance,
        "proven": has_provenance,
        "authenticity_blockers": [],
        "evidence_basis": {
            "has_provenance": has_provenance,
            "provenance_score": provenance_score,
            "is_recompressed": is_recompressed,
        },
        "_warning": "NO VERDICT - Use verdict_engine.py decide_verdict() for all verdict decisions"
    }
