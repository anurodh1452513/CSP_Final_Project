"""
Centralized Source of Truth for DCATS Forensic Engine.
All thresholds, caps, and versioning must be defined here.
BINARY VERDICT SYSTEM (PPO-2.0): Only AI_GENERATED or AUTHENTIC allowed.
"""

# Forensic Engine Version
FORENSIC_ENGINE_VERSION = "3.2"  # Updated for binary verdict system

# AI Detection Thresholds - BINARY SYSTEM
# Score >= 0.50 = AI_GENERATED, Score < 0.50 = AUTHENTIC
AI_BINARY_THRESHOLD = 0.50  # The only threshold that matters for verdicts
AI_CONFIDENCE_THRESHOLD = 0.85  # High confidence indicator (informational only)
# DEPRECATED: AI_LIKELY_AI_THRESHOLD, AI_POSSIBLE_AI_THRESHOLD removed
# Binary system has no intermediate states
AI_NO_PROVENANCE_THRESHOLD = 0.75

# Authentic Promotion Thresholds
PRNU_AUTH_THRESHOLD = 0.72
VARIANCE_MAX = 0.18

# Probabilistic discipline caps
CONFIDENCE_CAP = 0.99

# Detection Layer Constants - BINARY VERDICT SYSTEM (PPO-2.0)
# ONLY two verdicts allowed: AI_GENERATED or AUTHENTIC
# No intermediate states (UNCERTAIN, LIKELY_AI, etc.) permitted
AUTHENTIC = "AUTHENTIC"
AI_GENERATED = "AI_GENERATED"

# Verdict validation set - use this to verify verdicts are valid
VALID_VERDICTS = frozenset({AUTHENTIC, AI_GENERATED})



