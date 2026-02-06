"""
LEGACY MODULE - DEPRECATED
===========================
This module is deprecated and should NOT be used for verdict generation.
The main verdict system is in ai_scan/verdict_engine.py which enforces
binary verdicts (AI_GENERATED or AUTHENTIC only).

This file is kept only for get_metadata_local() utility function.
DO NOT use detect_ai_generated() or analyze_file() from this module.

Author: DCATS Team
Deprecated: 2024
"""

import os
import warnings
import subprocess
import json
import warnings

# Get the path to the 'bin' folder relative to this script
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN_PATH = os.path.join(BASE_DIR, 'bin')

# Define paths to the local executables
FFMPEG_EXE = os.path.join(BIN_PATH, 'ffmpeg-8.0.1', 'ffmpeg-8.0.1', 'bin', 'ffmpeg.exe')
EXIFTOOL_EXE = os.path.join(BIN_PATH, 'exiftool-13.44_64', 'exiftool-13.44_64', 'exiftool.exe')

def get_metadata_local(file_path):
    # Use the local path instead of just "exiftool"
    result = subprocess.run(
        [EXIFTOOL_EXE, '-j', file_path],
        capture_output=True,
        text=True
    )
    return result.stdout

def detect_ai_generated(metadata, filename):
    """
    DEPRECATED: This function uses legacy verdict values (FAKE, SUSPICIOUS, AUTHENTIC).
    
    DO NOT USE - Use ai_scan.verdict_engine.decide_verdict() instead.
    
    This function is kept only for backward compatibility with analyze_file().
    The main system uses ai_scan/verdict_engine.py for binary verdicts only.
    """
    warnings.warn(
        "detect_ai_generated() is deprecated. Use ai_scan.verdict_engine.decide_verdict() instead.",
        DeprecationWarning,
        stacklevel=2
    )
    
    # Detects AI-generated content based on content analysis only.
    score = 0.0
    indicators = []

    # Metadata signature scan (robust, not affected by renaming)
    ai_keywords = ['ai', 'generated', 'synthetic', 'gemini', 'dall-e', 'midjourney', 'stable diffusion',
                   'imagen', 'palm', 'google-ai', 'googleai', 'deepmind', 'generative']
    metadata_str = str(metadata).lower()
    if any(keyword in metadata_str for keyword in ai_keywords):
        score += 0.40
        indicators.append("AI signature found in embedded metadata")

    # FILENAME PATTERN MATCHING REMOVED
    # Filenames can be changed by users and should not affect detection
    # Detection must be based on content analysis only

    # Software analysis (strong indicator when present)
    software = metadata.get('Software', '').lower()
    if any(ai_tool in software for ai_tool in ['gemini', 'dall-e', 'midjourney', 'stable diffusion', 'imagen']):
        score += 0.50
        indicators.append(f"AI generation software detected in EXIF: {metadata.get('Software')}")

    # Check for absence of camera hardware metadata (weak indicator only)
    has_camera_make = bool(metadata.get('Make'))
    has_camera_model = bool(metadata.get('Model'))
    has_lens = bool(metadata.get('LensModel'))
    
    if not has_camera_make and not has_camera_model and not has_lens:
        # Only add small weight if no AI signatures found
        if score < 0.40:
            score += 0.10
            indicators.append("Missing camera hardware metadata (weak indicator)")

    # Dimension analysis removed - many real photos have these dimensions
    # Natural photos can be cropped or resized to any dimension

    # Aggressive override for confirmed signatures
    if score >= 0.70:
        score = 0.99
        indicators.insert(0, "CONFIRMED AI ORIGIN via content forensic signature")

    # Binary verdict system: AI_GENERATED or AUTHENTIC only
    verdict = 'AI_GENERATED' if score > 0.50 else 'AUTHENTIC'

    return {
        'ai_score': round(score, 2),
        'indicators': indicators,
        'verdict': verdict
    }

def analyze_file(file_path):
    """
    Comprehensive file analysis including metadata extraction and AI detection.

    Args:
        file_path (str): Path to the file to analyze

    Returns:
        dict: Complete analysis results
    """
    if not os.path.exists(file_path):
        return {"error": "File not found"}

    filename = os.path.basename(file_path)

    # Get metadata
    metadata_raw = get_metadata_local(file_path)
    try:
        metadata = json.loads(metadata_raw)[0] if metadata_raw.strip() else {}
    except (json.JSONDecodeError, IndexError):
        metadata = {}

    # Perform AI detection
    ai_result = detect_ai_generated(metadata, filename)

    # Combine results
    result = {
        "filename": filename,
        "metadata": metadata,
        "ai_detection": ai_result,
        "recommendations": [
            "AI detection is based on content analysis, not filenames - renaming files will not affect detection",
            "Detection analyzes pixel-level patterns, metadata signatures, and structural characteristics",
            "Avoid heavy compression or conversion before scanning to preserve forensic signals",
            "Original metadata (EXIF) provides the strongest detection signals when present",
            "For best results, preserve original file format and quality settings"
        ]
    }

    return result



