"""
Perceptual Hashing Module - Content Identity Tracking

This module provides forensic-grade image fingerprinting using perceptual hashes
that survive content transformations (rename, resize, screenshot, reupload).

Purpose:
- Permanently track AI-generated content across platforms
- Prevent verdict override through content manipulation
- Detect duplicate/modified uploads with high accuracy

Hash Types:
- pHash (Perceptual Hash): Robust to minor edits, compression, rotation
- aHash (Average Hash): Simple similarity, baseline comparison
- dHash (Difference Hash): Fast comparison, gradient-based, detects crops

Critical Rule:
Once content is identified via hash match, the original verdict is LOCKED
and cannot be overridden by subsequent scans.
"""

from PIL import Image
import imagehash
import logging

logger = logging.getLogger(__name__)

# Forensic-grade thresholds (screenshot-safe)
PHASH_THRESHOLD = 12  # Hamming distance for pHash matching (screenshot-safe)
AHASH_THRESHOLD = 10  # Hamming distance for aHash matching (screenshot-safe)
DHASH_THRESHOLD = 10  # Hamming distance for dHash matching (screenshot-safe)


def generate_fingerprint(image_path):
    """
    Generate perceptual hashes for an image file.
    
    These hashes create a visual fingerprint that survives:
    - File renaming
    - Format conversion (PNG → JPG → WEBP)
    - Resizing/scaling
    - Compression/reencoding
    - Screenshots
    - Minor edits (crop, filter, brightness adjustment)
    
    Args:
        image_path (str): Path to the image file
        
    Returns:
        dict: Dictionary containing pHash, aHash, and dHash as strings
        {
            "phash": "ffab2391c0d1...",
            "ahash": "3c7e1f8a2b4d...",
            "dhash": "8f2a6c1d9e3b..."
        }
        
    Raises:
        Exception: If image cannot be opened or processed
    """
    try:
        img = Image.open(image_path).convert("RGB")
        
        # Generate all three hash types for maximum accuracy
        phash = str(imagehash.phash(img))
        ahash = str(imagehash.average_hash(img))
        dhash = str(imagehash.dhash(img))
        
        logger.debug(f"Generated fingerprint for {image_path}: pHash={phash[:8]}...")
        
        return {
            "phash": phash,
            "ahash": ahash,
            "dhash": dhash,
        }
    except Exception as e:
        logger.error(f"Failed to generate fingerprint for {image_path}: {e}")
        raise


def hamming_distance(hash1, hash2):
    """
    Calculate Hamming distance between two perceptual hashes.
    
    Hamming distance measures how many bits differ between two hashes.
    Lower distance = more similar images.
    
    Thresholds:
    - Distance 0-5: Identical or near-identical
    - Distance 6-10: Very similar (same content, minor edits)
    - Distance 11-15: Similar (same content, moderate edits)
    - Distance >15: Different content
    
    Args:
        hash1 (str): First hash (hex string)
        hash2 (str): Second hash (hex string)
        
    Returns:
        int: Hamming distance between the hashes
    """
    try:
        h1 = imagehash.hex_to_hash(hash1)
        h2 = imagehash.hex_to_hash(hash2)
        distance = abs(h1 - h2)
        return distance
    except Exception as e:
        logger.error(f"Failed to calculate Hamming distance: {e}")
        return 999  # Return high value on error to prevent false matches


def is_same_image(phash_a, phash_b, ahash_a=None, ahash_b=None, dhash_a=None, dhash_b=None):
    """
    Determine if two images are the same based on perceptual hash comparison.
    
    Uses multi-hash voting: if ANY hash type indicates a match, images are
    considered the same (prevents evasion through specific transformations).
    
    Args:
        phash_a (str): pHash of first image
        phash_b (str): pHash of second image
        ahash_a (str, optional): aHash of first image
        ahash_b (str, optional): aHash of second image
        dhash_a (str, optional): dHash of first image
        dhash_b (str, optional): dHash of second image
        
    Returns:
        tuple: (is_match: bool, distances: dict, confidence: str)
        
    Example:
        >>> is_same_image("ffab2391...", "ffab2391...")
        (True, {'phash': 1, 'ahash': 3, 'dhash': 2}, 'STRONG')
    """
    distances = {}
    match = False
    confidence = "NONE"
    
    # Primary check: pHash (most robust)
    phash_dist = hamming_distance(phash_a, phash_b)
    distances['phash'] = phash_dist
    
    if phash_dist <= PHASH_THRESHOLD:
        match = True
        confidence = "STRONG" if phash_dist <= 5 else "HIGH"
    
    # Secondary checks: aHash and dHash (optional but improves accuracy)
    if ahash_a and ahash_b:
        ahash_dist = hamming_distance(ahash_a, ahash_b)
        distances['ahash'] = ahash_dist
        if ahash_dist <= AHASH_THRESHOLD:
            match = True
            confidence = "STRONG" if ahash_dist <= 5 else "HIGH"
    
    if dhash_a and dhash_b:
        dhash_dist = hamming_distance(dhash_a, dhash_b)
        distances['dhash'] = dhash_dist
        if dhash_dist <= DHASH_THRESHOLD:
            match = True
            confidence = "STRONG" if dhash_dist <= 5 else "HIGH"
    
    # Log matching results
    if match:
        logger.info(f"Hash match detected: {confidence} confidence, distances={distances}")
    
    return match, distances, confidence


def compare_with_database(new_fingerprint, database_records):
    """
    Compare new image fingerprint against all stored records.
    
    This function implements the HIGHEST PRIORITY check in the verdict system:
    If a hash match is found with a locked verdict, that verdict is returned
    immediately without any further analysis.
    
    Args:
        new_fingerprint (dict): Fingerprint from generate_fingerprint()
        database_records (list): List of dicts with 'phash', 'ahash', 'dhash', 
                                 'verdict', 'verdict_locked' fields
                                 
    Returns:
        dict or None: Matched record if found, None otherwise
        {
            "match_found": True,
            "matched_record": {...original database record...},
            "distances": {"phash": 3, "ahash": 5, "dhash": 4},
            "confidence": "STRONG"
        }
    """
    for record in database_records:
        if not record.get("phash"):
            continue  # Skip records without hashes
        
        # Check if this is the same image
        is_match, distances, confidence = is_same_image(
            new_fingerprint["phash"],
            record["phash"],
            new_fingerprint.get("ahash"),
            record.get("ahash"),
            new_fingerprint.get("dhash"),
            record.get("dhash")
        )
        
        if is_match:
            logger.warning(
                f"Hash match found! Original verdict: {record.get('verdict')}, "
                f"Locked: {record.get('verdict_locked')}, "
                f"Confidence: {confidence}, "
                f"Distances: {distances}"
            )
            
            return {
                "match_found": True,
                "matched_record": record,
                "distances": distances,
                "confidence": confidence
            }
    
    return None


def should_lock_verdict(verdict, evidence):
    """
    Determine if a verdict should be locked based on evidence strength.
    
    🔐 CRITICAL RULE: Hashing is ONLY for content linking, NOT for verdict flipping.
    Hash matching reinforces the original verdict, never overrides it.
    
    Locking Rules:
    - AI_GENERATED: Lock when strong evidence exists
      (C2PA AI claim, platform signature, neural >85%, diffusion artifacts)
    - AUTHENTIC: Lock when camera sensor proof exists
      (Bayer pattern + camera EXIF + GPS/timestamp)
    
    Args:
        verdict (str): "AI_GENERATED" or "AUTHENTIC"
        evidence (dict): Dictionary of evidence markers
        
    Returns:
        bool: True if verdict should be locked and hashes stored
    """
    if verdict == "AI_GENERATED":
        # Lock if any strong AI evidence exists
        strong_ai_evidence = [
            evidence.get("c2pa_ai_verified"),
            evidence.get("known_ai_source"),
            evidence.get("ai_platform_signature_verified"),
            evidence.get("neural_confidence", 0) >= 0.85,
            evidence.get("has_diffusion_artifacts"),
        ]
        return any(strong_ai_evidence)
    
    elif verdict == "AUTHENTIC":
        # Only lock if camera sensor proof exists
        camera_proof = [
            evidence.get("real_camera_verified"),
            evidence.get("bayer_pattern_consistent"),
            evidence.get("genuine_exif_pipeline"),
        ]
        return any(camera_proof)
    
    return False
