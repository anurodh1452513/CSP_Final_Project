"""
DCATS Forensic Models - Verdict Definitions
These models enforce tutor-approved verdict classifications.
"""

from enum import Enum
from dataclasses import dataclass
from typing import Optional


class Verdict(Enum):
    AI_GENERATED = "AI_GENERATED"
    AUTHENTIC = "AUTHENTIC"


@dataclass(frozen=True)
class VerdictResult:
    """Immutable verdict result - cannot be modified after creation."""
    label: str
    color: str
    severity: str


# Verdict to display mapping (AUTHORITATIVE)
VERDICT_DISPLAY_MAP = {
    Verdict.AI_GENERATED: VerdictResult(
        label="AI GENERATED",
        color="RED",
        severity="HIGH"
    ),
    Verdict.AUTHENTIC: VerdictResult(
        label="AUTHENTIC",
        color="GREEN",
        severity="LOW"
    ),
}

@dataclass
class NeuralSignals:
    diffusion_patterns: bool
    neural_texture: bool
    confidence: float  # 0.0 – 1.0

@dataclass
class MetadataSignals:
    has_exif: bool
    camera_make: Optional[str]
    camera_model: Optional[str]
    software: Optional[str]
    has_gps: bool
    has_c2pa: bool
    c2pa_ai_claim: bool
    dpi: Optional[int] = None  # Resolution: 96=screenshot, 300+=print/professional
    color_profile: Optional[str] = None  # sRGB common in screenshots
    filename: Optional[str] = None  # Original filename to detect screenshot patterns
    aspect_ratio: Optional[str] = None  # Screen aspect ratio for screenshot detection

@dataclass
class SensorSignals:
    bayer_pattern: bool
    prnu_noise: bool
    cryptographic_camera_signature: bool
    camera_like_noise: bool = False  # Camera-like noise patterns detected

@dataclass
class ContextSignals:
    is_screenshot: bool
    platform_reencoded: bool
    source_platform: Optional[str]
    platform_source: Optional[str] = None  # For AI platform detection

@dataclass
class ForensicInput:
    neural: NeuralSignals
    metadata: MetadataSignals
    sensor: SensorSignals
    context: ContextSignals


