"""
VERDICT GATE - BINARY VERDICT ENFORCEMENT (PPO-2.0)
====================================================

This module is the FINAL ENFORCEMENT POINT for the binary verdict system.
ALL verdicts pass through this gate before being returned to users.

ABSOLUTE RULES:
- Only AI_GENERATED and AUTHENTIC are valid verdicts
- All legacy verdicts (LIKELY_AI, UNCERTAIN, etc.) are converted to AI_GENERATED
- No caching, no overrides, no exceptions

This is the ONLY place where verdict enforcement happens at the boundary.
"""

import logging

from .verdict_contract import AI_GENERATED, AUTHENTIC

logger = logging.getLogger(__name__)

# Binary verdict system - ONLY two valid verdicts
VALID_VERDICTS = frozenset({AI_GENERATED, AUTHENTIC})

# Legacy verdicts that were used before PPO-2.0 (for logging/tracking)
# These will be converted to AI_GENERATED with a warning log
LEGACY_VERDICTS = frozenset({
    # Probability-based verdicts (REMOVED)
    'LIKELY_AI', 'POSSIBLY_AI', 'LIKELY_AUTHENTIC', 'POSSIBLY_AUTHENTIC',
    
    # Uncertainty verdicts (REMOVED)
    'UNCERTAIN', 'INCONCLUSIVE', 'UNKNOWN',
    
    # Status-based verdicts (REMOVED)
    'UNVERIFIED', 'SUSPICIOUS', 'VERY_SUSPICIOUS',
    
    # Provenance verdicts (REMOVED)
    'PROVENANCE_LOST', 'AUTHENTIC_PROVENANCE_LOST',
    
    # Processing state verdicts (REMOVED)
    'HEAVILY_PROCESSED', 'PARTIALLY_VERIFIED', 'LIKELY_AI_COMPRESSED',
    
    # Transitional/processing states (SHOULD NEVER BE RETURNED)
    'ANALYZING', 'PENDING', 'PROCESSING', 'IN_PROGRESS', 'QUEUED',
    
    # Error state (SHOULD NEVER BE RETURNED)
    'ERROR'
})


def enforce_public_verdict(verdict):
    """
    CRITICAL: Convert any verdict to public binary verdict.
    
    This function is the FINAL GATE before verdicts reach users.
    ALL code paths that return verdicts MUST call this function.

    Args:
        verdict: Any verdict string (or None)

    Returns:
        str: "AI_GENERATED" or "AUTHENTIC" (ONLY these two)

    Rules:
    - AI_GENERATED -> AI_GENERATED
    - AUTHENTIC -> AUTHENTIC  
    - None -> AI_GENERATED (Error fallback)
    - Legacy verdicts -> AI_GENERATED (with warning log)
    - Unknown values -> AI_GENERATED (with error log)
    """
    if verdict is None:
        logger.warning("VERDICT_GATE: Received None verdict, defaulting to AI_GENERATED")
        return AI_GENERATED

    verdict_str = str(verdict).strip().upper()

    if verdict_str == AI_GENERATED:
        return AI_GENERATED
    elif verdict_str == AUTHENTIC:
        return AUTHENTIC
    elif verdict_str in LEGACY_VERDICTS:
        # Log legacy verdict detection for debugging
        logger.warning(
            f"VERDICT_GATE: Legacy verdict '{verdict_str}' detected! "
            f"Converting to AI_GENERATED. Legacy verdicts are no longer supported."
        )
        return AI_GENERATED
    else:
        # Unknown verdict - this should never happen in production
        logger.error(
            f"VERDICT_GATE: Unknown verdict '{verdict}' detected! "
            f"Converting to AI_GENERATED. This indicates a bug in verdict logic."
        )
        return AI_GENERATED


def validate_public_verdict(verdict):
    """
    Validate that a verdict is valid (AI_GENERATED or AUTHENTIC).
    
    Use this function to assert correctness in development/testing.

    Args:
        verdict: Verdict string to validate

    Raises:
        AssertionError: If verdict is not valid
    """
    if verdict not in VALID_VERDICTS:
        raise AssertionError(
            f"Invalid verdict '{verdict}'. "
            f"Only {VALID_VERDICTS} are allowed. "
            f"This is a critical bug that must be fixed."
        )


def is_valid_verdict(verdict):
    """
    Check if a verdict is valid without raising an exception.
    
    Args:
        verdict: Verdict string to check
        
    Returns:
        bool: True if valid, False otherwise
    """
    return verdict in VALID_VERDICTS


def get_verdict_color(verdict):
    """
    Get the color code for a verdict.
    
    Args:
        verdict: Valid verdict string
        
    Returns:
        str: Color string ("red" or "green")
    """
    enforced = enforce_public_verdict(verdict)
    return "red" if enforced == AI_GENERATED else "green"


# Startup validation - run when module is imported
def _validate_system_integrity():
    """
    Validate that the verdict system is configured correctly.
    This runs at module import time to catch configuration errors early.
    """
    # Verify VALID_VERDICTS contains exactly the expected values
    expected = {AI_GENERATED, AUTHENTIC}
    if VALID_VERDICTS != expected:
        raise RuntimeError(
            f"VERDICT_GATE INTEGRITY ERROR: VALID_VERDICTS={VALID_VERDICTS}, expected={expected}"
        )
    
    # Verify enforcement works correctly
    test_cases = [
        (AI_GENERATED, AI_GENERATED),
        (AUTHENTIC, AUTHENTIC),
        (None, AI_GENERATED),
        ("LIKELY_AI", AI_GENERATED),
        ("UNCERTAIN", AI_GENERATED),
        ("unknown", AI_GENERATED),
    ]
    
    # Temporarily disable logging during self-test to avoid noisy startup messages
    original_level = logger.level
    logger.setLevel(logging.CRITICAL + 1)  # Suppress all logs during validation
    
    try:
        for input_val, expected_output in test_cases:
            result = enforce_public_verdict(input_val)
            if result != expected_output:
                raise RuntimeError(
                    f"VERDICT_GATE INTEGRITY ERROR: enforce_public_verdict({input_val!r}) "
                    f"returned {result!r}, expected {expected_output!r}"
                )
    finally:
        logger.setLevel(original_level)  # Restore original logging level
    
    logger.info("VERDICT_GATE: System integrity validated successfully")


# Run validation on import
_validate_system_integrity()



