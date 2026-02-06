def extract_ai_signals(sightengine_result):
    """
    Converts raw Sightengine API output into standardized internal forensic signals.
    - Handles 'genai' mode results.
    - Determines structural AI signatures and attribution hints.
    """
    # 1. Structural Signal Calculation
    genai = sightengine_result.get("genai", {})
    ai_probability = genai.get("probability", 0.0)

    # Threshold for structural confidence (0.45+)
    ai_structural_signals = ai_probability >= 0.45
    
    # 2. Attribution Detection
    # If a known technical source (midjourney, dalle, etc.) is found, it's an attribution hint
    attribution_hint = genai.get("source") is not None

    return {
        "ai_probability": ai_probability,
        "ai_structural_signals": ai_structural_signals,
        "attribution_hint": attribution_hint,
        "source_name": genai.get("source", "Unknown")
    }



