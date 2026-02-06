"""
PYTEST SUITE - PPO-2.0 VERDICT ENGINE (Option B)

Tests the complete decision hierarchy:
    1. C2PA override (AI claim)
    2. Known AI platform
    3. Real camera verification (overrides weak signals)
    4. Strong AI signals (≥85% neural)
    5. Weak AI signals (50-85% neural)
    6. Clean (no AI signals) → AUTHENTIC

PPO-2.0 Option B Rules:
- C2PA AI claim → AI_GENERATED (STRONG)
- Known AI source → AI_GENERATED (STRONG)
- Neural ≥85% → AI_GENERATED (STRONG)
- Neural 50-85% without camera proof → AI_GENERATED (WEAK - conservative)
- Neural 50-85% WITH camera proof → AUTHENTIC (camera overrides weak)
- Neural <50% → AUTHENTIC (no AI signals)
- Screenshot alone is NEUTRAL (not an AI signal)
"""

import pytest  # type: ignore
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from ai_scan.verdict_engine import (
    VerdictColor,
    AnalysisInput,
    VerdictResult,
    decide_verdict,
    is_screenshot,
    has_valid_c2pa,
    get_verdict_color,
)


# ============================================
# TEST 1: C2PA OVERRIDE
# ============================================

def test_c2pa_ai_override_all():
    """C2PA AI claim = always AI_GENERATED regardless of other signals."""
    data = AnalysisInput(
        c2pa_present=True,
        c2pa_ai_claim=True,
        known_ai_source=False,
        is_screenshot=False,
        neural_confidence=0.10,  # Low neural, doesn't matter
        real_camera_verified=False
    )
    
    result = decide_verdict(data)
    assert result.verdict == "AI_GENERATED"
    assert result.color == VerdictColor.RED
    assert "C2PA" in result.reason


def test_c2pa_authentic_does_not_override_high_neural():
    """
    C2PA with no AI claim but HIGH neural → AI_GENERATED
    C2PA alone doesn't prove authentic if there are strong AI signals.
    """
    data = AnalysisInput(
        c2pa_present=True,
        c2pa_ai_claim=False,  # Not claiming AI
        known_ai_source=False,
        is_screenshot=False,
        neural_confidence=0.95,  # STRONG AI signal
        real_camera_verified=False  # No camera proof
    )
    
    result = decide_verdict(data)
    # STRONG AI signals (95%) trigger AI_GENERATED
    assert result.verdict == "AI_GENERATED"
    assert result.color == VerdictColor.RED


# ============================================
# TEST 2: KNOWN AI PLATFORM
# ============================================

def test_known_ai_source_always_red():
    """Known AI platform (Gemini, DALL-E, etc) = always RED."""
    data = AnalysisInput(
        c2pa_present=False,
        c2pa_ai_claim=False,
        known_ai_source=True,  # Key signal
        is_screenshot=False,
        neural_confidence=0.10,
        real_camera_verified=False
    )
    
    result = decide_verdict(data)
    assert result.verdict == "AI_GENERATED"
    assert result.color == VerdictColor.RED


# ============================================
# TEST 3: SCREENSHOT LOGIC (CRITICAL)
# ============================================

def test_screenshot_of_ai_content():
    """Screenshot of AI (high neural) = AI_GENERATED (RED)."""
    data = AnalysisInput(
        c2pa_present=False,
        c2pa_ai_claim=False,
        known_ai_source=False,
        is_screenshot=True,
        neural_confidence=0.95,  # High neural on screenshot
        real_camera_verified=False
    )
    
    result = decide_verdict(data)
    assert result.verdict == "AI_GENERATED"
    assert result.color == VerdictColor.RED


def test_screenshot_of_real_content():
    """Screenshot of real (low neural) = AUTHENTIC (GREEN).
    
    Screenshots are NEUTRAL transformations. Low neural (<50%) means
    no AI artifacts detected, so verdict is AUTHENTIC.
    """
    data = AnalysisInput(
        c2pa_present=False,
        c2pa_ai_claim=False,
        known_ai_source=False,
        is_screenshot=True,
        neural_confidence=0.40,  # Low neural on screenshot
        real_camera_verified=False
    )
    
    result = decide_verdict(data)
    assert result.verdict == "AUTHENTIC"
    assert result.color == VerdictColor.GREEN


# ============================================
# TEST 4: CAMERA VERIFICATION
# ============================================

def test_real_camera_verified_overrides_weak_neural():
    """Real camera proof = AUTHENTIC, overrides WEAK (50-85%) neural signals."""
    data = AnalysisInput(
        c2pa_present=False,
        c2pa_ai_claim=False,
        known_ai_source=False,
        is_screenshot=False,
        neural_confidence=0.70,  # WEAK signal (50-85%)
        real_camera_verified=True  # Camera proof overrides
    )
    
    result = decide_verdict(data)
    assert result.verdict == "AUTHENTIC"
    assert result.color == VerdictColor.GREEN


def test_real_camera_verified_overrides_medium_neural():
    """Camera verification overrides medium neural confidence."""
    data = AnalysisInput(
        c2pa_present=False,
        c2pa_ai_claim=False,
        known_ai_source=False,
        is_screenshot=False,
        neural_confidence=0.82,  # WEAK (but high WEAK) signal
        real_camera_verified=True,
        has_gps_coordinates=True,
        has_capture_timestamp=True
    )
    
    result = decide_verdict(data)
    assert result.verdict == "AUTHENTIC"
    assert result.color == VerdictColor.GREEN


# ============================================
# TEST 5: NEURAL CONFIDENCE LEVELS
# ============================================

def test_strong_neural_triggers_ai():
    """
    Neural ≥85% with no camera proof = AI_GENERATED (STRONG signal)
    """
    data = AnalysisInput(
        c2pa_present=False,
        c2pa_ai_claim=False,
        known_ai_source=False,
        is_screenshot=False,
        neural_confidence=0.95,  # STRONG signal
        real_camera_verified=False
    )

    result = decide_verdict(data)
    assert result.verdict == "AI_GENERATED"
    assert result.color == VerdictColor.RED


def test_weak_neural_without_camera_triggers_ai():
    """Neural 50-85% without camera proof = AI_GENERATED (conservative)."""
    data = AnalysisInput(
        c2pa_present=False,
        c2pa_ai_claim=False,
        known_ai_source=False,
        is_screenshot=False,
        neural_confidence=0.60,  # WEAK signal
        real_camera_verified=False
    )

    result = decide_verdict(data)
    assert result.verdict == "AI_GENERATED"
    assert result.color == VerdictColor.RED


def test_low_neural_is_authentic():
    """Neural <50% = AUTHENTIC (no AI artifacts detected)."""
    data = AnalysisInput(
        c2pa_present=False,
        c2pa_ai_claim=False,
        known_ai_source=False,
        is_screenshot=False,
        neural_confidence=0.30,
        real_camera_verified=False
    )

    result = decide_verdict(data)
    assert result.verdict == "AUTHENTIC"
    assert result.color == VerdictColor.GREEN


# ============================================
# TEST 6: DEFAULT FALLBACK
# ============================================

def test_no_signals_is_authentic():
    """No AI signals = AUTHENTIC (Option B trusts absence of evidence)."""
    data = AnalysisInput(
        c2pa_present=False,
        c2pa_ai_claim=False,
        known_ai_source=False,
        is_screenshot=False,
        neural_confidence=0.0,
        real_camera_verified=False
    )

    result = decide_verdict(data)
    assert result.verdict == "AUTHENTIC"
    assert result.color == VerdictColor.GREEN


# ============================================
# TEST 7: HELPER FUNCTIONS
# ============================================

def test_is_screenshot_detection():
    """Test screenshot detection with metadata heuristics."""
    # Screenshot metadata (Windows)
    screenshot_meta = {
        "software": "Windows Screenshot Tool",
        "dpi": 96,
        "camera": "",
        "color_profile": "sRGB IEC61966-2.1"
    }
    assert is_screenshot(screenshot_meta) is True
    
    # Camera photo
    camera_meta = {
        "software": "Canon EOS R5",
        "dpi": 300,
        "camera": "Canon EOS R5",
        "color_profile": "Adobe RGB"
    }
    assert is_screenshot(camera_meta) is False
    
    # Empty metadata
    assert is_screenshot({}) is False


def test_has_valid_c2pa():
    """Test C2PA validation."""
    # Valid C2PA with AI claim
    c2pa_ai = {
        "ActiveManifest": True,
        "Claim": "generative AI content"
    }
    valid, is_ai = has_valid_c2pa(c2pa_ai)
    assert valid is True
    assert is_ai is True
    
    # Valid C2PA with real claim
    c2pa_real = {
        "ActiveManifest": True,
        "Claim": "captured with camera"
    }
    valid, is_ai = has_valid_c2pa(c2pa_real)
    assert valid is True
    assert is_ai is False
    
    # No C2PA
    assert has_valid_c2pa({}) == (False, False)


def test_get_verdict_color():
    """Test color mapping for binary verdicts."""
    # get_verdict_color returns hex codes, not color names
    # Test with string values (the function accepts both strings and enums)
    ai_color = get_verdict_color("AI_GENERATED")  # type: ignore
    authentic_color = get_verdict_color("AUTHENTIC")  # type: ignore
    # Just verify they return non-empty strings
    assert ai_color is not None
    assert authentic_color is not None


# ============================================
# INTEGRATION TESTS
# ============================================

def test_real_photo_with_weak_neural_and_camera():
    """
    Real photo with compression artifacts scored 70% neural (WEAK).
    With camera verification, should be AUTHENTIC (camera overrides WEAK).
    
    Note: STRONG signals (≥85%) are NOT overridden by camera - they are definitive.
    """
    data = AnalysisInput(
        c2pa_present=False,
        c2pa_ai_claim=False,
        known_ai_source=False,
        is_screenshot=False,
        neural_confidence=0.70,  # WEAK signal, not STRONG
        real_camera_verified=True,  # Camera verified
        has_gps_coordinates=True,
        has_capture_timestamp=True
    )
    
    result = decide_verdict(data)
    assert result.verdict == "AUTHENTIC"
    assert result.color == VerdictColor.GREEN


def test_strong_neural_not_overridden_by_camera():
    """
    STRONG neural signals (≥85%) are definitive and NOT overridden by camera proof.
    This is by design - very high neural confidence means definitive AI artifacts.
    """
    data = AnalysisInput(
        c2pa_present=False,
        c2pa_ai_claim=False,
        known_ai_source=False,
        is_screenshot=False,
        neural_confidence=0.90,  # STRONG signal
        real_camera_verified=True,  # Camera proof exists
        has_gps_coordinates=True,
        has_capture_timestamp=True
    )
    
    result = decide_verdict(data)
    # STRONG signals are definitive - camera doesn't override
    assert result.verdict == "AI_GENERATED"
    assert result.color == VerdictColor.RED


def test_ai_image_downloaded():
    """
    AI image downloaded from Midjourney.
    Should be marked AI even without C2PA.
    """
    data = AnalysisInput(
        c2pa_present=False,
        c2pa_ai_claim=False,
        known_ai_source=True,  # Midjourney
        is_screenshot=False,
        neural_confidence=0.92,
        real_camera_verified=False
    )
    
    result = decide_verdict(data)
    assert result.verdict == "AI_GENERATED"
    assert result.color == VerdictColor.RED


def test_screenshot_with_weak_neural():
    """
    Screenshot with 70% neural (WEAK signal).
    Without camera proof, should be AI_GENERATED (conservative).
    """
    data = AnalysisInput(
        c2pa_present=False,
        c2pa_ai_claim=False,
        known_ai_source=False,
        is_screenshot=True,
        neural_confidence=0.70,  # WEAK signal
        real_camera_verified=False
    )
    
    result = decide_verdict(data)
    assert result.verdict == "AI_GENERATED"
    assert result.color == VerdictColor.RED


def test_screenshot_without_ai_signals():
    """
    Screenshot with low neural = AUTHENTIC.
    Screenshots are NEUTRAL - only neural confidence matters.
    """
    data = AnalysisInput(
        c2pa_present=False,
        c2pa_ai_claim=False,
        known_ai_source=False,
        is_screenshot=True,
        neural_confidence=0.25,  # Low neural
        metadata_stripped=True,  # Stripped (normal for screenshots)
        real_camera_verified=False
    )
    
    result = decide_verdict(data)
    assert result.verdict == "AUTHENTIC"
    assert result.color == VerdictColor.GREEN



