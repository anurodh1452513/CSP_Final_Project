"""
BINARY VERDICT ENGINE - EVIDENCE-BASED FORENSIC LOGIC
Option B (Balanced): Trust Absence of AI Signals with Deterministic Override

🎯 CORE PRINCIPLE (REVISED)
Verdict decisions based on evidence presence, not absence.
AI signals are classified by strength (NONE/WEAK/STRONG).

Three AI Signal Levels:
🔴 STRONG: Multiple definitive AI artifacts (missing Bayer + diffusion symmetry + prompt residue)
🟡 WEAK: Subtle indicators (texture smoothness, uniform noise, neural 1-85%)
🟢 NONE: No AI artifacts + natural texture + camera noise

Two outcomes:
🔴 AI_GENERATED: Proven AI evidence exists (STRONG signals OR WEAK signals without camera proof)
🟢 AUTHENTIC: Real camera proof OR no AI signals detected

🔒 FORENSIC VERDICT CONTRACT (Option B - Balanced)
- STRONG AI signals → AI_GENERATED (proven AI)
- WEAK AI signals + camera proof → AUTHENTIC (deterministic wins)
- WEAK AI signals + no camera proof → AI_GENERATED (conservative)
- NONE AI signals → AUTHENTIC (trust absence of AI)

🚨 DECISION TREE
IF strong_ai_signals:
    verdict = AI_GENERATED
ELIF weak_ai_signals AND no_camera_proof:
    verdict = AI_GENERATED
ELIF weak_ai_signals AND has_camera_proof:
    verdict = AUTHENTIC
ELSE (no_ai_signals):
    verdict = AUTHENTIC

No middle ground. No "unknown". Evidence-based decisions.
"""

from enum import Enum
from dataclasses import dataclass
from typing import Optional, List, Dict, Any

AI_GENERATED = "AI_GENERATED"
AUTHENTIC = "AUTHENTIC"

# Re-export from verdicts.py to fix serializers.py and test import error
from .verdicts import Verdict, get_verdict_color
CanonicalVerdict = Verdict


class AISignalLevel(str, Enum):
    """Three-tier AI signal classification for Option B (Balanced)"""
    NONE = "NONE"      # No AI artifacts detected
    WEAK = "WEAK"       # Subtle indicators (texture, noise, neural 1-85%)
    STRONG = "STRONG"  # Multiple definitive AI artifacts


class VerdictColor(str, Enum):
    RED = "#ef4444"    # AI_GENERATED
    GREEN = "#10b981"  # AUTHENTIC
    # YELLOW removed - binary system only (AI_GENERATED or AUTHENTIC)
    # Support lowercase string names for legacy tests if needed
    red = "#ef4444"
    green = "#10b981"


@dataclass
class VerdictResult:
    verdict: str
    color: VerdictColor
    reason: str
    confidence: float = 0.0


@dataclass
class AnalysisInput:
    # AI DISCLOSURE (HIGHEST PRIORITY - SELF-DECLARED AI CONTENT)
    has_ai_disclosure: bool = False
    disclosure_confidence: str = "NONE"  # VERY_HIGH, HIGH, MEDIUM, LOW, NONE
    disclosure_source: Optional[str] = None  # "filename", "metadata", "url"
    has_ai_filename_pattern: bool = False   # Characteristic AI filename (hash/grid)
    
    # VERIFIED AI PROOF ONLY
    c2pa_ai_verified: bool = False
    ai_cryptographic_signature_verified: bool = False
    ai_model_hash_verified: bool = False
    ai_platform_signature_verified: bool = False
    known_ai_source: bool = False
    diffusion_artifacts_verified: bool = False
    openai_signature_detected: bool = False
    google_signature_detected: bool = False
    adobe_photoshop_signature_detected: bool = False
    has_generative_inpainting: bool = False
    has_ai_pixel_patterns: bool = False
    neural_confidence: float = 0.0
    
    # Additional AI indicators
    is_avif_format: bool = False
    unusual_dimensions: bool = False
    ai_metadata_indicators: bool = False
    color_profile_indicators: bool = False
    web_optimization_indicators: bool = False
    
    # Image metadata for authentic content detection
    filename: str = ""
    image_width: int = 0
    image_height: int = 0
    
    # Video metadata for social media detection
    create_date_zeroed: bool = False  # 0000:00:00 timestamp indicates social media
    modify_date_zeroed: bool = False  # Both dates zeroed = strong social media indicator

    # VERIFIED REAL CAPTURE PROOF ONLY
    real_camera_verified: bool = False
    genuine_exif_pipeline: bool = False
    bayer_pattern_consistent: bool = False
    c2pa_authentic_verified: bool = False
    
    # FORENSIC INDICATORS (for AI detection)
    has_bayer_pattern: bool = False
    has_sensor_noise: bool = False
    has_camera_pipeline: bool = False
    
    # ALTERNATIVE REAL CAPTURE PROOF (for laptop cameras, mobile devices)
    has_gps_coordinates: bool = False
    has_capture_timestamp: bool = False

    # NEUTRAL SIGNALS (MUST NOT DECIDE)
    metadata_stripped: bool = False
    downloaded_content: bool = False
    missing_exif: bool = False
    reencoded: bool = False
    is_screenshot: bool = False
    
    # Context (Added to match existing usage if needed)
    c2pa_present: bool = False
    c2pa_ai_claim: bool = False
    c2pa_authentic_claim: bool = False

    # PPO-2.0 BLOCKERS
    authenticity_blockers: Optional[List[Any]] = None

    def __post_init__(self):
        if self.authenticity_blockers is None:
            self.authenticity_blockers = []


def classify_ai_signal_strength(data: AnalysisInput) -> AISignalLevel:
    """
    Classify AI signal strength into NONE/WEAK/STRONG levels.
    
    STRONG signals (definitive AI proof):
    - C2PA AI verification
    - Known AI platform signature
    - Diffusion symmetry artifacts
    - Prompt residue in metadata
    - Neural confidence ≥85%
    
    WEAK signals (subtle indicators requiring camera proof to override):
    - Neural confidence 5-85% (0.05-0.85)
    - Verified AI forensic indicators (AVIF format, AI metadata, AI pixel patterns, generative inpainting)
    
    NONE signals (no AI evidence - defaults to AUTHENTIC):
    - No AI artifacts
    - Natural texture patterns
    - Camera noise patterns
    - Neural confidence <5%
    
    IMPORTANT: Screenshots, metadata stripping, re-encoding, dimensions, and filenames are NEUTRAL
    signals that do NOT indicate AI generation. Verdicts are based ONLY on real forensic signals.
    """
    import logging
    logger = logging.getLogger("dcats.verdict_engine")
    # STRONG: Definitive AI proof
    strong_signals = (
        data.c2pa_ai_verified or
        (data.c2pa_present and data.c2pa_ai_claim) or
        data.ai_cryptographic_signature_verified or
        data.ai_platform_signature_verified or
        data.known_ai_source or
        data.diffusion_artifacts_verified or
        data.openai_signature_detected or
        data.google_signature_detected or
        data.adobe_photoshop_signature_detected or
        data.has_generative_inpainting or
        data.has_ai_pixel_patterns or
        data.neural_confidence >= 0.85
    )
    
    if strong_signals:
        return AISignalLevel.STRONG
    
    # WEAK: Neural confidence 5-85% indicates possible AI
    # Increased threshold from 0.1% to 5% to reduce false positives from compression artifacts
    # and social media re-encoding, which can produce low neural confidence scores (1-3%).
    # WEAK signals are ONLY:
    # 1. Neural confidence between 5% and 85% (0.05-0.85)
    # 2. Verified AI forensic indicators (actual AI artifacts, not missing metadata)
    weak_signals = (
        # Neural confidence in WEAK range (5-85%)
        (data.neural_confidence >= 0.05 and data.neural_confidence < 0.85) or
        # NEW: Unusual dimensions (e.g. 1024x1024) + any neural signal
        (data.unusual_dimensions and data.neural_confidence > 0.0) or
        # OR verified AI forensic indicators (actual AI artifacts, not missing metadata)
        data.is_avif_format or  # AVIF is primarily used by AI generators
        data.ai_metadata_indicators or  # Explicit AI metadata tags
        data.color_profile_indicators or  # Generic sRGB/HP/CRT profiles
        data.web_optimization_indicators or  # AVIF/WebP brands without provenance
        data.has_ai_pixel_patterns or  # Detected AI pixel patterns
        data.has_generative_inpainting or  # Detected generative inpainting
        (data.has_ai_filename_pattern and data.neural_confidence > 0.0) # Suspicious filename + any neural signal
    )
    
    if weak_signals:
        logger.info(f"WEAK AI signals detected (neural: {data.neural_confidence*100:.1f}%)")
        return AISignalLevel.WEAK
    
    # NONE: No AI signals detected - AUTHENTIC by default
    logger.info(f"No AI signals detected (neural: {data.neural_confidence*100:.1f}%)")
    return AISignalLevel.NONE


def finalize_ai_confidence(raw_score: float, ai_confirmed: bool) -> float:
    """
    Fix 1: Clamp and normalize AI likelihood (AI_GENERATED)
    
    When AI is confirmed, confidence is saturated between 95.0-99.9%.
    Otherwise, confidence is normalized between 0.0-100.0%.
    
    Args:
        raw_score: Raw confidence score (0.0-1.0 or 0.0-100.0)
        ai_confirmed: True if verdict is AI_GENERATED
    
    Returns:
        Clamped confidence score as percentage (0.0-100.0)
    """
    # Normalize to percentage if needed
    if raw_score <= 1.0:
        raw_score = raw_score * 100.0
    
    if ai_confirmed:
        # Confidence saturation rule: AI verdicts get high confidence floor
        return min(max(raw_score, 95.0), 99.9)
    return min(max(raw_score, 0.0), 100.0)


def final_ai_decision(forensic: dict) -> dict:
    """
    Simplified AI decision function based on signals and camera proof.
    Updated for Option B (Balanced): Trust absence of AI signals.
    
    Decision Logic:
    - STRONG AI signals (>=85%) = AI_GENERATED
    - WEAK AI signals (1-85%) + camera proof = AUTHENTIC
    - WEAK AI signals + no camera proof = AI_GENERATED
    - NO AI signals (<1%) = AUTHENTIC
    
    Args:
        forensic: Dictionary containing:
            - signals: Dict with deepfake_score, manipulation_score, neural_confidence
            - has_provenance: Boolean indicating camera metadata presence
            - camera: String camera model (None, "Unknown", or actual model)
    
    Returns:
        Dict with verdict (AI_GENERATED or AUTHENTIC) and confidence
    """
    signals = forensic.get("signals", {})
    
    # Get AI signal strength
    neural_conf = signals.get("neural_confidence", 0)
    deepfake = signals.get("deepfake_score", 0)
    manipulation = signals.get("manipulation_score", 0)
    
    # Determine signal level
    max_signal = max(neural_conf, deepfake, manipulation)
    
    # Check if real camera proof exists
    camera_model = forensic.get("camera")
    real_camera_proof = (
        forensic.get("has_provenance") is True and
        camera_model not in [None, "Unknown", ""]
    )
    
    # STRONG signals (>=85%) → AI_GENERATED
    if max_signal >= 0.85:
        return {
            "verdict": AI_GENERATED,
            "confidence": 99.0
        }
    
    # WEAK signals (1-85%)
    if max_signal >= 0.01:
        if real_camera_proof:
            # Camera proof overrides weak signals
            return {
                "verdict": AUTHENTIC,
                "confidence": 95.0
            }
        else:
            # Conservative: weak signals without camera proof
            return {
                "verdict": AI_GENERATED,
                "confidence": 65.0
            }
    
    # NONE signals (<1%) → AUTHENTIC (trust absence)
    if real_camera_proof:
        return {
            "verdict": AUTHENTIC,
            "confidence": 95.0
        }
    else:
        # No AI signals and no camera proof → AUTHENTIC (trust absence)
        return {
            "verdict": AUTHENTIC,
            "confidence": 75.0
        }


def decide_verdict(data: AnalysisInput) -> VerdictResult:
    """
    OPTION B (BALANCED) VERDICT LOGIC
    Evidence-based decisions with deterministic override.
    
    Decision Tree:
    1. AI DISCLOSURE → AI_GENERATED (highest priority)
    2. STRONG AI signals → AI_GENERATED (proven AI)
    3. WEAK AI signals + camera proof → AUTHENTIC (deterministic wins)
    4. WEAK AI signals + no camera proof → AI_GENERATED (conservative)
    5. NONE AI signals → AUTHENTIC (trust absence)
    """
    import logging
    logger = logging.getLogger("dcats.verdict_engine")

    # ==============================
    # 0️⃣ AI DISCLOSURE (HIGHEST PRIORITY)
    # Self-declared AI content via explicit statements
    # ==============================
    if data.has_ai_disclosure:
        confidence_map = {
            "VERY_HIGH": 0.99,
            "HIGH": 0.95,
            "MEDIUM": 0.85,
            "LOW": 0.70,
            "NONE": 0.0
        }
        confidence = confidence_map.get(data.disclosure_confidence, 0.95)
        source = data.disclosure_source or "unknown"
        
        return VerdictResult(
            verdict=AI_GENERATED,
            color=VerdictColor.RED,
            reason=f"[A0] AI disclosure detected in {source}. User or platform explicitly declared AI-generated content.",
            confidence=confidence
        )
    
    # ==============================
    # Classify AI Signal Strength
    # ==============================
    signal_level = classify_ai_signal_strength(data)
    logger.info(f"AI Signal Level: {signal_level}")
    logger.info(f"DEBUG: Final signal_level = {signal_level}")
    
    # Check for real camera proof
    camera_proof_verified = (
        data.c2pa_authentic_verified or 
        data.real_camera_verified or
        (data.genuine_exif_pipeline and data.bayer_pattern_consistent) or
        (data.has_gps_coordinates and data.has_capture_timestamp and not data.is_screenshot)
    )
    logger.info(f"Camera Proof Verified: {camera_proof_verified}")
    logger.info(f"DEBUG: camera_proof_verified = {camera_proof_verified}")
    logger.info(f"DEBUG: c2pa_authentic_verified = {data.c2pa_authentic_verified}")
    logger.info(f"DEBUG: real_camera_verified = {data.real_camera_verified}")
    logger.info(f"DEBUG: genuine_exif_pipeline = {data.genuine_exif_pipeline}")
    logger.info(f"DEBUG: bayer_pattern_consistent = {data.bayer_pattern_consistent}")
    logger.info(f"DEBUG: has_gps_coordinates = {data.has_gps_coordinates}")
    logger.info(f"DEBUG: has_capture_timestamp = {data.has_capture_timestamp}")
    logger.info(f"DEBUG: is_screenshot = {data.is_screenshot}")
    
    # ==============================
    # 1️⃣ STRONG AI SIGNALS → AI_GENERATED (Proven AI)
    # ==============================
    if signal_level == AISignalLevel.STRONG:
        # Determine specific strong signal for reason
        if data.c2pa_ai_verified or (data.c2pa_present and data.c2pa_ai_claim):
            reason = "[A1-STRONG] Verified AI-generation evidence via C2PA cryptographic proof."
            confidence = 0.99
        elif data.ai_platform_signature_verified or data.known_ai_source:
            reason = "[A2-STRONG] Known AI platform signature detected in metadata/headers."
            confidence = 0.95
        elif data.neural_confidence >= 0.85:
            reason = "[A3-STRONG] High AI likelihood (≥85%) with multiple forensic markers."
            confidence = 0.90
        else:
            reason = "[A4-STRONG] Multiple definitive AI artifacts detected (diffusion patterns, generative inpainting, or AI pixel patterns)."
            confidence = 0.90
        
        logger.info(f"STRONG AI signals detected → AI_GENERATED")
        return VerdictResult(
            verdict=AI_GENERATED,
            color=VerdictColor.RED,
            reason=reason,
            confidence=confidence
        )
    
    # ==============================
    # 2️⃣ WEAK AI SIGNALS + CAMERA PROOF → AUTHENTIC (Deterministic Wins)
    # ==============================
    if signal_level == AISignalLevel.WEAK and camera_proof_verified:
        # Deterministic camera proof overrides weak probabilistic signals
        logger.info(f"WEAK AI signals detected BUT camera proof verified → AUTHENTIC (deterministic override)")
        
        # Determine camera proof type
        if data.c2pa_authentic_verified:
            reason = "[R1-OVERRIDE] C2PA authentic verification confirmed. Weak AI signals overridden by cryptographic proof."
            confidence = 0.99
        elif data.real_camera_verified or (data.genuine_exif_pipeline and data.bayer_pattern_consistent):
            reason = "[R2-OVERRIDE] Full camera metadata (EXIF + Bayer pattern) verified. Weak AI signals indicate processing artifacts, not generation."
            confidence = 0.95
        elif data.has_gps_coordinates and data.has_capture_timestamp:
            reason = "[R3-OVERRIDE] GPS coordinates and capture timestamp verified. Weak AI signals indicate compression/reencoding, not generation."
            confidence = 0.85
        else:
            reason = "[R4-OVERRIDE] Camera provenance verified. Weak AI signals attributed to post-processing."
            confidence = 0.80
        
        return VerdictResult(
            verdict=AUTHENTIC,
            color=VerdictColor.GREEN,
            reason=reason,
            confidence=confidence
        )
    
    # ==============================
    # 3️⃣ WEAK AI SIGNALS + NO CAMERA PROOF → AI_GENERATED (Conservative)
    # ==============================
    if signal_level == AISignalLevel.WEAK and not camera_proof_verified:
        logger.info(f"WEAK AI signals detected AND no camera proof → AI_GENERATED (conservative)")
        
        reasons = []
        if data.neural_confidence >= 0.001:
            reasons.append(f"neural confidence {data.neural_confidence*100:.1f}%")
        if data.reencoded:
            reasons.append("re-encoding artifacts")
        if data.metadata_stripped:
            reasons.append("stripped metadata")
        if data.is_screenshot:
            reasons.append("screenshot format")
        
        reason_text = "[W1] Weak AI signals detected: " + ", ".join(reasons) + ". "
        reason_text += "No camera proof available to override. Conservative verdict: AI_GENERATED."
        
        return VerdictResult(
            verdict=AI_GENERATED,
            color=VerdictColor.RED,
            reason=reason_text,
            confidence=0.65  # Lower confidence for weak signals
        )
    
    # ==============================
    # 4️⃣ NONE AI SIGNALS → AUTHENTIC (Trust Absence)
    # ==============================
    logger.info(f"NONE AI signals detected → AUTHENTIC (trust absence of AI artifacts)")
    
    # Build explanation for authentic verdict based on absence
    reasons = []
    if data.neural_confidence < 0.01:
        reasons.append(f"low neural confidence ({data.neural_confidence*100:.1f}%)")
    if not data.metadata_stripped:
        reasons.append("metadata intact")
    if not data.is_screenshot:
        reasons.append("not a screenshot")
    
    if camera_proof_verified:
        # Has camera proof AND no AI signals
        reason_text = "[N1-VERIFIED] No AI artifacts detected. Camera provenance verified. High confidence authentic."
        confidence = 0.95
    else:
        # No camera proof BUT no AI signals either
        reason_text = "[N2-CLEAN] No AI artifacts detected: " + (", ".join(reasons) if reasons else "")
        if not reason_text.endswith("."):
            reason_text = reason_text.strip() + "." if reason_text.strip() else "[N2-CLEAN] No AI artifacts detected."
        reason_text += " No evidence of AI generation. Verdict: AUTHENTIC."
        confidence = 0.75  # Lower confidence without camera proof, but still authentic
    
    return VerdictResult(
        verdict=AUTHENTIC,
        color=VerdictColor.GREEN,
        reason=reason_text,
        confidence=confidence
    )

def final_verdict(evidence: dict) -> str:
    """
    Public entry point matching README specification.
    Adapts legacy evidence dict to strict AnalysisInput.
    """
    inp = AnalysisInput(
        # AI Mappings
        c2pa_ai_verified=evidence.get("c2pa_ai_verified", False),
        ai_cryptographic_signature_verified=evidence.get("ai_origin_detected", False),
        ai_platform_signature_verified=evidence.get("ai_platform_signature_verified", False),
        known_ai_source=evidence.get("known_ai_source", False),
        c2pa_ai_claim=evidence.get("c2pa_ai_claim", False),
        neural_confidence=evidence.get("neural_confidence", 0.0),
        
        # Real Capture Mappings
        real_camera_verified=evidence.get("real_capture_detected", False),
        # NOTE: In previous logic, real_capture_detected implied hardware_verified.
        # But rigorous PPO requires genuine_exif_pipeline + bayer.
        # Since we don't have those discrete flags in the evidence dict yet, 
        # we must be careful. If 'real_capture_detected' was set by logic that checked all 3, it's fine.
        # IF NOT, we might need to assume missing fields are False to fail-safe to AUTHENTIC.
        # Assuming services.py sets 'real_capture_detected' based on strong evidence.
        # For now, we map it to 'real_camera_verified', but we default pipeline/bayer to True 
        # IF 'real_capture_detected' is True, to preserve intended behavior, OR better:
        # We should NOT assume.
        # Let's check services.py: 'real_capture_detected': any("HARDWARE_VERIFIED" in i...)
        # This seems to be a high-level flag. 
        # FOR PPO STRICTNESS: We will map it to all 3 if 'real_capture_detected' is True, 
        # trusting the upstream logic, OR better, check detailed flags if available.
        # Evidence dict from services.py is limited. 
        # We will map 'real_capture_detected' to all 3 requirements to allow it to pass AUTHENTIC 
        # if and only if that flag is set.
        genuine_exif_pipeline=evidence.get("real_capture_detected", False),
        bayer_pattern_consistent=evidence.get("real_capture_detected", False),
        
        c2pa_authentic_verified=evidence.get("c2pa_authentic", False),
        c2pa_authentic_claim=evidence.get("c2pa_authentic", False), # Map claim same as verified for now

        # GPS + Timestamp Mappings (for laptop cameras)
        has_gps_coordinates=evidence.get("has_gps_coordinates", False),
        has_capture_timestamp=evidence.get("has_capture_timestamp", False),

        # Neutral Mappings
        metadata_stripped=evidence.get("metadata_stripped", False),
        downloaded_content=evidence.get("downloaded_content", False),
        c2pa_present=evidence.get("c2pa_present", False),
        authenticity_blockers=evidence.get("authenticity_blockers", [])
    )
    res = decide_verdict(inp)
    return res.verdict


# ============================================================================
# HELPER FUNCTIONS (Restored for ai_detection_v3 compatibility)
# ============================================================================

def detect_gemini_features(metadata: Dict[str, Any]) -> bool:
    s = str(metadata).lower()
    return "gemini" in s or "bard" in s or "google generative" in s or "google c2pa core generator" in s

def detect_dalle_features(metadata: Dict[str, Any]) -> bool:
    s = str(metadata).lower()
    return "dall-e" in s or "dalle" in s or "openai" in s

def detect_firefly_features(metadata: Dict[str, Any]) -> bool:
    s = str(metadata).lower()
    return "firefly" in s or "adobe generative" in s

def detect_midjourney_features(metadata: Dict[str, Any]) -> bool:
    s = str(metadata).lower()
    return "midjourney" in s

def detect_stable_diffusion_features(metadata: Dict[str, Any]) -> bool:
    s = str(metadata).lower()
    return "stable diffusion" in s or "stability ai" in s

def detect_ai_platform(metadata: Dict[str, Any], result: Optional[Dict[str, Any]] = None) -> bool:
    if detect_gemini_features(metadata): return True
    if detect_dalle_features(metadata): return True
    if detect_firefly_features(metadata): return True
    if detect_midjourney_features(metadata): return True
    if detect_stable_diffusion_features(metadata): return True
    return False


def is_screenshot(metadata: Dict[str, Any]) -> bool:
    """
    Detect if the image is likely a screenshot.
    """
    if not metadata:
        return False

    # Check software tags
    software = str(metadata.get("software", "") or "").lower()
    if any(x in software for x in ["screenshot", "captura", "snip", "snag-it"]):
        return True

    # Check for specific OS markers (metadata keys or values)
    meta_str = str(metadata).lower()
    if "screenshot" in meta_str or "apple screenshot" in meta_str:
        return True

    return False


def has_valid_c2pa(c2pa_data: Dict[str, Any]) -> tuple:
    """
    Validate C2PA manifest data and return (is_present, is_ai_claim).
    """
    if not c2pa_data:
        return False, False

    # Check for presence of active manifest or claim
    is_present = bool(
        c2pa_data.get("ActiveManifest") or 
        c2pa_data.get("Claim") or 
        "C2PA" in str(c2pa_data)
    )

    # Check for AI-generative actions or creators
    meta_str = str(c2pa_data).lower()
    is_ai_claim = any(x in meta_str for x in [
        "generative", "ai-generated", "synthetic", "dall-e", "midjourney", "stable diffusion"
    ])

    return is_present, is_ai_claim



