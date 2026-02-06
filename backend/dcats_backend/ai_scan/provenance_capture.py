"""
AI Content Provenance Capture (METHOD 1 - Highest Reliability)
Implements forensically honest acquisition tracking per industry guidelines.

CRITICAL: Provenance data must be captured BEFORE file enters the system.
This module provides utilities to preserve origin evidence.
"""

import hashlib
import logging
from datetime import datetime
from typing import Dict, Optional, Any
from dataclasses import dataclass, asdict
import json

logger = logging.getLogger(__name__)


@dataclass
class ProvenanceRecord:
    """
    METHOD 1: Capture provenance before download (Gold Standard)
    
    When you control the acquisition step, preserve:
    - Original filename
    - HTTP headers (Content-Type, Server, Date, etc.)
    - Exact download timestamp
    - Cryptographic checksum (SHA-256)
    
    Result: Near-absolute attribution certainty
    Platform source + intact metadata + hash = strong forensic provenance
    """
    # Core identifiers
    sha256_hash: str
    original_filename: str
    acquisition_timestamp: str
    
    # Source tracking
    source_url: Optional[str] = None
    source_platform: Optional[str] = None  # "openai", "midjourney", "adobe_firefly", etc.
    http_headers: Optional[Dict[str, str]] = None
    
    # Platform-specific markers (METHOD 2)
    c2pa_detected: bool = False
    c2pa_manifest: Optional[Dict[str, Any]] = None
    content_credentials: Optional[str] = None
    
    # Acquisition method
    acquisition_method: str = "unknown"  # "direct_download", "api_fetch", "upload", "screenshot"
    
    # Warnings
    provenance_warnings: Optional[list] = None
    
    def __post_init__(self):
        if self.provenance_warnings is None:
            self.provenance_warnings = []
        
        # Validate acquisition method
        if self.acquisition_method == "screenshot":
            self.provenance_warnings.append(
                "SCREENSHOT: Provenance destroyed. Use METHOD 3 (multi-engine consensus) + METHOD 4 (OSINT)."
            )
        elif self.acquisition_method == "unknown":
            self.provenance_warnings.append(
                "UNKNOWN_ACQUISITION: Cannot verify original source. Attribution confidence reduced."
            )
    
    def get_confidence_level(self) -> str:
        """
        Return confidence level based on provenance quality.
        
        Returns:
            - "GOLD": Direct download with full headers from known AI platform
            - "HIGH": Direct download with partial metadata
            - "MEDIUM": Upload with preserved metadata
            - "LOW": Screenshot or stripped metadata
            - "NONE": No provenance data available
        """
        if self.acquisition_method == "screenshot":
            return "LOW"
        
        if self.source_platform and self.http_headers and self.acquisition_method == "direct_download":
            return "GOLD"
        
        if self.source_url and self.http_headers:
            return "HIGH"
        
        if self.original_filename and self.acquisition_method == "upload":
            return "MEDIUM"
        
        return "NONE"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage."""
        data = asdict(self)
        data['confidence_level'] = self.get_confidence_level()
        return data
    
    def to_json(self) -> str:
        """Serialize to JSON."""
        return json.dumps(self.to_dict(), indent=2)


def compute_file_hash(file_path: str) -> str:
    """
    Compute SHA-256 hash of file for provenance tracking.
    
    Args:
        file_path: Path to file
    
    Returns:
        SHA-256 hash as hex string
    """
    sha256 = hashlib.sha256()
    try:
        with open(file_path, 'rb') as f:
            while chunk := f.read(8192):
                sha256.update(chunk)
        return sha256.hexdigest()
    except Exception as e:
        logger.error(f"Failed to compute hash for {file_path}: {e}")
        return ""


def create_provenance_record(
    file_path: str,
    original_filename: str,
    acquisition_method: str = "upload",
    source_url: Optional[str] = None,
    source_platform: Optional[str] = None,
    http_headers: Optional[Dict[str, str]] = None
) -> ProvenanceRecord:
    """
    Create a provenance record for uploaded/downloaded content.
    
    Args:
        file_path: Path to the file
        original_filename: Original filename before any processing
        acquisition_method: How the file was obtained
        source_url: URL if downloaded
        source_platform: Known AI platform (openai, midjourney, etc.)
        http_headers: HTTP headers from download
    
    Returns:
        ProvenanceRecord with computed hash and metadata
    """
    sha256_hash = compute_file_hash(file_path)
    timestamp = datetime.utcnow().isoformat() + "Z"
    
    return ProvenanceRecord(
        sha256_hash=sha256_hash,
        original_filename=original_filename,
        acquisition_timestamp=timestamp,
        source_url=source_url,
        source_platform=source_platform,
        http_headers=http_headers,
        acquisition_method=acquisition_method
    )


def validate_provenance_integrity(
    current_hash: str,
    recorded_hash: str
) -> bool:
    """
    Verify file hasn't been modified since provenance capture.
    
    Args:
        current_hash: Current file SHA-256
        recorded_hash: Recorded SHA-256 from provenance record
    
    Returns:
        True if hashes match, False otherwise
    """
    if not current_hash or not recorded_hash:
        logger.warning("Missing hash data for provenance validation")
        return False
    
    matches = current_hash.lower() == recorded_hash.lower()
    if not matches:
        logger.warning(
            f"Provenance integrity violation: "
            f"recorded={recorded_hash[:8]}... current={current_hash[:8]}..."
        )
    return matches


# Platform detection utilities
AI_PLATFORM_MARKERS = {
    "openai": ["dalle", "chatgpt", "openai"],
    "midjourney": ["midjourney", "mj"],
    "adobe_firefly": ["firefly", "adobe"],
    "stable_diffusion": ["stable-diffusion", "stablediffusion", "sd-"],
    "google_gemini": ["gemini", "google.ai", "bard", "imagefx", "synthid"],
}


def detect_ai_platform_from_url(url: str) -> Optional[str]:
    """
    Detect AI platform from URL.
    
    Args:
        url: Source URL
    
    Returns:
        Platform name or None
    """
    if not url:
        return None
    
    url_lower = url.lower()
    for platform, markers in AI_PLATFORM_MARKERS.items():
        if any(marker in url_lower for marker in markers):
            return platform
    
    return None


def detect_ai_platform_from_filename(filename: str) -> Optional[str]:
    """
    Detect AI platform from filename patterns.
    
    Args:
        filename: Original filename
    
    Returns:
        Platform name or None
    """
    if not filename:
        return None
    
    filename_lower = filename.lower()
    for platform, markers in AI_PLATFORM_MARKERS.items():
        if any(marker in filename_lower for marker in markers):
            return platform
    
    return None
