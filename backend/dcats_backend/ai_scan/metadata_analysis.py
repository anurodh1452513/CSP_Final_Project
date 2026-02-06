"""
METADATA FORENSIC ANALYSIS ENGINE

Analyzes EXIF, software tags, color profiles, and generator signatures.
Part of multi-witness forensic evidence hierarchy.

This module provides METADATA_SCORE (0-30) for the forensic fusion engine.
"""

import logging
from typing import Dict, Optional, Any

logger = logging.getLogger("dcats.metadata_analysis")

# ════════════════════════════════════════════════════════════════════════════
# AI GENERATOR SOFTWARE SIGNATURES
# ════════════════════════════════════════════════════════════════════════════

AI_GENERATOR_SOFTWARE = {
    # Diffusion-based generators
    "stable diffusion": 30,
    "comfyui": 30,
    "automatic1111": 30,
    "webui": 25,
    "invokeai": 28,
    "diffusers": 28,
    
    # GAN & other generators
    "artbreeder": 30,
    "nightcafe": 30,
    "dream": 25,
    "deepdream": 30,
    
    # Platform-specific
    "midjourney": 30,
    "dalle": 30,
    "firefly": 25,
    
    # Model indicators
    "latent": 20,
    "vae": 15,
    "unet": 15,
    "ddim": 20,
}

REAL_CAMERA_SOFTWARE = {
    # Professional cameras
    "adobe lightroom": 10,
    "adobe photoshop": 5,  # Can edit, but base is real
    "capture one": 8,
    "darktable": 8,
    "rawtherapee": 8,
    
    # Camera manufacturer software
    "canon": 8,
    "nikon": 8,
    "sony": 8,
    "fujifilm": 8,
    "panasonic": 8,
    
    # Phone cameras
    "heic": 8,
    "heif": 8,
}

SUSPICIOUS_COLOR_PROFILES = {
    "srgb": 5,      # Common in screenshots
    "generic": 8,   # Unusual
    "none": 12,     # Stripped metadata
    "untagged": 12, # No ICC profile = suspicious
}

# ════════════════════════════════════════════════════════════════════════════
# METADATA ANALYSIS FUNCTIONS
# ════════════════════════════════════════════════════════════════════════════

def analyze_software_field(software: Optional[str]) -> Dict[str, Any]:
    """
    Analyze SOFTWARE EXIF field for AI generation indicators.
    
    Returns:
        {
            "software_type": "ai_generator" | "real_camera" | "editor" | "unknown",
            "score": 0-30,
            "detected_software": str,
            "confidence": "high" | "medium" | "low"
        }
    """
    if not software:
        return {
            "software_type": "unknown",
            "score": 0,
            "detected_software": None,
            "confidence": "low",
            "evidence": "No software field present"
        }
    
    software_lower = software.lower()
    
    # Check for AI generator software
    for gen_software, score in AI_GENERATOR_SOFTWARE.items():
        if gen_software in software_lower:
            return {
                "software_type": "ai_generator",
                "score": score,
                "detected_software": gen_software,
                "confidence": "high",
                "evidence": f"AI generator detected: {gen_software}"
            }
    
    # Check for real camera software
    for camera_software, score in REAL_CAMERA_SOFTWARE.items():
        if camera_software in software_lower:
            return {
                "software_type": "real_camera",
                "score": -score,  # Negative = evidence of real camera
                "detected_software": camera_software,
                "confidence": "high",
                "evidence": f"Real camera software detected: {camera_software}"
            }
    
    return {
        "software_type": "unknown",
        "score": 0,
        "detected_software": software,
        "confidence": "low",
        "evidence": f"Unknown software: {software}"
    }


def analyze_color_profile(color_profile: Optional[str]) -> Dict[str, Any]:
    """
    Analyze color profile for AI generation indicators.
    Unusual or missing profiles suggest synthetic/edited content.
    """
    if not color_profile:
        return {
            "profile_type": "missing",
            "score": 8,
            "confidence": "medium",
            "evidence": "Color profile not present (suspicious)"
        }
    
    profile_lower = color_profile.lower()
    
    for profile, score in SUSPICIOUS_COLOR_PROFILES.items():
        if profile in profile_lower:
            return {
                "profile_type": profile,
                "score": score,
                "confidence": "medium",
                "evidence": f"Suspicious color profile: {profile}"
            }
    
    return {
        "profile_type": profile_lower,
        "score": 0,
        "confidence": "low",
        "evidence": f"Standard color profile: {profile_lower}"
    }


def analyze_png_text_chunks(png_metadata: Optional[Dict[str, str]]) -> Dict[str, Any]:
    """
    Analyze PNG text chunks for generator signatures.
    PNG files can embed software/generator info.
    """
    if not png_metadata:
        return {
            "has_ai_chunks": False,
            "score": 0,
            "evidence": "No PNG metadata"
        }
    
    metadata_text = " ".join(str(v).lower() for v in png_metadata.values())
    
    # Check for AI generator tags
    for gen_software in AI_GENERATOR_SOFTWARE.keys():
        if gen_software in metadata_text:
            return {
                "has_ai_chunks": True,
                "score": 25,
                "detected_tag": gen_software,
                "evidence": f"AI generator tag in PNG metadata: {gen_software}"
            }
    
    return {
        "has_ai_chunks": False,
        "score": 0,
        "evidence": "No AI generator tags in PNG metadata"
    }


def analyze_exif_completeness(exif_data: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Analyze EXIF completeness as evidence of real camera.
    Real cameras produce detailed EXIF; AI images have none or fake EXIF.
    """
    if not exif_data:
        return {
            "completeness_score": 0,
            "is_real_camera_exif": False,
            "evidence": "No EXIF data present"
        }
    
    exif_lower = {k.lower(): v for k, v in exif_data.items()}
    
    # Check for real camera indicators
    real_camera_indicators = [
        "datetimeoriginal" in exif_lower or "datetime" in exif_lower,
        "gpslat" in exif_lower or "gpslongitude" in exif_lower,
        "camera" in exif_lower or "make" in exif_lower,
        "exposuretime" in exif_lower or "fnumber" in exif_lower,
        "iso" in exif_lower or "isospeed" in exif_lower,
    ]
    
    real_count = sum(real_camera_indicators)
    completeness = (real_count / len(real_camera_indicators)) * 100
    
    is_real_camera = real_count >= 3  # At least 3 real camera indicators
    
    return {
        "completeness_score": completeness,
        "is_real_camera_exif": is_real_camera,
        "indicators_present": real_count,
        "evidence": f"EXIF completeness: {completeness:.0f}% ({real_count}/5 indicators)"
    }


def compute_metadata_score(metadata_input: Dict[str, Any]) -> Dict[str, Any]:
    """
    Compute METADATA_SCORE (0-30) from all available metadata.
    
    This is the second witness in the forensic evidence hierarchy.
    
    Input structure:
        {
            "software": str,
            "color_profile": str,
            "png_chunks": dict,
            "exif_data": dict
        }
    
    Returns:
        {
            "metadata_score": 0-30,
            "indicators": [...],
            "primary_indicator": str,
            "evidence_type": "ai_generator" | "real_camera" | "mixed" | "unknown"
        }
    """
    indicators = []
    ai_score_sum = 0
    real_camera_score_sum = 0
    
    # Analyze software field (strongest metadata signal)
    software = metadata_input.get("software")
    if software:
        software_result = analyze_software_field(software)
        if software_result["score"] != 0:
            indicators.append({
                "indicator": "software",
                "score": software_result["score"],
                "evidence": software_result["evidence"]
            })
            if software_result["score"] > 0:
                ai_score_sum += abs(software_result["score"])
            else:
                real_camera_score_sum += abs(software_result["score"])
    
    # Analyze color profile
    color_profile = metadata_input.get("color_profile")
    if color_profile:
        profile_result = analyze_color_profile(color_profile)
        if profile_result["score"] > 0:
            indicators.append({
                "indicator": "color_profile",
                "score": profile_result["score"],
                "evidence": profile_result["evidence"]
            })
            ai_score_sum += profile_result["score"]
    
    # Analyze PNG text chunks
    png_chunks = metadata_input.get("png_chunks")
    if png_chunks:
        png_result = analyze_png_text_chunks(png_chunks)
        if png_result["score"] > 0:
            indicators.append({
                "indicator": "png_metadata",
                "score": png_result["score"],
                "evidence": png_result["evidence"]
            })
            ai_score_sum += png_result["score"]
    
    # Analyze EXIF completeness
    exif_data = metadata_input.get("exif_data")
    if exif_data:
        exif_result = analyze_exif_completeness(exif_data)
        if exif_result["is_real_camera_exif"]:
            # Real camera EXIF reduces AI score
            real_camera_score_sum += exif_result["completeness_score"]
            indicators.append({
                "indicator": "exif_completeness",
                "score": -exif_result["completeness_score"] * 0.3,  # Max -9 points
                "evidence": exif_result["evidence"]
            })
    
    # Compute final metadata score (capped at 0-30)
    metadata_score = ai_score_sum - real_camera_score_sum
    metadata_score = max(0, min(metadata_score, 30))
    
    # Determine evidence type
    if ai_score_sum > real_camera_score_sum:
        evidence_type = "ai_generator"
    elif real_camera_score_sum > ai_score_sum:
        evidence_type = "real_camera"
    elif ai_score_sum > 0:
        evidence_type = "mixed"
    else:
        evidence_type = "unknown"
    
    # Identify primary indicator
    primary_indicator = None
    if indicators:
        primary_indicator = max(indicators, key=lambda x: abs(x["score"]))["indicator"]
    
    return {
        "metadata_score": metadata_score,
        "indicators": indicators,
        "primary_indicator": primary_indicator,
        "evidence_type": evidence_type
    }


def get_metadata_evidence(raw_metadata: Dict[str, Any]) -> Dict[str, Any]:
    """
    Extract metadata evidence for forensic fusion engine.
    
    Integrates with existing forensic utils.
    """
    result = compute_metadata_score(raw_metadata)
    
    return {
        "metadata_score": result["metadata_score"],
        "metadata_indicators": result["indicators"],
        "metadata_evidence_type": result["evidence_type"]
    }



