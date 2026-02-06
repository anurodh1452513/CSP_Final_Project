import pytest
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from ai_scan.verdict_engine import (
    VerdictColor,
    AnalysisInput,
    decide_verdict,
)

def test_ai_filename_pattern_with_weak_neural():
    """
    Test that a characteristic AI filename pattern (MD5-style) 
    combined with a weak neural signal (e.g. 1%) triggers AI_GENERATED
    when no camera proof is present.
    """
    data = AnalysisInput(
        has_ai_filename_pattern=True, # MD5 hash detected
        neural_confidence=0.01,       # 1% neural signal
        real_camera_verified=False,   # No camera proof
        metadata_stripped=True        # Common for AI
    )
    
    result = decide_verdict(data)
    assert result.verdict == "AI_GENERATED"
    assert result.color == VerdictColor.RED
    assert "Weak AI signals detected" in result.reason

def test_ai_filename_pattern_without_neural():
    """
    Test that a characteristic AI filename pattern alone (0% neural)
    does NOT trigger AI_GENERATED (must have some neural signal to avoid name poisoning).
    """
    data = AnalysisInput(
        has_ai_filename_pattern=True,
        neural_confidence=0.0,
        real_camera_verified=False
    )
    
    result = decide_verdict(data)
    assert result.verdict == "AUTHENTIC"
    assert result.color == VerdictColor.GREEN

def test_ai_filename_pattern_with_camera_override():
    """
    Test that camera proof overrides a suspicious filename pattern.
    (Real cameras sometimes use hex-like segments or users rename files).
    """
    data = AnalysisInput(
        has_ai_filename_pattern=True,
        neural_confidence=0.05,
        real_camera_verified=True # Camera proof verified
    )
    
    result = decide_verdict(data)
    assert result.verdict == "AUTHENTIC" # Camera wins
    assert result.color == VerdictColor.GREEN

def test_hard_disclosure_still_works():
    """
    Verify that explicit disclosures still work as high-priority signals.
    """
    data = AnalysisInput(
        has_ai_disclosure=True,
        disclosure_source="filename",
        disclosure_confidence="VERY_HIGH",
        neural_confidence=0.0
    )
    
    result = decide_verdict(data)
    assert result.verdict == "AI_GENERATED"
    assert "AI disclosure detected" in result.reason
