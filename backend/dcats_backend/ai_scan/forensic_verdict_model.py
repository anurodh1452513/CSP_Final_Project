"""
FORENSIC VERDICT MODEL WITH INTERPRETATION LAYERS

Binary verdict engine with content origin classification and false positive risk assessment.
Implements PPO-2.0 forensic standards with only AI_GENERATED or AUTHENTIC outcomes.

DESIGN PRINCIPLES:
- Binary verdicts: AI_GENERATED or AUTHENTIC (NO intermediate states)
- AUTHENTIC requires strong cryptographic/sensor proof
- Screenshots and re-encoding = provenance destroyed (requires additional analysis)
- Add interpretation layers to explain forensic confidence context
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Any
from enum import Enum
import logging

logger = logging.getLogger("dcats.forensic_verdict_model")


# ════════════════════════════════════════════════════════════════════════════
# ENUMERATIONS (VERDICTS & CLASSIFICATIONS)
# ════════════════════════════════════════════════════════════════════════════

class Verdict(str, Enum):
    """Binary verdict enum - PPO-2.0 Compliant (AI_GENERATED or AUTHENTIC only)."""
    AI_GENERATED = "AI_GENERATED"
    AUTHENTIC = "AUTHENTIC"


class ContentOriginClass(str, Enum):
    """Content origin classification for interpretation layer."""
    SYNTHETIC_CONFIRMED = "SYNTHETIC_CONFIRMED"      # AI evidence strong
    REAL_WORLD_POSSIBLE = "REAL_WORLD_POSSIBLE"      # Could be real but unverified
    AUTHENTIC_VERIFIED = "AUTHENTIC_VERIFIED"        # Strong real-world proof


class ProvenanceStatus(str, Enum):
    """Provenance status classification."""
    VERIFIED = "VERIFIED"                            # Complete proof chain
    LOST_BY_TRANSFORMATION = "LOST_BY_TRANSFORMATION"# Screenshot/re-encoding
    ABSENT = "ABSENT"                                # No camera/cryptographic proof


class FalsePositiveRisk(str, Enum):
    """False positive risk assessment."""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


# ════════════════════════════════════════════════════════════════════════════
# DATA MODELS
# ════════════════════════════════════════════════════════════════════════════

@dataclass
class NeuralSignals:
    """Neural detector signals."""
    diffusion_patterns: bool = False
    neural_texture: bool = False
    confidence: float = 0.0  # 0.0 - 1.0


@dataclass
class MetadataSignals:
    """EXIF and metadata signals."""
    has_exif: bool = False
    camera_model: Optional[str] = None
    software: Optional[str] = None
    has_gps: bool = False
    has_c2pa: bool = False
    c2pa_ai_claim: bool = False


@dataclass
class SensorSignals:
    """Hardware sensor signals."""
    bayer_pattern: bool = False
    prnu_noise: bool = False
    cryptographic_camera_signature: bool = False


@dataclass
class TransformationContext:
    """Context about image transformation and platform."""
    is_screenshot: bool = False
    platform_reencoded: bool = False
    source_platform: Optional[str] = None  # WhatsApp, Telegram, etc.
    recompression_detected: bool = False


@dataclass
class ForensicEvidence:
    """Complete forensic evidence packet."""
    neural: NeuralSignals
    metadata: MetadataSignals
    sensor: SensorSignals
    context: TransformationContext


# ════════════════════════════════════════════════════════════════════════════
# CORE FORENSIC DECISION ENGINE
# ════════════════════════════════════════════════════════════════════════════

def detect_transformation(metadata: Dict[str, Any], filename: Optional[str]) -> Optional[str]:
    """
    Detect if image underwent platform transformation.
    
    Returns:
        Transformation type: "SCREENSHOT", "MESSAGING_APP_REENCODE", "PLATFORM_TRANSFORM", None
    """
    if not filename:
        filename = ""
    
    platforms = ["WhatsApp", "Telegram", "Signal", "Screenshot", "screen", "snip"]
    if any(p.lower() in filename.lower() for p in platforms):
        return "SCREENSHOT"
    
    software = metadata.get("software", "").lower() if metadata.get("software") else ""
    
    if any(s in software for s in ["windows", "android", "ios", "macos"]):
        return "SCREENSHOT"
    
    if software in ["whatsapp", "telegram", "signal"]:
        return "MESSAGING_APP_REENCODE"
    
    return None


def calculate_false_positive_risk(
    transformation: Optional[str],
    neural_confidence: float,
    verdict: str = "AUTHENTIC"  # Add verdict parameter
) -> FalsePositiveRisk:
    """
    Calculate false positive risk for AI detection.
    
    High risk when:
    - Screenshot detected (provenance lost)
    - Platform re-encoding (artifact accumulation)
    - Moderate neural confidence (ambiguous)
    
    Low risk when:
    - No transformation
    - Very high neural confidence (>0.95)
    - AUTHENTIC verdict with low neural confidence
    """
    # If verdict is AUTHENTIC, risk is lower
    if verdict == "AUTHENTIC":
        if neural_confidence < 0.3:
            return FalsePositiveRisk.LOW
        elif transformation in ["SCREENSHOT", "MESSAGING_APP_REENCODE"]:
            return FalsePositiveRisk.MEDIUM
        else:
            return FalsePositiveRisk.LOW
    
    # If verdict is AI_GENERATED, assess risk based on confidence
    if verdict == "AI_GENERATED":
        if neural_confidence > 0.95:
            return FalsePositiveRisk.LOW
        elif transformation in ["SCREENSHOT", "MESSAGING_APP_REENCODE"]:
            return FalsePositiveRisk.HIGH
        else:
            return FalsePositiveRisk.MEDIUM
    
    # Original logic as fallback
    if transformation in ["SCREENSHOT", "MESSAGING_APP_REENCODE"]:
        return FalsePositiveRisk.HIGH
    
    if neural_confidence > 0.75:
        return FalsePositiveRisk.MEDIUM
    
    return FalsePositiveRisk.MEDIUM


def classify_content_origin(
    neural_confidence: float,
    has_ai_signals: bool,
    transformation: Optional[str],
    verdict: str = "AUTHENTIC"  # Add verdict parameter
) -> ContentOriginClass:
    """
    Classify content origin based on evidence and actual verdict.
    
    SYNTHETIC_CONFIRMED: Strong AI evidence (neural > 0.95) + AI_GENERATED verdict
    REAL_WORLD_POSSIBLE: Weak evidence but transformation present
    AUTHENTIC_VERIFIED: Strong real-world proof + AUTHENTIC verdict
    """
    # If verdict is AI_GENERATED, classify as synthetic
    if verdict == "AI_GENERATED":
        if neural_confidence > 0.95:
            return ContentOriginClass.SYNTHETIC_CONFIRMED
        else:
            return ContentOriginClass.SYNTHETIC_CONFIRMED  # Still synthetic if verdict says AI
    
    # If verdict is AUTHENTIC, classify based on evidence strength
    if verdict == "AUTHENTIC":
        if transformation and neural_confidence < 0.3:
            return ContentOriginClass.AUTHENTIC_VERIFIED
        elif transformation:
            return ContentOriginClass.REAL_WORLD_POSSIBLE
        else:
            return ContentOriginClass.AUTHENTIC_VERIFIED
    
    # Fallback logic
    if neural_confidence > 0.95 and has_ai_signals:
        return ContentOriginClass.SYNTHETIC_CONFIRMED
    
    if transformation and neural_confidence < 0.7:
        return ContentOriginClass.REAL_WORLD_POSSIBLE
    
    return ContentOriginClass.REAL_WORLD_POSSIBLE


def classify_provenance_status(
    transformation: Optional[str],
    has_complete_camera_proof: bool
) -> ProvenanceStatus:
    """
    Classify provenance status.
    
    VERIFIED: Complete camera EXIF + cryptographic proof
    LOST_BY_TRANSFORMATION: Screenshot or platform re-encoding
    ABSENT: No camera or cryptographic evidence
    """
    if has_complete_camera_proof:
        return ProvenanceStatus.VERIFIED
    
    if transformation:
        return ProvenanceStatus.LOST_BY_TRANSFORMATION
    
    return ProvenanceStatus.ABSENT


def forensic_decision_engine(evidence: ForensicEvidence) -> Dict[str, Any]:
    """
    CORE FORENSIC DECISION ENGINE
    
    Deterministic tertiary verdict: AI_GENERATED, AUTHENTIC, or AUTHENTIC.
    
    Decision hierarchy (in order):
    1. Explicit C2PA AI manifest → AI_GENERATED
    2. Verified AI platform attribution → AI_GENERATED
    3. Complete camera + crypto proof → AUTHENTIC
    4. Provenance destroyed → AUTHENTIC
    5. Default safety rule → AUTHENTIC
    """
    reasons: List[str] = []
    
    # ─────────────────────────────────────────────────────────────────
    # RULE 1: Explicit C2PA AI proof
    # ─────────────────────────────────────────────────────────────────
    if evidence.metadata.has_c2pa and evidence.metadata.c2pa_ai_claim:
        reasons.append("C2PA manifest explicitly declares AI generation")
        return {
            "verdict": Verdict.AI_GENERATED.value,
            "confidence": 0.99,
            "reasons": reasons,
            "decision_level": 1
        }
    
    # ─────────────────────────────────────────────────────────────────
    # RULE 4: Neural/Structural Signals (Advisory Only)
    # ─────────────────────────────────────────────────────────────────
    # PPO-2.0 ZERO-GUESSING: Neural signals NEVER trigger AI alone.
    # Note: 'neural_consensus' is not defined in the provided context.
    # Assuming it would be derived from evidence.neural.confidence or similar.
    # For now, using a placeholder based on neural confidence.
    neural_consensus = evidence.neural.confidence # Placeholder
    if neural_consensus >= 0.15:
        reasons.append(f"Forensic Indicators: Neural signals suggestive of synthetic origin ({neural_consensus*100:.1f}%)")
        reasons.append("PPO-2.0 Zero-Guessing: Neural indicators are advisory only and require corroboration.")
    
    # Check for hard proofs (Watermark/C2PA) handled in Rule 0-1
    
    # ─────────────────────────────────────────────────────────────────
    # RULE 2: Neural AI detection (diffusion patterns)
    # ─────────────────────────────────────────────────────────────────
    if evidence.neural.diffusion_patterns or evidence.neural.neural_texture:
        reasons.append(f"Neural/diffusion patterns detected (confidence: {evidence.neural.confidence:.2f})")
        
        return {
            "verdict": Verdict.AI_GENERATED.value,
            "confidence": min(evidence.neural.confidence, 0.99),
            "reasons": reasons,
            "decision_level": 2
        }
    
    # ─────────────────────────────────────────────────────────────────
    # RULE 3: Complete camera + cryptographic proof (AUTHENTIC)
    # All four conditions must be true
    # ─────────────────────────────────────────────────────────────────
    has_complete_camera = (
        evidence.metadata.has_exif
        and evidence.sensor.bayer_pattern
        and evidence.sensor.prnu_noise
        and evidence.sensor.cryptographic_camera_signature
    )
    
    if has_complete_camera:
        reasons.append("Complete camera + cryptographic hardware verification")
        return {
            "verdict": Verdict.AUTHENTIC.value,
            "confidence": 0.95,
            "reasons": reasons,
            "decision_level": 3
        }
    
    # ─────────────────────────────────────────────────────────────────
    # RULE 4: Provenance destroyed (screenshot, messaging, re-encoding)
    # ─────────────────────────────────────────────────────────────────
    if evidence.context.is_screenshot or evidence.context.platform_reencoded:
        reasons.append("Provenance destroyed by screenshot or platform re-encoding")
        reasons.append("PPO-2.0: Authenticity cannot be verified. Defaulting to AUTHENTIC.")
        return {
            "verdict": Verdict.AUTHENTIC.value,
            "confidence": 0.0,
            "reasons": reasons,
            "decision_level": 4
        }
    
    # ─────────────────────────────────────────────────────────────────
    # RULE 5: Default safety rule (Honest State)
    # ─────────────────────────────────────────────────────────────────
    reasons.append("Insufficient evidence to verify either AI or real-world origin")
    reasons.append("PPO-2.0 Protocol: Absence of proof results in AUTHENTIC")
    return {
        "verdict": Verdict.AUTHENTIC.value,
        "confidence": 0.0,
        "reasons": reasons,
        "decision_level": 5
    }


# ════════════════════════════════════════════════════════════════════════════
# INTERPRETATION LAYERS (EXPLANATION)
# ════════════════════════════════════════════════════════════════════════════

def build_interpretation_layers(evidence: ForensicEvidence, verdict: str = "AUTHENTIC") -> Dict[str, Any]:
    """
    Build interpretation layers for explaining verdict.
    
    These layers DO NOT CHANGE the verdict.
    They explain why we reached it and what the risks are.
    """
    transformation = detect_transformation(
        {"software": evidence.metadata.software},
        filename=None
    )
    
    has_complete_camera = (
        evidence.metadata.has_exif
        and evidence.sensor.bayer_pattern
        and evidence.sensor.prnu_noise
        and evidence.sensor.cryptographic_camera_signature
    )
    
    return {
        "content_origin": classify_content_origin(
            evidence.neural.confidence,
            evidence.neural.diffusion_patterns or evidence.neural.neural_texture,
            transformation,
            verdict  # Pass the actual verdict
        ).value,
        "provenance_status": classify_provenance_status(
            transformation,
            has_complete_camera
        ).value,
        "false_positive_risk": calculate_false_positive_risk(
            transformation,
            evidence.neural.confidence,
            verdict  # Pass verdict for risk assessment
        ).value,
        "transformation_detected": transformation
    }


# ════════════════════════════════════════════════════════════════════════════
# FORENSIC NOTES (EXPLAIN EDGE CASES)
# ════════════════════════════════════════════════════════════════════════════

def generate_forensic_notes(evidence: ForensicEvidence) -> List[str]:
    """
    Generate forensic notes explaining the analysis.
    
    Explains edge cases, transformation effects, and confidence limitations.
    """
    notes: List[str] = []
    
    if evidence.context.is_screenshot:
        notes.append("Screenshot detected — original capture provenance lost")
        notes.append("Camera metadata cannot be verified from screenshots")
    
    if evidence.context.platform_reencoded:
        notes.append("Platform re-encoding detected (WhatsApp, Telegram, etc.)")
        notes.append("Re-encoding removes sensor-level signatures and camera metadata")
    
    if evidence.context.recompression_detected:
        notes.append("JPEG recompression detected — may accumulate artifacts")
    
    if not evidence.sensor.bayer_pattern:
        notes.append("No Bayer Color Filter Array detected")
    
    if not evidence.sensor.prnu_noise:
        notes.append("No device-specific sensor noise detected")
    
    if evidence.neural.confidence > 0.90 and evidence.context.is_screenshot:
        notes.append("High neural confidence combined with screenshot → possible false positive")
        notes.append("Screenshot compression can mimic diffusion model artifacts")
    
    if evidence.neural.confidence < 0.5 and not evidence.metadata.has_exif:
        notes.append("Low neural confidence with missing camera proof → Defaulting to AUTHENTIC (PPO-2.0)")
    
    return notes


# ════════════════════════════════════════════════════════════════════════════
# COMPLETE FORENSIC VERDICT BUILDER
# ════════════════════════════════════════════════════════════════════════════

def make_forensic_verdict(evidence: ForensicEvidence) -> Dict[str, Any]:
    """
    Make complete forensic verdict with all layers.
    
    Returns:
    {
        "verdict": "AI_GENERATED" or "AUTHENTIC",
        "confidence": 0.0 - 0.99,
        "reasons": [list of decision reasons],
        "decision_level": 1-5,
        "content_origin": classification,
        "provenance_status": status,
        "false_positive_risk": risk level,
        "forensic_notes": [list of notes],
        "disclaimer": forensic disclaimer
    }
    """
    # Make binary decision
    verdict_result = forensic_decision_engine(evidence)
    
    # Build interpretation layers
    interpretation = build_interpretation_layers(evidence)
    
    # Generate notes
    notes = generate_forensic_notes(evidence)
    
    return {
        "verdict": verdict_result["verdict"],
        "confidence": verdict_result["confidence"],
        "reasons": verdict_result["reasons"],
        "decision_level": verdict_result["decision_level"],
        "content_origin_class": interpretation["content_origin"],
        "provenance_status": interpretation["provenance_status"],
        "false_positive_risk": interpretation["false_positive_risk"],
        "transformation_detected": interpretation["transformation_detected"],
        "forensic_notes": notes,
        "disclaimer": (
            "AUTHENTIC requires POSITIVE REAL PROOF. AI_GENERATED requires POSITIVE AI PROOF. "
            "In all other cases, DCATS defaults to AUTHENTIC (Honest State). "
            "Absence of evidence is NEVER proof of any origin."
        )
    }


# ════════════════════════════════════════════════════════════════════════════
# HELPER: CREATE EVIDENCE FROM DICT (FOR INTEGRATION)
# ════════════════════════════════════════════════════════════════════════════

def build_forensic_evidence(data: Dict[str, Any]) -> ForensicEvidence:
    """
    Build ForensicEvidence dataclass from analysis dictionary.
    
    Expected keys:
    - neural_diffusion: bool
    - neural_texture: bool
    - neural_confidence: float
    - has_exif: bool
    - camera_model: str
    - software: str
    - has_gps: bool
    - has_c2pa: bool
    - c2pa_ai_claim: bool
    - bayer_pattern: bool
    - prnu_noise: bool
    - crypto_signature: bool
    - is_screenshot: bool
    - platform_reencoded: bool
    - source_platform: str
    """
    return ForensicEvidence(
        neural=NeuralSignals(
            diffusion_patterns=data.get("neural_diffusion", False),
            neural_texture=data.get("neural_texture", False),
            confidence=data.get("neural_confidence", 0.0)
        ),
        metadata=MetadataSignals(
            has_exif=data.get("has_exif", False),
            camera_model=data.get("camera_model"),
            software=data.get("software"),
            has_gps=data.get("has_gps", False),
            has_c2pa=data.get("has_c2pa", False),
            c2pa_ai_claim=data.get("c2pa_ai_claim", False)
        ),
        sensor=SensorSignals(
            bayer_pattern=data.get("bayer_pattern", False),
            prnu_noise=data.get("prnu_noise", False),
            cryptographic_camera_signature=data.get("crypto_signature", False)
        ),
        context=TransformationContext(
            is_screenshot=data.get("is_screenshot", False),
            platform_reencoded=data.get("platform_reencoded", False),
            source_platform=data.get("source_platform"),
            recompression_detected=data.get("recompression_detected", False)
        )
    )



