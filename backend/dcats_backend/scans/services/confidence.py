def calibrate_confidence(raw_score, signals_count, has_provenance):
    """
    Calibrates raw neural similarity scores based on context (SRS 2.1.2).
    - Prevents "50% curse" by applying signal-based decay/boost.
    - Penalizes lack of provenance (metadata/EXIF).
    - Boosts confidence when multiple independent signals agree.
    
    raw_score: 0.0 - 1.0 (float)
    """
    confidence = raw_score

    # 1. Provenance Penalty
    # If no camera metadata is present, we reduce confidence in "Likely Real" claims
    if not has_provenance:
        confidence -= 0.1

    # 2. Multi-Signal Boost
    # If multiple forensic sensors agree, we boost the confidence state
    confidence += min(signals_count * 0.05, 0.2)

    # 3. Decision Clamp
    # Ensure value stays in valid probability space [0, 1]
    return round(max(0.0, min(confidence, 1.0)), 3)



