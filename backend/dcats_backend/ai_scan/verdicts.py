"""
Canonical Verdict Model - Single Source of Truth

Binary Verdict System (Option B - Balanced Trust):
- AI_GENERATED: Positive AI signals detected (C2PA AI claim, AI artifacts, strong patterns)
- AUTHENTIC: No AI signals detected (trust absence of AI evidence)

🎯 OPTION B PHILOSOPHY:
AUTHENTIC verdict requires ABSENCE of AI signals, not presence of camera metadata.
Missing metadata alone does NOT trigger AI_GENERATED unless AI signals are detected.
"""

from enum import Enum
from .verdict_contract import AI_GENERATED, AUTHENTIC

class Verdict(str, Enum):
    """
    Binary verdict system (Option B - Balanced Trust).
    """
    AI_GENERATED = AI_GENERATED
    AUTHENTIC = AUTHENTIC


def finalize_verdict(engine_verdict: str) -> Verdict:
    """
    Convert any verdict to a canonical Verdict.
    ⚠️ ERROR FALLBACK: Unknown verdicts → AI_GENERATED (error handling).
    """
    try:
        return Verdict(engine_verdict)
    except ValueError:
        # Invalid/unknown verdict → AI_GENERATED (error fallback)
        return Verdict.AI_GENERATED


def get_verdict_color(verdict: Verdict) -> str:
    """
    Map verdict to color for frontend display.
    """
    return {
        Verdict.AI_GENERATED: "#DC2626",    # Red (changed from #ef4444)
        Verdict.AUTHENTIC: "#10b981",       # Green
    }.get(verdict, "#DC2626")  # Default to red (error fallback)


def get_verdict_badge(verdict: Verdict) -> dict:
    """
    Map verdict to UI badge styling (Option B).
    """
    return {
        Verdict.AI_GENERATED: {
            "icon": "🔴",
            "label": "AI GENERATED",
            "description": "AI signals detected: C2PA metadata, AI artifacts, or strong AI patterns present."
        },
        Verdict.AUTHENTIC: {
            "icon": "🟢",
            "label": "AUTHENTIC",
            "description": "No AI signals detected - content appears genuinely authentic."
        }
    }.get(verdict, {
        "icon": "🔴",  # Error fallback
        "label": "AI GENERATED",
        "description": "Unknown verdict - defaulting to AI_GENERATED (error handling)."
    })


def is_ai_verdict(verdict: Verdict) -> bool:
    """
    Check if verdict is AI_GENERATED.
    """
    return verdict == Verdict.AI_GENERATED



