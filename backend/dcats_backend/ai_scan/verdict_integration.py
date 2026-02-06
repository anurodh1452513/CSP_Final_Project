"""
VerdictIntegration - Functions for integrating verdict results with scans

CRITICAL: Perceptual Hash Identity Check is the HIGHEST PRIORITY
If a hash match is found with a locked verdict, return immediately without
any further analysis. This prevents verdict override through content manipulation.
"""

from typing import Dict, Any, Optional
import logging
from .verdict_engine import decide_verdict, AnalysisInput, VerdictResult, detect_ai_platform, has_valid_c2pa

logger = logging.getLogger(__name__)

# Import perceptual hashing module
try:
    from forensics.hash_fingerprint import (
        generate_fingerprint,
        is_same_image,
        should_lock_verdict
    )
    HASH_MODULE_AVAILABLE = True
except ImportError as e:
    logger.warning(f"Perceptual hashing module not available: {e}")
    HASH_MODULE_AVAILABLE = False


def detect_platform_from_metadata(metadata: Dict[str, Any]) -> Optional[str]:
    """
    Detect AI platform from metadata.

    Args:
        metadata: Metadata dictionary

    Returns:
        Platform name or None
    """
    if not metadata:
        return None

    meta_str = str(metadata).lower()

    # Check for known AI platforms
    platforms = {
        'gemini': ['gemini', 'google generative ai'],
        'dall-e': ['dall-e', 'dalle', 'openai'],
        'midjourney': ['midjourney'],
        'stablediffusion': ['stable diffusion', 'stablediffusion'],
        'microsoft': ['microsoft designer', 'bing image'],
    }

    for platform, keywords in platforms.items():
        for keyword in keywords:
            if keyword in meta_str:
                return platform

    return None


def decide_verdict_from_scan(scan_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Decide verdict based on scan data using the comprehensive verdict engine.
    
    PRIORITY ORDER (CRITICAL - DO NOT REORDER):
    🔒 1. PERCEPTUAL HASH IDENTITY CHECK (HIGHEST PRIORITY)
       - If hash match found with locked verdict → Return immediately
       - NO further analysis performed
       - Prevents verdict override through manipulation
    
    2. C2PA / AI Disclosure
    3. Camera Provenance
    4. Neural Signals
    5. Forensic Default

    Args:
        scan_data: Dictionary containing scan results and metadata

    Returns:
        Verdict dictionary with comprehensive analysis
    """
    
    # ═══════════════════════════════════════════════════════════════════════
    # 🔒 STEP 0: PERCEPTUAL HASH IDENTITY CHECK (HIGHEST PRIORITY)
    # ═══════════════════════════════════════════════════════════════════════
    
    file_path = scan_data.get("file_path")
    import os
    
    # Check valid image extension before fingerprinting
    # Only fingerprint supported image types to prevent PIL.Image.open errors on HTML/Text/Binary
    valid_image_exts = {'.jpg', '.jpeg', '.png', '.webp', '.bmp', '.tiff'}
    ext = os.path.splitext(file_path)[1].lower() if file_path else ""
    
    if HASH_MODULE_AVAILABLE and file_path and ext in valid_image_exts:
        try:
            # Generate perceptual fingerprint for uploaded file
            fingerprint = generate_fingerprint(file_path)
            logger.info(f"Generated perceptual fingerprint: pHash={fingerprint['phash'][:8]}...")
            
            # Query database for existing scans with locked verdicts
            from scans.models import Scan
            
            locked_scans = Scan.objects.filter(
                verdict_locked=True,
                perceptual_hash_phash__isnull=False
            ).exclude(
                perceptual_hash_phash=''
            ).values(
                'id',
                'perceptual_hash_phash',
                'perceptual_hash_ahash',
                'perceptual_hash_dhash',
                'tutor_verdict',
                'verdict_locked',
                'tutor_reason',
                'tutor_confidence'
            )
            
            # Check each locked scan for hash match
            for locked_scan in locked_scans:
                is_match, distances, confidence = is_same_image(
                    fingerprint['phash'],
                    locked_scan['perceptual_hash_phash'],
                    fingerprint.get('ahash'),
                    locked_scan.get('perceptual_hash_ahash'),
                    fingerprint.get('dhash'),
                    locked_scan.get('perceptual_hash_dhash')
                )
                
                if is_match:
                    # 🔒 HASH MATCH FOUND - REINFORCE ORIGINAL VERDICT
                    # CRITICAL: Hash matching ONLY reinforces, NEVER flips verdicts
                    # Real image → screenshot → reupload = STILL AUTHENTIC
                    # AI image → screenshot → reupload = STILL AI_GENERATED
                    
                    original_verdict = locked_scan['tutor_verdict']
                    
                    # Convert numpy int64 to native Python int for JSON serialization
                    distances_serializable = {
                        k: int(v) if hasattr(v, 'item') else v 
                        for k, v in distances.items()
                    }
                    
                    logger.warning(
                        f"🔒 PERCEPTUAL HASH MATCH DETECTED! "
                        f"Matched with Scan #{locked_scan['id']}. "
                        f"Original Verdict: {original_verdict}, "
                        f"Confidence: {confidence}, "
                        f"Distances: {distances_serializable}"
                    )
                    
                    # Build reinforcement reason based on original verdict
                    if original_verdict == "AUTHENTIC":
                        reason = (
                            f"[HASH IDENTITY LOCK] Matched known real-world content (Scan #{locked_scan['id']}). "
                            f"Visual fingerprint confirms this is the same authentic content despite transformations "
                            f"(screenshot, resize, rename, reupload). Content remains AUTHENTIC."
                        )
                    else:  # AI_GENERATED
                        reason = (
                            f"[HASH IDENTITY LOCK] Matched known AI-generated content (Scan #{locked_scan['id']}). "
                            f"Visual fingerprint confirms this is the same AI content despite transformations "
                            f"(screenshot, resize, rename, reupload). Content remains AI_GENERATED."
                        )
                    
                    return {
                        "verdict": original_verdict,
                        "color": "red" if original_verdict == "AI_GENERATED" else "green",
                        "reason": reason,
                        "confidence": locked_scan['tutor_confidence'],
                        "scenario": "HASH_LOCK",
                        "locked": True,
                        "hash_match": True,
                        "matched_scan_id": locked_scan['id'],
                        "hash_confidence": confidence,
                        "hash_distances": distances_serializable,
                        "fingerprint": fingerprint,  # Store for this scan
                        "forensic_markers": {
                            "hash_identity_verified": True,
                            "original_verdict_preserved": True,
                            "transformation_resistant": True,
                            "hash_reinforcement_only": True
                        }
                    }
            
            # No hash match found - store fingerprint for future matching
            logger.info("No hash match found. Proceeding with full forensic analysis.")
            scan_data['fingerprint'] = fingerprint
            
        except Exception as e:
            logger.error(f"Perceptual hash check failed: {e}. Proceeding with normal analysis.")
    
    # ═══════════════════════════════════════════════════════════════════════
    # STEP 1: Continue with normal verdict logic if no hash match
    # ═══════════════════════════════════════════════════════════════════════
    
    # Extract data from scan_data
    metadata = scan_data.get("metadata", {})
    metadata_str = scan_data.get("metadata_str", "")
    neural_confidence = scan_data.get("neural_confidence", 0.0)
    is_screenshot = scan_data.get("is_screenshot", False)

    # Check for C2PA manifest - handle both nested and flat structures
    c2pa_data = metadata.get("c2pa", {}) or {}
    # If c2pa is empty, check for C2PA fields directly in metadata with case-insensitive search
    if not c2pa_data:
        c2pa_fields = {}
        # standard c2pa keys (lowercase for comparison)
        c2pa_prefixes = ('actions', 'claim', 'validationresults', 'activemanifest', 'c2pa', 'manifest')
        
        for key, value in metadata.items():
            if key.lower().startswith(c2pa_prefixes):
                c2pa_fields[key] = value
        c2pa_data = c2pa_fields
    c2pa_present, c2pa_ai_claim = has_valid_c2pa(c2pa_data)

    # Check for known AI platform (feature-based detection)
    known_ai_source = detect_ai_platform(metadata)

    # 🚨 FILENAME FORENSICS: Check for explicit AI labels in filename
    # If the file identifies itself as AI-generated, believe it (Positive Proof)
    if not known_ai_source and file_path:
        filename_lower = os.path.basename(file_path).lower()
        ai_keywords = [
            'ai-generated', 'ai_generated', 'generated-by-ai', 'generated_by_ai',
            'dall-e', 'dalle', 'midjourney', 'stable-diffusion', 'stablediffusion',
            'synthetic', 'artificial-intelligence', 'google-gemini', 'chatgpt'
        ]
        if any(kw in filename_lower for kw in ai_keywords):
            known_ai_source = True
            logger.warning(f"Forensic Keyword Match: Filename '{filename_lower}' indicates AI origin.")

    # 🚨 FORENSIC-GRADE CAMERA PROOF CHECK (STRICT)
    # AUTHENTIC requires POSITIVE PROOF of camera capture, including:
    # 1. Camera make/model (not "Unknown")
    # 2. Valid EXIF pipeline markers
    # 3. Sensor evidence (Bayer pattern, PRNU, etc.) OR GPS+timestamp
    
    # Extract camera evidence
    camera_model = metadata.get("camera_model") or metadata.get("Model") or metadata.get("camera") or metadata.get("model") or ""
    camera_make = metadata.get("Make") or metadata.get("make") or ""
    software = metadata.get("Software") or metadata.get("software") or ""
    has_exif = metadata.get("has_exif", False)
    has_gps = bool(
        metadata.get("has_gps", False) or
        metadata.get("GPSLatitude") or
        metadata.get("GPSLongitude")
    )
    has_timestamp = bool(
        metadata.get("DateTimeOriginal") or
        metadata.get("DateTime") or
        metadata.get("CreateDate")
    )
    
    # Known capture software that indicates real capture (not AI generation)
    known_capture_software = [
        "windows", "android", "ios", "iphone", "samsung", "huawei", "xiaomi",
        "pixel", "oneplus", "oppo", "vivo", "realme", "motorola", "lg",
        "sony", "nokia", "asus", "htc", "lenovo", "google", "apple",
        "camera", "webcam", "capture", "photo", "snapseed", "lightroom"
    ]
    software_lower = software.lower()
    is_capture_software = any(sw in software_lower for sw in known_capture_software)
    
    # Sensor evidence
    has_bayer = metadata.get("has_bayer_pattern", False) or metadata.get("bayer_pattern", False)
    has_sensor_noise = metadata.get("has_sensor_noise", False)
    
    # Camera proof validation
    has_camera_info = bool(
        camera_model and 
        camera_model.strip() not in ["", "Unknown", "None", "unknown", "N/A"] and
        camera_model.lower() not in ["screenshot", "snip", "capture"]
    )
    
    has_camera_make = bool(
        camera_make and 
        camera_make.strip() not in ["", "Unknown", "None", "unknown", "N/A"]
    )
    
    # STRICT CAMERA VERIFICATION:
    # Requires camera metadata (make/model) + sensor evidence OR GPS+timestamp
    # OR known capture software (Windows, Android, iOS) + GPS+timestamp
    real_camera_verified = (
        (has_camera_info and has_camera_make and (has_bayer or has_sensor_noise or (has_gps and has_timestamp))) or
        (is_capture_software and has_gps and has_timestamp)  # NEW: Accept capture software + GPS + timestamp
    )
    
    # GPS + Timestamp verification (for laptop cameras without full sensor data)
    # Also accept known capture software as camera indicator
    gps_timestamp_verified = bool(
        has_gps and has_timestamp and not is_screenshot and
        (has_camera_info or has_camera_make or is_capture_software)
    )
    
    # Check if metadata exists at all
    has_metadata = bool(metadata and len(metadata) > 0)
    missing_metadata = not has_metadata or not has_exif
    
    # Check for social media markers (metadata stripped)
    metadata_lower = str(metadata).lower() + metadata_str.lower()
    is_social_media_upload = any(marker in metadata_lower for marker in [
        "whatsapp", "facebook", "instagram", "telegram", "twitter", "tiktok",
        "snapchat", "discord", "messenger", "downloaded", "saved from"
    ])
    
    # Create analysis input for verdict engine
    analysis_input = AnalysisInput(
        # AI evidence
        c2pa_present=c2pa_present,
        c2pa_ai_claim=c2pa_ai_claim,
        c2pa_ai_verified=c2pa_ai_claim,  # If C2PA claims AI, it's verified
        known_ai_source=known_ai_source,
        ai_platform_signature_verified=known_ai_source,
        neural_confidence=neural_confidence,
        
        # Camera evidence - include capture software as valid EXIF pipeline indicator
        real_camera_verified=real_camera_verified,
        genuine_exif_pipeline=(has_camera_info or is_capture_software) and (has_exif or (has_gps and has_timestamp)),
        bayer_pattern_consistent=has_bayer,
        has_gps_coordinates=bool(has_gps),
        has_capture_timestamp=bool(has_timestamp),
        
        # Provenance blockers
        is_screenshot=is_screenshot,
        metadata_stripped=missing_metadata or is_social_media_upload,
        missing_exif=not has_exif,
        downloaded_content=is_social_media_upload,
        reencoded="recompress" in metadata_lower or "convert" in metadata_lower,
    )

    # Get verdict from engine
    verdict_result = decide_verdict(analysis_input)

    # Handle case where verdict engine returns None (MUST default to AI_GENERATED per forensic requirements)
    if verdict_result is None:
        from .verdicts import Verdict
        from .verdict_engine import VerdictColor
        verdict_result = VerdictResult(
            verdict=Verdict.AI_GENERATED,  # Changed from AUTHENTIC to AI_GENERATED
            color=VerdictColor.RED,  # Changed from YELLOW to RED
            reason="Verdict engine error. Forensic requirement: cannot prove human origin → AI_GENERATED (safe default).",
            confidence=0.0
        )

    # Detect platform for additional context
    detected_platform = detect_platform_from_metadata(metadata)

    # Build comprehensive response
    response = {
        "verdict": verdict_result.verdict,
        "color": verdict_result.color.value if hasattr(verdict_result.color, 'value') else verdict_result.color,
        "reason": verdict_result.reason,
        "confidence": neural_confidence,
        "scenario": getattr(verdict_result, 'scenario', 'UNKNOWN'),
        "platform_detected": detected_platform,
        "forensic_markers": {
            "has_bayer_pattern": real_camera_verified,
            "has_sensor_noise": real_camera_verified,
            "has_camera_pipeline": real_camera_verified,
            "has_diffusion_artifacts": neural_confidence > 0.8,
        },
        "c2pa_present": c2pa_present,
        "c2pa_ai_claim": c2pa_ai_claim,
        "known_ai_source": known_ai_source,
        "real_camera_verified": real_camera_verified,
    }
    
    # ═══════════════════════════════════════════════════════════════════════
    # 🔒 STEP 2: DETERMINE IF VERDICT SHOULD BE LOCKED
    # ═══════════════════════════════════════════════════════════════════════
    
    if HASH_MODULE_AVAILABLE and 'fingerprint' in scan_data:
        # Prepare evidence dict for lock decision
        evidence = {
            "c2pa_ai_verified": c2pa_ai_claim,
            "known_ai_source": bool(known_ai_source),
            "ai_platform_signature_verified": bool(known_ai_source),
            "neural_confidence": neural_confidence,
            "has_diffusion_artifacts": neural_confidence > 0.8,
            "real_camera_verified": real_camera_verified,
            "bayer_pattern_consistent": has_bayer,
            "genuine_exif_pipeline": (has_camera_info or is_capture_software) and (has_exif or (has_gps and has_timestamp)),
        }
        
        # Determine if this verdict should be locked
        should_lock = should_lock_verdict(response["verdict"], evidence)
        
        if should_lock:
            logger.info(
                f"🔒 Verdict will be LOCKED: {response['verdict']}. "
                f"Evidence strength qualifies for permanent lock."
            )
            response["verdict_locked"] = True
            response["fingerprint"] = scan_data['fingerprint']
        else:
            logger.info(
                f"Verdict will NOT be locked: {response['verdict']}. "
                f"Evidence not strong enough for permanent lock."
            )
            response["verdict_locked"] = False
            response["fingerprint"] = scan_data['fingerprint']
    else:
        response["verdict_locked"] = False

    return response


def update_scan_with_verdict(scan_obj: Any, verdict_data: Dict[str, Any]) -> None:
    """
    Update scan object with verdict data.
    
    Args:
        scan_obj: Scan object to update
        verdict_data: Verdict data dictionary
    """
    if hasattr(scan_obj, 'verdict'):
        # Enforce binary verdict through verdict_gate - no fallbacks
        from ai_scan.verdict_gate import enforce_public_verdict
        verdict = verdict_data.get('verdict')
        if not verdict:
            raise ValueError("Cannot update scan without verdict from verdict_engine")
        scan_obj.verdict = enforce_public_verdict(verdict)
    if hasattr(scan_obj, 'confidence'):
        scan_obj.confidence = verdict_data.get('confidence', 0.0)



