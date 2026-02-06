"""
DCATS Backend Initialization
============================

This module runs at Django startup and validates the verdict system integrity.
"""

from .celery import app as celery_app

__all__ = ("celery_app",)


def _validate_verdict_system_on_startup():
    """
    Validates the binary verdict system is correctly configured.
    Runs automatically when Django starts.
    
    This ensures:
    1. No legacy verdict values can slip through
    2. verdict_engine.py is the single source of truth
    3. verdict_gate.py enforcement is working
    """
    import logging
    logger = logging.getLogger(__name__)
    
    try:
        # Import and validate verdict gate
        from ai_scan.verdict_gate import (
            VALID_VERDICTS, 
            enforce_public_verdict,
            validate_public_verdict
        )
        
        # Import verdict contract constants
        from ai_scan.verdict_contract import AI_GENERATED, AUTHENTIC
        
        # Verify binary system
        assert VALID_VERDICTS == {AI_GENERATED, AUTHENTIC}, (
            f"STARTUP ERROR: Invalid VALID_VERDICTS: {VALID_VERDICTS}"
        )
        
        # Temporarily suppress logging during validation self-tests
        gate_logger = logging.getLogger('ai_scan.verdict_gate')
        original_level = gate_logger.level
        gate_logger.setLevel(logging.CRITICAL + 1)
        
        try:
            # Verify enforcement
            assert enforce_public_verdict("AI_GENERATED") == "AI_GENERATED"
            assert enforce_public_verdict("AUTHENTIC") == "AUTHENTIC"
            assert enforce_public_verdict("LIKELY_AI") == "AI_GENERATED"  # Legacy should convert
            assert enforce_public_verdict(None) == "AI_GENERATED"  # None should default
        finally:
            gate_logger.setLevel(original_level)
        
        logger.info(
            "DCATS STARTUP: Binary verdict system validated successfully. "
            "Only AI_GENERATED and AUTHENTIC verdicts are active."
        )
        
    except ImportError as e:
        # Don't fail startup if imports fail (Django may not be fully loaded)
        pass
    except Exception as e:
        import logging
        logging.getLogger(__name__).error(f"DCATS STARTUP: Verdict validation failed: {e}")


# Run validation (silently fails if Django not ready)
try:
    _validate_verdict_system_on_startup()
except:
    pass



