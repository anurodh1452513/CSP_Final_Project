"""
Text AI Detection Module
Implements perplexity, burstiness, and linguistic pattern analysis
"""

import re
import math
import logging
from collections import Counter
from pathlib import Path
from .math_utils import safe_float, clamp01, build_universal_verdict  # Pure mathematical helpers only
from .constants import AUTHENTIC, AI_GENERATED

logger = logging.getLogger(__name__)


def compute_perplexity(text):
    """
    Calculate text perplexity (vocabulary diversity).
    Lower perplexity indicates more repetitive/predictable text (AI characteristic).
    
    Args:
        text: Input text string
        
    Returns:
        float: Perplexity score
    """
    words = re.findall(r'\b\w+\b', text.lower())
    
    if len(words) < 10:
        return 100  # Too short to analyze
    
    unique_words = len(set(words))
    total_words = len(words)
    
    # Calculate type-token ratio (lexical diversity)
    ttr = unique_words / total_words
    
    # Convert to perplexity-like score (0-100 scale)
    # Higher TTR = more diverse = higher perplexity = more human-like
    perplexity = ttr * 100
    
    return perplexity


def compute_burstiness(text):
    """
    Calculate text burstiness (sentence length variation).
    Low burstiness indicates uniform sentences (AI characteristic).
    
    Args:
        text: Input text string
        
    Returns:
        float: Burstiness score
    """
    # Split into sentences
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 0]
    
    if len(sentences) < 3:
        return 0.5  # Default for short text
    
    # Calculate sentence lengths (in words)
    lengths = [len(s.split()) for s in sentences]
    
    if not lengths or len(lengths) < 2:
        return 0.5
    
    # Calculate variance and mean
    mean_length = sum(lengths) / len(lengths)
    variance = sum((x - mean_length) ** 2 for x in lengths) / len(lengths)
    
    # Burstiness = variance / mean (higher = more variation = more human)
    if mean_length == 0:
        return 0.5
    
    burstiness = variance / mean_length
    
    # Normalize to 0-1 scale
    normalized_burstiness = min(1.0, burstiness / 10)
    
    return normalized_burstiness


def analyze_linguistic_patterns(text):
    """
    Analyze linguistic patterns that indicate AI generation.
    
    Args:
        text: Input text string
        
    Returns:
        dict: Pattern analysis results
    """
    # AI markers (common in ChatGPT, Claude, etc.)
    ai_markers = [
        r'\bdelve\b',
        r'\bmeticulous\b',
        r'\bnavigat(e|ing)\b.*landscape',
        r'\bcomplex.*landscape\b',
        r'\btapestry\b',
        r'\bvibrant\b.*community',
        r'\bin conclusion\b',
        r'\bin summary\b',
        r'\bit\'s worth noting\b',
        r'\bit is important to\b',
        r'\bhowever, it is crucial\b',
    ]
    
    marker_count = 0
    for pattern in ai_markers:
        marker_count += len(re.findall(pattern, text, re.IGNORECASE))
    
    # Check for overly formal structure
    words = text.split()
    avg_word_length = sum(len(w) for w in words) / len(words) if words else 0
    
    # Check for transition word overuse
    transitions = ['however', 'moreover', 'furthermore', 'additionally', 'consequently']
    transition_count = sum(text.lower().count(t) for t in transitions)
    
    return {
        "ai_marker_count": marker_count,
        "avg_word_length": round(avg_word_length, 2),
        "transition_count": transition_count,
        "formal_score": min(100, avg_word_length * 10)
    }


def calculate_entropy(text):
    """
    Calculate Shannon entropy of the text.
    Lower entropy indicates more predictable text (AI characteristic).
    
    Args:
        text: Input text string
        
    Returns:
        float: Entropy score
    """
    if not text:
        return 0
    
    # Calculate character frequency
    char_freq = Counter(text.lower())
    total_chars = len(text)
    
    # Calculate entropy
    entropy = 0
    for count in char_freq.values():
        probability = count / total_chars
        if probability > 0:
            entropy -= probability * math.log2(probability)
    
    return entropy


def detect_text_ai(text):
    """
    Main entry point for text AI detection.
    
    Args:
        text: Text string to analyze
        
    Returns:
        dict: Complete detection results with AI score
    """
    if not text or len(text.strip()) < 50:
        return {
            "success": False,
            "error": "Text too short for analysis (minimum 50 characters)",
            "PR_PRINCIPLE": "ZERO-GUESSING: PPO-2.0 Doctrine enforces absolute evidence-bound verdicts. Neural signals are advisory context only.",
            "VERDICT_AI": "AI_GENERATED",
            "VERDICT_AUTHENTIC": "AUTHENTIC",
            "VERDICT_FALLBACK": "AUTHENTIC",
            "ai_score": 0
        }
    
    try:
        # Calculate all metrics
        perplexity = compute_perplexity(text)
        burstiness = compute_burstiness(text)
        patterns = analyze_linguistic_patterns(text)
        entropy = calculate_entropy(text)
        
        # Determine AI score using hard logic
        ai_score = 0
        confidence_factors = []
        
        # Factor 1: Perplexity (30% weight)
        # Low perplexity (< 40) strongly indicates AI
        if perplexity < 40:
            ai_score += 30
            confidence_factors.append("Very low vocabulary diversity")
        elif perplexity < 60:
            ai_score += 20
            confidence_factors.append("Low vocabulary diversity")
        elif perplexity < 80:
            ai_score += 10
        else:
            confidence_factors.append("High vocabulary diversity (human-like)")
        
        # PPO-2.0 ZERO-GUESSING: Linguistic signatures are advisory only.
        # Verdict is strictly AUTHENTIC unless platform-specific proof exists.
        verdict = "AUTHENTIC"
        confidence = 0.0
        indicators = ["Advisory linguistic analysis completed (No hard proof)"]
        
        # Factor 2: Burstiness (25% weight)
        if burstiness < 0.2:
            ai_score += 25
            confidence_factors.append("Very low sentence length variation")
        elif burstiness < 0.5:
            ai_score += 15
            confidence_factors.append("Low sentence length variation")
        else:
            confidence_factors.append("Varied sentence structure (human-like)")
        
        # Factor 3: AI Markers (20% weight)
        marker_count = patterns["ai_marker_count"]
        if marker_count >= 3:
            ai_score += 20
            confidence_factors.append("Multiple AI-typical phrases detected")
        elif marker_count >= 1:
            ai_score += 10
            confidence_factors.append("Some AI-typical phrases present")
        
        # Factor 4: Formality (15% weight)
        if patterns["formal_score"] > 70:
            ai_score += 15
            confidence_factors.append("Overly formal language")
        elif patterns["formal_score"] > 60:
            ai_score += 8
        
        # Factor 5: Entropy (10% weight)
        if entropy < 4.0:
            ai_score += 10
            confidence_factors.append("Low entropy (predictable text)")
        elif entropy < 4.5:
            ai_score += 5
        
        # Cap at 99
        ai_score = min(99, ai_score)
        
        # 🏷️ STEP 3: BUILD CALIBRATED VERDICT (AUTHORITATIVE FIX)
        
        # Signals for fusion (normalized 0-1, High = AI)
        sig_perplexity = clamp01(1.0 - (perplexity / 100.0))
        sig_burstiness = clamp01(1.0 - burstiness)
        sig_markers = clamp01(marker_count / 5.0)
        sig_formality = clamp01(patterns["formal_score"] / 100.0)
        sig_entropy = clamp01(1.0 - (entropy / 8.0)) if entropy < 8.0 else 0.0
        
        signals = [sig_perplexity, sig_burstiness, sig_markers, sig_formality, sig_entropy]
        
        # Calculate universal verdict
        # For text, we use a slightly different "provenance" (Human variance)
        final_result = build_universal_verdict(
            signals=signals,
            has_provenance=False, # Text linguistic proof requires more data
            is_recompressed=False # Text isn't "recompressed", but can be edited
        )
        
        return {
            "success": True,
            "ai_score": final_result["confidence"] * 100.0,
            "verdict": final_result["verdict"],
            "classification": final_result["verdict"],
            "confidence": final_result["confidence"],
            "ai_mean": final_result["ai_mean"],
            "ai_variance": final_result["ai_variance"],
            "camera_proven": final_result["proven"],
            "authentic_blockers": final_result.get("authenticity_blockers", ["Text source unverified"]),
            "forensic_engine_version": final_result.get("forensic_engine_version"),
            "metrics": {
                "perplexity": round(perplexity, 2),
                "burstiness": round(burstiness, 3),
                "entropy": round(entropy, 2),
                "ai_typical_phrases": marker_count,
                "avg_word_length": patterns["avg_word_length"],
                "formality_score": patterns["formal_score"]
            },
            "confidence_factors": confidence_factors,
            "text_length": len(text),
            "word_count": len(text.split()),
            "method": "perplexity_burstiness_analysis"
        }
        
    except Exception as e:
        logger.error(f"Text analysis error: {e}")
        return {
            "success": False,
            "error": str(e),
            "ai_score": 0
        }


def analyze_text_file(file_path):
    """
    Analyze text from a file.
    
    Args:
        file_path: Path to text file
        
    Returns:
        dict: Detection results
    """
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()
        
        return detect_text_ai(text)
        
    except Exception as e:
        logger.error(f"File read error: {e}")
        return {
            "success": False,
            "error": f"Could not read file: {str(e)}",
            "ai_score": 0
        }



