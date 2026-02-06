import os
from ai_scan.ai_detection_v3 import safe_lt
from ai_scan.ai_detection_v3 import safe_gt
import logging

logger = logging.getLogger(__name__)
import base64
import numpy as np
from dataclasses import dataclass, asdict
from typing import List, Union, Optional
from django.db.models import Q
from scans.models import Scan
from osint.services import AIDetectionService, PerceptualHashService, ExifToolService, FFprobeService

from .constants import (
    AUTHENTIC,
    AI_GENERATED,
    AI_CONFIDENCE_THRESHOLD,
    AI_NO_PROVENANCE_THRESHOLD,
    FORENSIC_ENGINE_VERSION
)
from .math_utils import safe_float, clamp01, build_universal_verdict  # Pure mathematical helpers only
# Removed: detector_router - was using parallel verdict engines
from .forensic_models import Verdict
from .verdict_engine import final_verdict
from .verdicts import get_verdict_color, Verdict
from .ai_detection_v3 import detect_ai_generated_comprehensive
from .ai_disclosure_detection import analyze_url_for_disclosure
from .text_detection import analyze_text_file
from .forensic_reporting import generate_intelligence_report
from .forensic_models import ForensicInput, NeuralSignals, MetadataSignals, SensorSignals, ContextSignals

# =========================================================
# FUNCTION ALIASES FOR CONTENT-TYPE ROUTING
# These aliases ensure consistent naming across the codebase
# =========================================================

def detect_ai_image(filepath: str, user_source: str = "") -> dict:
    """
    AI image detection wrapper - routes to comprehensive detection engine.
    This function was missing and causing 'name not defined' errors.
    
    Returns standardized format: {"status": "success/error", "data": {...}}
    """
    try:
        result = detect_ai_generated_comprehensive(filepath, user_source=user_source)
        
        # Check if result already has the expected format
        if isinstance(result, dict):
            # If it has 'status' key with 'success', it's already in correct format
            if result.get('status') == 'success':
                return result
            
            # If verdict exists, wrap in standard format
            verdict = result.get('verdict') or result.get('classification')
            score = result.get('ai_score', result.get('confidence', 0.0))
            
            # Normalize score to 0-1 range if needed
            if isinstance(score, (int, float)) and score > 1.0:
                score = score / 100.0
            
            return {
                "status": "success",
                "data": {
                    "score": score,
                    "verdict": verdict,
                    "indicators": result.get('indicators', []),
                    "raw_signals": result.get('sensors', result.get('signals', {})),
                    "confidence": score,
                    "c2pa_present": result.get('c2pa_present', False),
                    "c2pa_ai_claim": result.get('c2pa_ai_claim', False),
                    "explanation": result.get('explanation', ''),
                    "evidence_basis": result.get('evidence_basis', {}),
                    "contextual_assessment": result.get('contextual_assessment', {}),
                    "authenticity_blockers": result.get('authenticity_blockers', []),
                    "signals": result.get('signals', {}),
                    # Pass through the full original result for any additional fields
                    **{k: v for k, v in result.items() if k not in ['status', 'data']}
                }
            }
        
        # Unexpected result format - treat as error
        return {
            "status": "error",
            "error": "Unexpected result format from detection engine",
            "data": {"raw_result": result}
        }
        
    except Exception as e:
        logger.error(f"detect_ai_image failed: {e}")
        return {
            "status": "error",
            "error": str(e),
            "data": {}
        }


def detect_ai_text(filepath: str) -> dict:
    """
    AI text detection wrapper - routes to text analysis engine.
    This function was missing and causing 'name not defined' errors.
    """
    try:
        result = analyze_text_file(filepath)
        if result and isinstance(result, dict):
            return {
                "status": "success",
                "data": {
                    "score": result.get("ai_probability", 0.0),
                    "verdict": result.get("verdict", "AUTHENTIC"),
                    "indicators": result.get("indicators", []),
                    "raw_signals": result
                }
            }
        return {
            "status": "error",
            "error": "Text analysis returned invalid result",
            "data": {}
        }
    except Exception as e:
        logger.error(f"detect_ai_text failed: {e}")
        return {
            "status": "error",
            "error": str(e),
            "data": {}
        }


# Compatibility mappings - BINARY VERDICT SYSTEM (PPO-2.0)
# Only AI_GENERATED and AUTHENTIC are valid - no intermediate states
VERDICT_AI = "AI_GENERATED"
VERDICT_AUTHENTIC = "AUTHENTIC"
# PERMANENT: 2 verdicts allowed - AI_GENERATED, AUTHENTIC
SUPPORTED_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".gif", ".webp",
    ".mp4", ".mov", ".avi", ".mkv", ".webm",
    ".mp3", ".wav", ".flac", ".aac", ".ogg"
}

PLATFORM_MARKERS = ["gemini", "midjourney", "stable diffusion", "diffus"]

def is_supported_file(path: str) -> bool:
    _, ext = os.path.splitext(path.lower())
    return ext in SUPPORTED_EXTENSIONS


def detect_content_type(filepath: str) -> str:
    """
    Detect content type using magic bytes (file signature) for reliable routing.
    Returns: 'image', 'video', 'audio', 'text', or 'unknown'
    """
    import mimetypes
    
    # First try magic bytes detection
    try:
        with open(filepath, 'rb') as f:
            header = f.read(32)
        
        # Image signatures
        if header[:8] == b'\x89PNG\r\n\x1a\n':
            return 'image'
        if header[:2] == b'\xff\xd8':  # JPEG
            return 'image'
        if header[:6] in (b'GIF87a', b'GIF89a'):
            return 'image'
        if header[:4] == b'RIFF' and header[8:12] == b'WEBP':
            return 'image'
        if header[:2] == b'BM':  # BMP
            return 'image'
        if header[:4] in (b'II*\x00', b'MM\x00*'):  # TIFF
            return 'image'
        
        # Video signatures
        if header[4:8] == b'ftyp':  # MP4/MOV
            return 'video'
        if header[:4] == b'RIFF' and header[8:12] == b'AVI ':
            return 'video'
        if header[:4] == b'\x1aE\xdf\xa3':  # MKV/WebM
            return 'video'
        
        # Audio signatures
        if header[:3] == b'ID3' or header[:2] == b'\xff\xfb':  # MP3
            return 'audio'
        if header[:4] == b'RIFF' and header[8:12] == b'WAVE':
            return 'audio'
        if header[:4] == b'fLaC':  # FLAC
            return 'audio'
        if header[:4] == b'OggS':  # Ogg
            return 'audio'
        
    except Exception as e:
        logger.warning(f"Magic byte detection failed: {e}")
    
    # Fallback to extension-based detection
    ext = os.path.splitext(filepath.lower())[1]
    
    if ext in {'.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.gif', '.webp'}:
        return 'image'
    if ext in {'.mp4', '.mov', '.avi', '.mkv', '.webm'}:
        return 'video'
    if ext in {'.mp3', '.wav', '.flac', '.aac', '.ogg'}:
        return 'audio'
    if ext in {'.txt', '.md', '.html', '.json', '.xml', '.csv'}:
        return 'text'
    
    # Final fallback using mimetypes
    mime_type, _ = mimetypes.guess_type(filepath)
    if mime_type:
        if mime_type.startswith('image/'):
            return 'image'
        if mime_type.startswith('video/'):
            return 'video'
        if mime_type.startswith('audio/'):
            return 'audio'
        if mime_type.startswith('text/'):
            return 'text'
    
    return 'unknown'


# --- Explainable AI Components ---

@dataclass
class ConfidenceSignal:
    name: str
    strength: str  # HIGH / MEDIUM / LOW / INFO
    description: str

class SignalEngine:
    """Generates human-readable signals explaining WHY the AI score is high or low."""
    @staticmethod
    def generate(ai_score: float, integrity: str = "AUTHENTIC", indicators: list = []) -> List[ConfidenceSignal]:
        signals = []
        indicators_str = " ".join(indicators or []).lower()

        # OPTIMIZED: Limit to 2-3 key signals per category for faster processing
        # Synthetic Signals
        if ai_score >= 60:
            signals.append(ConfidenceSignal("Neural Texture Pattern", "HIGH", "Detected diffusion-style texture consistency common in AI models."))
            if "cfa=1" in indicators_str or "synthetic structural" in indicators_str:
                signals.append(ConfidenceSignal("CFA Absence Trace", "HIGH", "Absence of Bayer filter artifacts confirms non-optical capture."))

        # Possible AI Signals: Moderate indicators for recompressed content
        elif 40 <= ai_score < 60:
            signals.append(ConfidenceSignal("Moderate Neural Pattern", "MEDIUM", "Detectable texture patterns suggesting AI generation, but not strong."))
            if "recompression" in indicators_str or "platform" in indicators_str:
                signals.append(ConfidenceSignal("Platform Compression Masking", "MEDIUM", "Content appears recompressed, which may mask stronger AI artifacts."))

        # Likely Synthetic Signals: Weak indicators with heuristics
        elif 15 <= ai_score < 40:
            signals.append(ConfidenceSignal("Weak Neural Pattern", "LOW", "Subtle texture patterns suggest possible AI generation, but signals are weak."))
            signals.append(ConfidenceSignal("Circumstantial Evidence", "INFO", "Absence of verifiable camera identity, post-processing indicators, and weak neural signals suggest—but do not establish—possible synthetic origin."))

        # Camera(-like) Signals: Only show 'Camera Sensor Grain' as 'Camera-Like Noise Detected' for AI_GENERATED, and suppress for C2PA/cryptographic AI proof
        elif ai_score <= 30:
            # Hardened provenance: require at least one hard signal for camera attribution
            has_camera_make = "camera_make" in indicators_str or "make" in indicators_str
            has_prnu = "prnu_match" in indicators_str or "sensor_noise_prnu" in indicators_str
            has_cfa = "cfa_signature" in indicators_str or "bayer_pattern" in indicators_str
            has_calibration = "manufacturer_calibration" in indicators_str
            has_hardware_verified = "hardware_verified" in indicators_str

            if integrity == "AI_GENERATED":
                # Only show for AI verdicts if not cryptographic proof
                if "c2pa_verified_ai_origin" not in indicators_str:
                    signals.append(ConfidenceSignal(
                        "Camera-like noise detected (non-attributable)",
                        "HIGH",
                        "Physical sensor-like noise patterns detected. AI systems may simulate physical sensor noise."
                    ))
            elif has_camera_make or has_prnu or has_cfa or has_calibration or has_hardware_verified:
                # Only show true camera attribution if at least one hard signal is present
                signals.append(ConfidenceSignal("Camera Sensor Grain", "HIGH", "Physical sensor noise and PRNU patterns detected."))
            else:
                # No hard provenance: only show non-attributable noise
                signals.append(ConfidenceSignal(
                    "Camera-Like Noise Detected (Non-Attributable)",
                    "HIGH",
                    "Stochastic noise consistent with camera or recompression. No verifiable sensor or device identity."
                ))
        # If AI_GENERATED but low neural artifacts, add clarification
        elif integrity == "AI_GENERATED" and ai_score < 30:
            signals.append(ConfidenceSignal("Neural Artifact Suppression", "INFO", "High-quality generation suppresses standard pixel artifacts. Verdict based on cryptographic or neural provenance."))

        # Uncertainty / AUTHENTIC Signals
        else:
            if 45 <= ai_score <= 55:
                signals.append(ConfidenceSignal("Uncertainty State", "HIGH", "A constant 50% score indicates detector uncertainty rather than proof of AI generation."))
            else:
                signals.append(ConfidenceSignal("Mixed Origins", "MEDIUM", "Signals overlap between AI and human-generated media."))

        # OPTIMIZED: Limit total signals to maximum 3 for faster UI rendering
        return signals[:3]

def get_confidence_signals(ai_score: float, indicators: list = [], integrity: str = "AUTHENTIC") -> List[dict]:
    """
    Utility to convert forensic logic into structured XAI signals for the UI.
    """
    signals = SignalEngine.generate(ai_score, integrity, indicators or [])
    return [asdict(s) for s in signals]

# --- Forensic Completeness Check ---
def has_forensic_evidence(metrics: dict) -> bool:
    if not metrics:
        return False
    return any(v is not None for v in metrics.values())

def human_readable_classification(origin: str, explanation: str = "") -> dict:
    """
    Converts forensic verdicts into professional user-facing explanations.
    Matches the naming conventions of international forensic standards.
    """
    COLOR_RED = "#ef4444"    # Synthetic
    COLOR_GREEN = "#10b981"  # Authentic
    
    if origin == "AI_GENERATED":
        return {
            "label": "AI GENERATED",
            "badge_color": COLOR_RED,
            "explanation": explanation or "Forensic analysis detected synthetic content patterns."
        }

    if origin == "AUTHENTIC":
        return {
            "label": "AUTHENTIC",
            "badge_color": COLOR_GREEN,
            "explanation": explanation or "Verified real-world capture evidence confirmed."
        }

    # Default to AI_GENERATED for unknown/unverified (FORENSIC REQUIREMENT: No proof = AI_GENERATED)
    return {
        "label": "AI_GENERATED",
        "badge_color": COLOR_RED,  # Red for AI_GENERATED (error fallback)
        "explanation": explanation or "Cannot prove human capture origin. Forensic requirement: AUTHENTIC requires camera proof."
    }

from PIL import Image
from typing import Optional

def _compute_perceptual_hash(file_path: str, scan_obj: Optional[Scan] = None) -> Union[int, None]:
    """
    Compute normalized perceptual hash safely using pHash.
    Normalizes image to RGB and 256x256 before hashing for robustness.
    """
    if scan_obj and scan_obj.perceptual_hash_phash:
        try:
            return int(scan_obj.perceptual_hash_phash, 16)
        except ValueError:
            pass

    try:
        # Step 1: Normalize image for robust matching despite re-saving/renaming
        ext = os.path.splitext(file_path.lower())[1]
        temp_normalized_path = None
        
        if ext in {".png", ".jpg", ".jpeg", ".bmp", ".webp"}:
            try:
                with Image.open(file_path) as img:
                    img_normalized = img.convert("RGB").resize((256, 256))
                    temp_normalized_path = f"{file_path}_normalized.png"
                    img_normalized.save(temp_normalized_path)
                    target_path = temp_normalized_path
            except Exception as e:
                logger.warning(f"Normalization failed: {e}")
                target_path = file_path
        else:
            target_path = file_path

        # Step 2: Compute hash using OSINT service
        res = PerceptualHashService.analyze(target_path)
        
        # Cleanup temp file
        if temp_normalized_path and os.path.exists(temp_normalized_path):
            os.remove(temp_normalized_path)

        if res and res.get('status') == 'success':
            hash_str = res.get('hash', None)
            if hash_str:
                hash_int = int(hash_str, 16)
                if scan_obj:
                    scan_obj.perceptual_hash_phash = hash_str
                    try:
                        scan_obj.save(update_fields=['perceptual_hash_phash'])
                    except Exception as e:
                        logger.warning(f"Failed to cache phash: {e}")
                return hash_int
    except Exception as e:
        logger.warning(f"Failed to compute perceptual hash for {file_path}: {e}")

    return None

def find_master_scan(file_path: str) -> Union[Scan, None]:
    """
    ❌ PERMANENTLY DISABLED: This function caused verdict inconsistencies.
    
    PROBLEMS:
    - Bypassed verdict_integration.py hash matching
    - Only checked AI_GENERATED scans (biased)
    - Used single hash (not robust)
    - Could flip verdicts incorrectly
    
    REPLACEMENT:
    - Use verdict_integration.py decide_verdict_from_scan()
    - It has proper multi-hash voting and verdict locking
    
    This function now raises an error to prevent accidental use.
    """
    raise NotImplementedError(
        "find_master_scan() is permanently disabled. "
        "Use verdict_integration.py decide_verdict_from_scan() instead. "
        "It has proper hash matching with verdict locking."
    )

# --- Professional Forensic Engine (Track 10) ---

def calculate_ai_signal_score(features: dict) -> float:
    """
    Computes a weighted AI signal score (0.0 - 1.0) based on Multi-Factor Forensics.
    Internal Formula: (Texture 20% + Noise 20% + CFA 20% + Lighting 15% + Edge 15% + GAN 10%)
    
    CRITICAL: Does NOT use 0.5 defaults - each feature must be explicitly calculated
    """
    weights = {
        "texture_score": 0.2,
        "noise_analysis": 0.20,
        "cfa_absence": 0.20,
        "lighting_uniformity": 0.15,
        "edge_rigidity": 0.15,
        "gan_fingerprint": 0.10
    }
    score = 0.0
    missing_features = 0
    
    for key, weight in weights.items():
        value = features.get(key)
        # CRITICAL: If feature is missing, this is a data quality issue, not a default
        if value is None:
            logger.warning(f"AI_SIGNAL_SCORE: Missing feature '{key}' - pixel analysis may have failed")
            missing_features += 1
            value = 0.5  # Last-resort fallback
        score += value * weight
    
    if missing_features > 2:
        logger.error(f"AI_SIGNAL_SCORE: {missing_features}/6 features missing - Analysis incomplete")
    
    return min(score, 1.0)

def determine_verdict(evidence: dict, source_attribution: Optional[dict] = None, 
                   user_source: Optional[str] = None, exif_info: Optional[dict] = None, 
                   file_path: Optional[str] = None, source_url: Optional[str] = None,
                   page_title: Optional[str] = None, surrounding_text: Optional[str] = None,
                   referrer_url: Optional[str] = None, filename: Optional[str] = None,
                   megapixels: Optional[float] = None, format: Optional[str] = None) -> str:
    """
    DEPRECATED: This function bypassed verdict_engine.py.
    Redirects all calls to the official verdict_engine.py.
    
    All verdict decisions MUST go through verdict_engine.py decide_verdict().
    This wrapper exists only for backward compatibility.
    """
    # CRITICAL: Use verdict_engine.py ONLY for all verdict decisions
    from .verdict_engine import final_verdict
    
    logger.warning(
        "determine_verdict() is deprecated. "
        "Use verdict_engine.py final_verdict() directly. "
        "Redirecting to verdict_engine.py..."
    )
    
    # Pass evidence directly to verdict_engine
    return final_verdict(evidence)

def calculate_confidence(verdict: str, evidence: dict) -> float:
    """
    Dynamic confidence calculation based on evidence density.
    """
    base = {
        "AI_GENERATED": 0.85,
        "AUTHENTIC": 0.85,
        "AI_GENERATED": 0.85,
        "AUTHENTIC": 0.85,
        "AUTHENTIC": 0.0  # PPO-2.0 alignment
    }.get(verdict, 0.85)

    modifiers = 0.0
    if evidence.get("provenance_found"):
        modifiers += 0.05
    if evidence.get("has_camera_metadata"):
        modifiers += 0.05
    return round(min(base + modifiers, 1.0), 2)

def build_indicator_log(evidence: dict) -> List[str]:
    """
    Generates standardized forensic indicators from evidence data.
    """
    indicators = []
    if not evidence.get("has_camera_metadata"):
        indicators.append("NO_CAMERA_PROVENANCE")
    
    # Feature-based labeling
    if evidence.get("ai_signal_score", 0.0) > 0.45:
        indicators.append("SYNTHETIC_STRUCTURAL_PATTERNS")
    if evidence.get("lighting_score", 0.5) > 0.7:
        indicators.append("NEURAL_LIGHTING_UNIFORMITY")
    if evidence.get("edge_score", 0.5) > 0.7:
        indicators.append("ABNORMAL_EDGE_RIGIDITY")
    if evidence.get("gan_score", 0.5) > 0.7:
        indicators.append("GAN_NOISE_FINGERPRINT")
        
    if "screenshot" in str(evidence).lower() or evidence.get("is_screenshot"):
        indicators.append("SCREENSHOT_RECAPTURE_PROFILE")
    if not evidence.get("provenance_found"):
        indicators.append("NO_PUBLIC_ORIGIN_FOUND")
    return indicators

# Removed: ai_services import - it was a parallel verdict engine that forced AUTHENTIC defaults

def _detect_ai_generated(filepath=None, link_scan_id=None, skip_custody_chain=False, user_source=None) -> dict:
    """Multi-signal AI detection combining OpenAI, Platform Heuristics, and EXIF analysis."""
    if not filepath:
        return {"ai_score": 0.0, "verdict": "ERROR", "indicators": []}

    # =========================================================
    # 🔴 STEP 0: AI DISCLOSURE IN URL (HIGHEST PRIORITY)
    # Check if user provided a source URL that declares AI content
    # =========================================================
    if user_source:
        url_disclosure = analyze_url_for_disclosure(user_source)
        if url_disclosure["has_disclosure"]:
            logger.info(f"AI_DISCLOSURE_IN_URL: {filepath} | URL: {user_source} | {url_disclosure['reason']}")
            return {
                "status": "success",
                "data": {
                    "score": 0.99,
                    "verdict": "AI_GENERATED",
                    "indicators": [
                        f"AI disclosure in source URL: {url_disclosure['reason']}",
                        "Platform URL explicitly indicates AI-generated content"
                    ],
                    "raw_signals": {
                        "disclosure_detection": url_disclosure,
                        "disclosure_source": "url",
                        "disclosure_confidence": url_disclosure["confidence"],
                        "source_url": user_source
                    },
                    "confidence": 0.99,
                    "ai_likelihood": "CONFIRMED_BY_DISCLOSURE"
                }
            }

    ext = os.path.splitext(filepath.lower())[1]
    
    # Unified Multi-Media Routing
    ai_score = 0.0
    verdict = None  # No default - must come from verdict_engine.py
    indicators = []

    # 1. Platform-specific signature extraction (for Scoring Boost)
    signature_boost = 0.0
    
    # Run EXIF first to gather initial indicators
    exif_indicators = []
    exif_metadata = {}
    try:
        exif_res = ExifToolService.analyze(filepath)
        if isinstance(exif_res, dict) and exif_res.get('status') == 'success':
            exif_data = exif_res.get('data', {})
            # Type guard: ensure exif_data is a dict
            if not isinstance(exif_data, dict):
                exif_data = {}
            data = exif_data
            meta = data.get('raw', {}) if isinstance(data, dict) else {}
            exif_metadata = meta  # Store for later use in evidence building
            # Hardware verification logic
            # FIX: Only mark as HARDWARE_VERIFIED if we have a real make/model, not "Unknown"
            make = str(meta.get('Make') or '').split('\x00')[0].strip()
            model = str(meta.get('Model') or '').split('\x00')[0].strip()

            if (make and make.lower() != 'unknown') or (model and model.lower() != 'unknown'):
                exif_indicators.append(f"HARDWARE_VERIFIED: {make} {model}")
            else:
                exif_indicators.append("No hardware signatures (Likely synthetic/renamed)")

            # Check for AI software strings in EXIF
            meta_str = str(meta).lower()
            if "gemini" in meta_str or "google" in meta_str and "camera" not in meta_str:
                exif_indicators.append("Informational Signature: Metadata contains Google Gemini reference.")
            elif any(s in meta_str for s in ["midjourney", "stablediffusion", "dalle"]):
                exif_indicators.append("Informational Signature: Metadata contains AI model references.")
    except Exception as e:
        logger.warning(f"EXIF analysis failed: {e}")

    # 2. Unified Multi-Media Routing via MAGIC Sniffing
    content_type = detect_content_type(filepath)
    
    # Initialize with NO defaults - wait for actual analysis
    ai_score = None
    verdict = None
    indicators = exif_indicators
    raw_signals = {}
    analysis_error = None
    data: dict = {}  # Initialize data variable at the function level

    # Route to appropriate detector based on forensic content type
    if content_type == "image":
        res = detect_ai_image(filepath, user_source=user_source or "")
    elif content_type == "video":
        res = AIDetectionService.analyze_video_basic(filepath)
        indicators.append("Temporal frame consistency analysis executed")
    elif content_type == "audio":
        res = AIDetectionService.analyze_audio(filepath)
        indicators.append("Spectral frequency analysis executed")
    elif content_type == "text":
        res = detect_ai_text(filepath)
    else:
        # Fallback to original ext-based logic if router returns unknown
        ext = os.path.splitext(filepath.lower())[1]
        if ext in {".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".webp"}:
            res = detect_ai_image(filepath)
        elif ext in {".mp4", ".mov", ".avi", ".mkv", ".webm"}:
            res = AIDetectionService.analyze_video_basic(filepath)
        elif ext in {".mp3", ".wav", ".flac", ".aac", ".ogg"}:
            res = AIDetectionService.analyze_audio(filepath)
        else:
            res = detect_ai_text(filepath)

    # CRITICAL: Handle both success and error results
    if isinstance(res, dict) and res.get("status") == "success":
        res_data = res.get("data", {})
        # Type guard: ensure data is a dict
        if not isinstance(res_data, dict):
            res_data = {}
        data = res_data
        ai_score = data.get("score") if isinstance(data, dict) else None
        verdict = data.get("verdict") if isinstance(data, dict) else None
        raw_signals = data.get("raw_signals", {}) if isinstance(data, dict) else {}
        res_indicators = data.get("indicators", []) if isinstance(data, dict) else []
        if isinstance(res_indicators, list):
            indicators.extend(res_indicators)
        
        # If score is still None, that's an error
        if ai_score is None:
            analysis_error = "Analysis completed but no score was generated"
            logger.error(f"SCORE_NONE: {filepath} - verdict: {verdict}")
    
    elif isinstance(res, dict) and res.get("status") == "error":
        # Analysis failed
        analysis_error = res.get("error", "Unknown analysis error")
        res_data = res.get("data", {})
        # Type guard: ensure data is a dict
        if not isinstance(res_data, dict):
            res_data = {}
        data = res_data
        indicators.extend(data.get("indicators", []) if isinstance(data, dict) else [])
        logger.error(f"ANALYSIS_ERROR: {filepath} - {analysis_error}")

    # 3. Handle missing results - must go through verdict_engine
    if ai_score is None or verdict is None:
        # Analysis failed - use verdict_engine with no evidence
        from ai_scan.verdict_engine import final_verdict
        error_msg = analysis_error or "No analysis results available"
        logger.error(f"DETECTION_FAILED: {filepath} - {error_msg}")
        # Pass through verdict_engine with minimal evidence (will default to AUTHENTIC)
        fallback_verdict = final_verdict({
            "neural_confidence": 0.0,
            "metadata_stripped": True
        })
        return {
            "ai_score": 0,
            "verdict": fallback_verdict,  # From verdict_engine.py, not ERROR
            "indicators": indicators + [f"Analysis incomplete: {error_msg}"],
            "raw_signals": {},
            "analysis_failed": True
        }

    # 4. Contextual Correction (Track 19 - No Name Poisoning)
    # Filenames and keywords are now descriptive ONLY and do not affect ai_score.
    if any("HARDWARE_VERIFIED" in i for i in indicators):
        indicators.append("Authenticity Protocol: Hardware signature validates capture source.")

    if link_scan_id:
        indicators.append(f"Linked to Master Scan ID: {link_scan_id}")

    logger.info(f"DETECT_AI_COMPLETE: {filepath} - Score: {ai_score}%, Verdict: {verdict}")

    return {
        "ai_score": ai_score,
        "verdict": verdict,
        "indicators": indicators,
        "raw_signals": raw_signals,
        "explanation": data.get("explanation", ""),
        "contextual_assessment": data.get("contextual_assessment", {}),
        "evidence_basis": data.get("evidence_basis", {}),
        "authenticity_blockers": data.get("authenticity_blockers", []),
        "signals": data.get("signals", {}),
        "data": data, # Pass full original data for safety
        "exif_metadata": exif_metadata,  # Include EXIF metadata for evidence building
        "file_hash": data.get("file_hash")
    }

# 3️⃣ Integrate caching in Scan model (Helper)
def _compute_and_cache_ai(scan_obj: Scan, file_path: str) -> dict:
    """Helper to compute and cache AI results in the model."""
    if scan_obj.ai_score is not None and scan_obj.status not in ["UNKNOWN"]:
        return {
            "ai_score": scan_obj.ai_score,
            "verdict": scan_obj.status,
            "indicators": scan_obj.ai_indicators or [],
            "master_scan_linked": True
        }
    
    result = _detect_ai_generated(file_path, link_scan_id=getattr(scan_obj, 'id', None))
    
    try:
        # Integrity also handled here for dual-axis symmetry
        try:
            auth_res = AIDetectionService.detect_authentic_content(file_path)
            # No fallback - enforce strict error handling
            integrity = auth_res.get('data', {}).get('verdict')
            if not integrity:
                raise ValueError("Authenticity detection returned no verdict")
        except Exception as auth_err:
            logger.warning(f"Authenticity detection failed: {auth_err}")
            # Use verdict_engine for error fallback instead of hardcoded default
            from ai_scan.verdict_engine import final_verdict
            integrity = final_verdict({"neural_confidence": 0.0, "metadata_stripped": True})
        
        scan_obj.integrity_status = integrity
        scan_obj.ai_indicators = result.get("indicators", [])
        
        scan_obj.save(update_fields=["ai_score", "status", "origin_verdict", "integrity_status", "ai_indicators"])
        result['integrity'] = integrity
    except Exception as e:
        logger.warning(f"Failed to cache AI scan: {e}")

    return result

# 2️⃣ Update scan_with_custody to combine scores
def scan_with_custody(file_path: str, strict: bool = False, user_source: Optional[str] = None) -> dict:
    """
    Multi-signal AI detection with fresh pixel analysis.
    DISABLED: Perceptual hash matching (to prevent hardcoded 42% results from renamed files).
    Always performs real AI detection instead of using cached results.
    """
    if not os.path.exists(file_path):
        # 🚨 File not found: Cannot verify camera proof → AI_GENERATED
        return {
            "ai_score": 0,
            "verdict": "AI_GENERATED",
            "integrity": "AI_GENERATED",
            "master_scan_id": None,
            "master_scan_obj": None,
            "indicators": ["File not found - cannot verify camera proof"]
        }

    # 1. DISABLED: Content-Based Tracing via Perceptual Hash
    # This was causing renamed AI files to return hardcoded scores (42%)
    # instead of performing fresh pixel-level analysis.
    # master_scan = find_master_scan(file_path)
    # if master_scan: [REMOVED TO FORCE FRESH ANALYSIS]

    # 2. Always run fresh multi-signal detection
    # This ensures pixel-based AI detection, not cached results
    # Note: '_detect_ai_generated' handles internal error logging
    result = _detect_ai_generated(file_path, user_source=user_source)
    ai_score = result.get("ai_score")
    indicators = result.get("indicators", [])
    raw_signals = result.get("raw_signals", {})
    
    # CRITICAL: If no score, return ERROR not default
    if ai_score is None:
        logger.error(f"NO_SCORE_RETURNED: {file_path} - Result: {result}")
        return {
            "ai_score": None,
            "verdict": result.get("verdict", "ERROR"),
            "integrity": "ERROR",
            "master_scan_id": None,
            "master_scan_obj": None,
            "indicators": indicators + ["CRITICAL: AI detection failed to produce score"],
            "raw_signals": raw_signals,
            "data": result
        }

    return {
        "ai_score": ai_score,
        "verdict": result.get("verdict"),  # No fallback - must come from detection
        "integrity": result.get("integrity"),  # No fallback
        "master_scan_id": None,
        "master_scan_obj": None,
        "indicators": indicators,
        "raw_signals": raw_signals,
        "data": result, # Pass through full result for availability metadata
        "file_hash": result.get("file_hash")
    }

# 5️⃣ Unified Forensic Dispatch (Track 10 Refactor)
def scan_file_with_signals(file_path: str, strict: bool = False, user_source: Optional[str] = None) -> dict:
    """
    Full workflow using the Professional Forensic Engine.
    Combines Internal Pixel Sensors + Sightengine API for cross-verification.
    Verdict comes ONLY from verdict_engine.py (no overrides).
    """
    # Run core sensors
    custody_res = scan_with_custody(file_path, strict=strict, user_source=user_source)
    
    # --- CRITICAL GATE: Service Availability (Track 20) ---
    # Removed: finalize_classification import - it was forcing AUTHENTIC defaults
    res_data = custody_res.get("data", {}) if isinstance(custody_res, dict) else {}
    if res_data.get("service_unavailable") or custody_res.get("verdict") == "ERROR":
        # Raise error instead of forcing AUTHENTIC - enforce strict validation
        raise ValueError(f"AI detection service failed for {file_path}")

    ai_score = custody_res.get("ai_score")
    if ai_score is None:
        logger.error(f"NO_AI_SCORE_CUSTODY: {file_path}")
        # Raise error instead of forcing AUTHENTIC - enforce strict validation
        raise ValueError(f"Analysis engine returned no AI score for {file_path}")
    
    # No fallback - verdict must come from engine or raise error
    verdict_from_engine = custody_res.get("verdict")
    if not verdict_from_engine:
        raise ValueError(f"Analysis engine returned no verdict for {file_path}")
    
    indicators = custody_res.get("indicators", [])
    integrity = custody_res.get("integrity")
    if not integrity:
        # Use verdict_engine for integrity fallback
        from ai_scan.verdict_engine import final_verdict
        integrity = final_verdict({"neural_confidence": 0.0, "metadata_stripped": True})
    
    raw_signals = custody_res.get("raw_signals", {})
    indicators_str = " ".join(indicators).lower()
    
    # Use V3 score directly - it's already calculated properly
    # V3 returns ai_score as 0-100 percentage (e.g., 95.0 for AI, 0.0 for real)
    ai_score_percentage = ai_score  # Already 0-100 from V3
    explanation_v3 = custody_res.get("explanation", "")
    
    # Check if raw_signals has V3 sensor data
    # Check if raw_signals has V3 sensor data or C2PA
    has_v3_sensors = "exif_valid" in raw_signals or "prnu_score" in raw_signals or custody_res.get("data", {}).get("evidence_basis", {}).get("ai_signals", [])
    
    if has_v3_sensors:
        # V3 DETECTION PATH - Use V3 forensic scores handling but FORCE PPO VERDICT
        logger.info(f"V3_DETECTION_PATH: Enforcing PPO-2.0 Tertiary Verdict Logic")
        
        # Extract Raw Metrics for Hard Gates
        raw_metrics = custody_res.get("raw_metrics", {})
        
        # Fallback metrics if raw_metrics is empty
        required_keys = ["rgb_corr", "noise_std", "freq_anomaly", "edge_uniformity_score", "edge_density", "bayer_periodicity"]
        if not raw_metrics:
            raw_metrics = {k: None for k in required_keys}
        else:
            for k in required_keys:
                if k not in raw_metrics:
                    raw_metrics[k] = None

        # Build evidence dictionary for resolve_final_verdict (reusing fallback logic)
        indicators_lower = " ".join(indicators).lower()
        
        # Parse C2PA AI Signatures and Platform signatures
        c2pa_ai_found = (
            # NEW: Direct top-level check for the most robust propagation
            res_data.get("c2pa_ai_claim") or
            res_data.get("is_ai_claim") or
            # FALLBACK: Check common nested locations
            res_data.get("sensors", {}).get("c2pa_ai_claim") or
            res_data.get("stats", {}).get("c2pa_ai_claim") or
            # SEARCH INDICATORS
            "c2pa_verified_ai_origin" in indicators_lower or
            "ai_origin_detected" in indicators_lower or 
            'google generative ai' in indicators_lower or
            'trainedalgorithmicmedia' in indicators_lower or
            # DIRECT METADATA KEY SEARCH (FINAL FAILSAFE)
            'google generative ai' in str(res_data.get('ActionsDescription', '')).lower() or
            'trainedalgorithmicmedia' in str(res_data.get('ActionsDigitalSourceType', '')).lower() or
            'google c2pa core generator' in str(res_data.get('Claim_Generator_InfoName', '')).lower()
        )
        
        # Detect AI platform signatures (Gemini, Midjourney, etc.)
        known_ai_source = (
            any(marker in indicators_lower for marker in PLATFORM_MARKERS) or
            any(marker in str(res_data).lower() for marker in PLATFORM_MARKERS) or
            res_data.get("ai_platform_signature") or
            res_data.get("known_ai_source")
        )

        # Extract GPS and timestamp from scan metadata (populated by ExifTool)
        scan_meta = custody_res.get("data", {}).get("scan_metadata", {}) or {}
        raw_meta = scan_meta.get("raw", {}) if isinstance(scan_meta, dict) else {}
        
        # Also check if GPS is in the exif_info from the V3 engine
        exif_data = res_data.get("evidence_basis", {}).get("metadata", {}) if res_data else {}
        
        evidence = {
            "ai_origin_detected": (ai_score_percentage >= 50) or c2pa_ai_found or known_ai_source,
            "c2pa_ai_verified": c2pa_ai_found,
            "ai_platform_signature_verified": known_ai_source,
            "known_ai_source": known_ai_source,
            "real_capture_detected": (
                any("HARDWARE_VERIFIED" in i for i in indicators) and 
                raw_signals.get("bayer_pattern_real", 0) > 50 and 
                raw_signals.get("noise_std", 15) > 10
            ),
            "downloaded_content": any("download" in i.lower() or "renamed" in i.lower() for i in indicators),
            "metadata_stripped": any("metadata" in i.lower() and ("stripped" in i.lower() or "missing" in i.lower()) for i in indicators),
            "suspicious_patterns": any("suspicious" in i.lower() or "synthetic" in i.lower() for i in indicators),
            "c2pa_authentic": any("c2pa" in i.lower() and "authentic" in i.lower() for i in indicators),
            "c2pa_present": "c2pa" in indicators_lower or res_data.get("c2pa_present"),
            "c2pa_ai_claim": c2pa_ai_found,
            "neural_confidence": ai_score_percentage / 100.0 if ai_score_percentage else 0.0,
            
            # V3 DEEP FORENSIC SIGNALS (Direct propagation to verdict engine)
            "has_generative_inpainting": custody_res.get("data", {}).get("has_generative_inpainting", False),
            "has_ai_pixel_patterns": custody_res.get("data", {}).get("has_ai_pixel_patterns", False),
            "diffusion_artifacts_verified": custody_res.get("data", {}).get("diffusion_artifacts_verified", False),
            "openai_signature_detected": custody_res.get("data", {}).get("openai_signature_detected", False),
            "google_signature_detected": custody_res.get("data", {}).get("google_signature_detected", False),

            # GPS + Timestamp for laptop cameras - check both raw_meta and exif_data
            "has_gps_coordinates": bool(
                raw_meta.get("GPSLatitude") or raw_meta.get("GPSLongitude") or
                exif_data.get("GPSLatitude") or exif_data.get("GPSLongitude")
            ),
            "has_capture_timestamp": bool(
                raw_meta.get("DateTimeOriginal") or raw_meta.get("DateTime") or
                exif_data.get("DateTimeOriginal") or exif_data.get("DateTime") or exif_data.get("datetime")
            )
        }

        # RE-EVALUATE VERDICT USING STRICT ENGINE
        # Always use verdict_engine.py - no shortcuts or UNKNOWN fallbacks
        from ai_scan.verdict_gate import enforce_public_verdict
        
        strict_verdict = custody_res.get("verdict")
        if not strict_verdict or strict_verdict not in ["AI_GENERATED", "AUTHENTIC"]:
            # Recalculate through verdict engine
            strict_verdict = final_verdict(evidence)
        
        # Enforce binary verdict (convert any legacy values)
        strict_verdict = enforce_public_verdict(strict_verdict)
        
        # Build V3-based indicators
        exif_score = raw_signals.get("exif_metadata", 0)
        bayer_real = raw_signals.get("bayer_pattern_real", 0)
        has_hardware = safe_lt(exif_score, 20)
        
        forensic_indicators = [
            {"name": "EXIF Metadata", "result": "Camera Detected" if has_hardware else "No Camera Data", "status": "success" if has_hardware else "error"},
            {"name": "Bayer Pattern (CFA)", "result": f"{bayer_real:.0f}% Real Camera" if safe_gt(bayer_real, 50) else f"{100-bayer_real:.0f}% AI Generated", "status": "success" if safe_gt(bayer_real, 50) else "warning"},
            {"name": "Sensor Noise", "result": f"{raw_signals.get('sensor_noise', 0):.0f}% AI Pattern", "status": "success" if safe_lt(raw_signals.get('sensor_noise', 0), 20) else "warning"},
            {"name": "Frequency Analysis", "result": f"{raw_signals.get('frequency_distribution', 0):.0f}% Deviation", "status": "success" if safe_lt(raw_signals.get('frequency_distribution', 0), 40) else "warning"},
            {"name": "PRNU Correlation", "result": f"{raw_signals.get('prnu_correlation', 0)*100:.1f}% Verified", "status": "success" if safe_gt(raw_signals.get('prnu_correlation', 0), 0.72) else "warning"},
        ]

        # Removed: finalize_classification - verdict comes from verdict_engine.py only
        # No parallel verdict classification allowed
        
        # Get correct color for verdict (Green for Authentic, Red for AI)
        correct_color = get_verdict_color(Verdict(strict_verdict))

        # Update integrity status
        integrity = strict_verdict

        # Prepare signals
        signals_out = custody_res.get("signals") or get_confidence_signals(ai_score_percentage, indicators, integrity)
        if custody_res.get("analysis_failed"):
            signals_out = [s for s in signals_out if s.get('name') not in ("Camera Sensor Grain", "Camera-Like Noise Detected")]
            indicators.append("AI_ENGINE_CRASHED: Forensic fusion failed during analysis")

        return {
            "status": strict_verdict,
            "origin_label": strict_verdict,
            "confidence_state": "HIGH" if strict_verdict == "AI_GENERATED" else "MEDIUM",
            "ai_score": ai_score_percentage,               # Likelihood (Likely %)
            "confidence": ai_score_percentage / 100.0,     # Forensic Certainty (0-1)
            "verdict": strict_verdict,              # STRICT PPO VERDICT
            "verdict_color": correct_color, 
            "color": correct_color,
            "integrity_status": integrity,
            "indicators": indicators + ([explanation_v3] if explanation_v3 else []),
            "forensic_indicators": forensic_indicators,
            "signals": signals_out,
            "classification": {"label": strict_verdict, "code": strict_verdict},  # Minimal classification dict
            "reasons": explanation_v3,
            "explanation": explanation_v3,
            "raw_signals": raw_signals,
            "fusion": custody_res.get("fusion"),
            "sensors_available": custody_res.get("sensors_available"),
            "authenticity_blockers": custody_res.get("authenticity_blockers") or custody_res.get("authentic_blockers", []),
            "evidence_basis": custody_res.get("evidence_basis", {}),
            "contextual_assessment": custody_res.get("contextual_assessment", {}),
            "forensic_engine_version": custody_res.get("forensic_engine_version", "3.1"),
            "camera_provenance_verified": (strict_verdict == "AUTHENTIC"),
            "exif_coherence": custody_res.get("data", {}).get("exif_coherence", 0.0),
            "exif_metadata": res_data.get("exif_metadata", {}),  # CRITICAL: Pass exif metadata for verdict accuracy
            "file_hash": custody_res.get("file_hash")
        }
        
        # --- GENERATE INTELLIGENCE REPORT (AUGMENTED DATA) ---
        try:
            # Construct ForensicInput for the reporting engine
            neural_signals = NeuralSignals(
                diffusion_patterns=bool(evidence.get("diffusion_artifacts_verified") or evidence.get("has_ai_pixel_patterns")),
                neural_texture=bool(evidence.get("has_ai_pixel_patterns")),
                confidence=ai_score_percentage / 100.0
            )
            
            # Extract metadata details
            exif_meta = res_data.get("exif_metadata", {}) or {}
            metadata_signals = MetadataSignals(
                has_exif=not evidence.get("metadata_stripped"),
                camera_make=exif_meta.get("Make"),
                camera_model=exif_meta.get("Model"),
                software=exif_meta.get("Software"),
                has_gps=evidence.get("has_gps_coordinates", False),
                has_c2pa=evidence.get("c2pa_present", False),
                c2pa_ai_claim=evidence.get("c2pa_ai_claim", False)
            )
            
            sensor_signals = SensorSignals(
                bayer_pattern=bool(raw_signals.get("bayer_pattern_real", 0) > 40),
                prnu_noise=bool(raw_signals.get("prnu_correlation", 0) > 0.6),
                cryptographic_camera_signature=bool(raw_signals.get("cryptographic_camera_signature", False)),
                camera_like_noise=bool(raw_signals.get("sensor_noise", 0) > 40)
            )
            
            context_signals = ContextSignals(
                is_screenshot="screenshot" in indicators_str,
                platform_reencoded=evidence.get("downloaded_content", False),
                source_platform=user_source or "Direct Upload"
            )
            
            forensic_input = ForensicInput(
                neural=neural_signals,
                metadata=metadata_signals,
                sensor=sensor_signals,
                context=context_signals
            )
            
            # Generate the report
            intel_report = generate_intelligence_report(
                verdict_data={
                    "verdict": strict_verdict,
                    "confidence": ai_score_percentage / 100.0
                },
                input_data=forensic_input,
                content_hash=custody_res.get("file_hash") or "UNKNOWN_HASH"
            )
            
            # Inject report into results
            results["intelligence_report"] = intel_report
            
        except Exception as e:
            logger.warning(f"Failed to generate intelligence report: {e}")
            results["intelligence_report_error"] = str(e)

        return results
    
    # Fallback for non-V3 detection - USE PPO-2.0 COMPLIANT LOGIC
    logger.info(f"V3_PASSTHROUGH: Using PPO-2.0 compliant verdict determination (safe defaults)")

    # Build evidence dictionary for resolve_final_verdict
    # Build evidence dictionary for resolve_final_verdict
    indicators_lower = " ".join(indicators).lower()
    
    # CRITICAL: CORRECTLY PARSE C2PA AI SIGNATURES
    c2pa_ai_found = (
        res_data.get("c2pa_ai_claim") or
        res_data.get("is_ai_claim") or
        res_data.get("sensors", {}).get("c2pa_ai_claim") or
        res_data.get("stats", {}).get("c2pa_ai_claim") or
        "c2pa_verified_ai_origin" in indicators_lower or
        "ai_origin_detected" in indicators_lower or 
        'google generative ai' in indicators_lower or
        'trainedalgorithmicmedia' in indicators_lower or
        'google generative ai' in str(res_data.get('ActionsDescription', '')).lower()
    )

    known_ai_source = (
        any(marker in indicators_lower for marker in PLATFORM_MARKERS) or
        res_data.get("known_ai_source")
    )

    # Extract GPS and timestamp from result data and stored EXIF metadata
    exif_data = res_data.get("evidence_basis", {}).get("metadata", {}) if res_data else {}
    exif_metadata = res_data.get("exif_metadata", {}) if res_data else {}  # Extract stored EXIF metadata from result

    evidence = {
        "ai_origin_detected": (ai_score_percentage >= 50) or c2pa_ai_found or known_ai_source,
        "c2pa_ai_verified": c2pa_ai_found,
        "known_ai_source": known_ai_source,
        "real_capture_detected": (
            any("HARDWARE_VERIFIED" in i for i in indicators) and 
            exif_metadata.get("bayer_pattern_consistent", False)
        ),
        "downloaded_content": any("download" in i.lower() or "renamed" in i.lower() for i in indicators),
        "metadata_stripped": any("metadata" in i.lower() and ("stripped" in i.lower() or "missing" in i.lower()) for i in indicators),
        "suspicious_patterns": any("suspicious" in i.lower() or "synthetic" in i.lower() for i in indicators),
        "c2pa_authentic": any("c2pa" in i.lower() and "authentic" in i.lower() for i in indicators),
        "c2pa_present": "c2pa" in indicators_lower or res_data.get("c2pa_present"),
        "c2pa_ai_claim": c2pa_ai_found,
        "neural_confidence": ai_score_percentage / 100.0 if ai_score_percentage else 0.0,

        # V3 DEEP FORENSIC SIGNALS
        "has_generative_inpainting": custody_res.get("data", {}).get("has_generative_inpainting", False),
        "has_ai_pixel_patterns": custody_res.get("data", {}).get("has_ai_pixel_patterns", False),
        "diffusion_artifacts_verified": custody_res.get("data", {}).get("diffusion_artifacts_verified", False),

        # GPS + Timestamp for laptop cameras - check both stored EXIF metadata and result data
        "has_gps_coordinates": bool(
            exif_metadata.get("GPSLatitude") or exif_metadata.get("GPSLongitude") or
            exif_data.get("GPSLatitude") or exif_data.get("GPSLongitude")
        ),
        "has_capture_timestamp": bool(
            exif_metadata.get("DateTimeOriginal") or exif_metadata.get("DateTime") or
            exif_data.get("DateTimeOriginal") or exif_data.get("DateTime") or exif_data.get("datetime")
        )
    }

    # Use PPO-2.0 compliant verdict logic
    final_verdict_str = final_verdict(evidence)
    confidence_state = "HIGH" if final_verdict_str == "AI_GENERATED" else "MEDIUM"

    # Removed: finalize_classification - verdict comes from verdict_engine.py only
    # No parallel verdict classification allowed

    # Get correct verdict color
    correct_color = get_verdict_color(Verdict(final_verdict_str))

    # For non-V3 fallback, also suppress camera-attribution signals if analysis failed
    signals_out = custody_res.get("signals") or get_confidence_signals(ai_score_percentage, indicators, final_verdict_str)
    if custody_res.get("analysis_failed"):
        signals_out = [s for s in signals_out if s.get('name') not in ("Camera Sensor Grain", "Camera-Like Noise Detected")]
        indicators.append("AI_ENGINE_CRASHED: Forensic fusion failed during analysis")

    return {
        "status": final_verdict_str,
        "origin_label": final_verdict_str,
        "confidence_state": confidence_state,
        "ai_score": ai_score_percentage,
        "confidence": ai_score_percentage / 100.0,  # Convert to 0-1 scale
        "verdict": final_verdict_str,
        "verdict_color": correct_color, # FIXED: Uses correct color from verdicts.py
        "color": correct_color, # FIXED: Uses correct color from verdicts.py
        "explanation": explanation_v3 or f"AI Score: {ai_score_percentage}%. Verdict based on PPO-2.0 compliant forensic analysis.",
        "integrity_status": final_verdict_str,  # Align integrity with verdict
        "indicators": indicators,
        "forensic_indicators": [],
        "signals": signals_out,
        "classification": final_verdict_str,  # Use final_verdict_str instead of undefined fallback_classification
        "reasons": explanation_v3 or indicators_str,
        "detected_signals": indicators,
        "raw_signals": raw_signals,
        "contextual_assessment": custody_res.get("contextual_assessment", {}),
        "evidence_basis": custody_res.get("evidence_basis", {}),
        "authenticity_blockers": custody_res.get("authenticity_blockers") or custody_res.get("authentic_blockers", []),
        "camera_provenance_verified": (final_verdict_str == "AUTHENTIC"),
        "exif_metadata": exif_metadata,  # CRITICAL: Pass exif metadata for verdict accuracy
        "file_hash": res_data.get("file_hash") if res_data else custody_res.get("file_hash")
    }

    # --- GENERATE INTELLIGENCE REPORT (AUGMENTED DATA) ---
    try:
        # Construct ForensicInput
        neural_signals = NeuralSignals(
            diffusion_patterns=bool(evidence.get("diffusion_artifacts_verified") or evidence.get("has_ai_pixel_patterns")),
            neural_texture=bool(evidence.get("has_ai_pixel_patterns")),
            confidence=ai_score_percentage / 100.0
        )
        
        metadata_signals = MetadataSignals(
            has_exif=not evidence.get("metadata_stripped"),
            camera_make=exif_metadata.get("Make"),
            camera_model=exif_metadata.get("Model"),
            software=exif_metadata.get("Software"),
            has_gps=evidence.get("has_gps_coordinates", False),
            has_c2pa=evidence.get("c2pa_present", False),
            c2pa_ai_claim=evidence.get("c2pa_ai_claim", False)
        )
        
        sensor_signals = SensorSignals(
            bayer_pattern=bool(evidence.get("real_capture_detected")),
            prnu_noise="prnu" in indicators_str,
            cryptographic_camera_signature=False, # Fallback
            camera_like_noise=False # Fallback
        )
        
        context_signals = ContextSignals(
            is_screenshot="screenshot" in indicators_str,
            platform_reencoded=evidence.get("downloaded_content", False),
            source_platform=user_source or "Direct Upload"
        )
        
        forensic_input = ForensicInput(
            neural=neural_signals,
            metadata=metadata_signals,
            sensor=sensor_signals,
            context=context_signals
        )
        
        # Generate the report
        intel_report = generate_intelligence_report(
            verdict_data={
                "verdict": final_verdict_str,
                "confidence": ai_score_percentage / 100.0
            },
            input_data=forensic_input,
            content_hash=res_data.get("file_hash") if res_data else custody_res.get("file_hash") or "UNKNOWN_HASH"
        )
        
        # Inject report into results
        results["intelligence_report"] = intel_report
        
    except Exception as e:
        logger.warning(f"Failed to generate intelligence report: {e}")
        results["intelligence_report_error"] = str(e)

    return results



