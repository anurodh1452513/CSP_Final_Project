"""
COMPRESSION DETECTION MODULE (FORENSIC-SAFE)
Detects destructive recompression that invalidates sensor-level analysis.
THIS MODULE NEVER DECIDES AI vs AUTHENTIC.
"""

import numpy as np
from PIL import Image
import logging

logger = logging.getLogger("forensics")

def detect_compression_level(img: Image.Image) -> dict:
    """
    Detects whether forensic signals (PRNU, CFA, noise) are likely destroyed.
    Compression is treated as a LIMITATION, not evidence.
    """
    try:
        indicators = []
        degradation_score = 0.0

        # ------------------------------------------------------------
        # 1. Metadata Hints (NON-DECISIONAL)
        # ------------------------------------------------------------
        if hasattr(img, "info"):
            info_str = str(img.info).lower()
            for tag in ("whatsapp", "facebook", "instagram", "messenger"):
                if tag in info_str:
                    degradation_score += 0.4
                    indicators.append("Known platform recompression signature detected")
                    break

        # ------------------------------------------------------------
        # 2. Resolution Risk Assessment (Small images are fragile)
        # ------------------------------------------------------------
        width, height = img.size
        if width < 512 or height < 512:
            degradation_score += 0.4
            indicators.append("Low resolution – forensic signals likely degraded")

        # ------------------------------------------------------------
        # 3. JPEG Block Artifact Sampling (Resolution-aware)
        # ------------------------------------------------------------
        gray = np.array(img.convert("L"), dtype=np.float32)
        h, w = gray.shape

        if h >= 64 and w >= 64:
            v1 = gray[8:h:8, :]
            v2 = gray[7:h:8, :]
            min_v = min(v1.shape[0], v2.shape[0])

            h1 = gray[:, 8:w:8]
            h2 = gray[:, 7:w:8]
            min_h = min(h1.shape[1], h2.shape[1])

            if min_v > 0 and min_h > 0:
                edge_energy = (
                    np.abs(v1[:min_v] - v2[:min_v]).mean() +
                    np.abs(h1[:, :min_h] - h2[:, :min_h]).mean()
                ) / 2.0

                if edge_energy > 6.0:
                    degradation_score += 0.5
                    indicators.append("Severe JPEG macroblock artifacts detected")
                elif edge_energy > 3.5:
                    degradation_score += 0.3
                    indicators.append("Moderate recompression artifacts detected")

        # ------------------------------------------------------------
        # 4. Chroma Resolution Loss (Supportive only)
        # ------------------------------------------------------------
        if img.mode == "RGB":
            rgb = np.array(img, dtype=np.float32)
            cb = 0.5 * rgb[:, :, 0] - 0.418 * rgb[:, :, 1] - 0.081 * rgb[:, :, 2]
            cr = -0.168 * rgb[:, :, 0] - 0.331 * rgb[:, :, 1] + 0.5 * rgb[:, :, 2]

            chroma_var = (np.std(cb) + np.std(cr)) / 2.0
            if chroma_var < 12.0:
                degradation_score += 0.3
                indicators.append("Severe chroma subsampling (4:2:0)")

        # ------------------------------------------------------------
        # FINAL FORENSIC INTERPRETATION
        # ------------------------------------------------------------
        degradation_score = min(degradation_score, 1.0)
        signals_destroyed = degradation_score >= 0.6

        return {
            "compression_score": round(degradation_score, 3),
            "signals_destroyed": signals_destroyed,
            "forensic_status": (
                "FORENSICALLY_DEGRADED" if signals_destroyed else "ANALYZABLE"
            ),
            "indicators": indicators,
            "note": (
                "Compression prevents reliable authenticity verification"
                if signals_destroyed else
                "Compression within acceptable forensic limits"
            )
        }

    except Exception as e:
        logger.warning(f"Compression detection failed: {e}")
        return {
            "compression_score": 0.0,
            "signals_destroyed": True,
            "forensic_status": "UNKNOWN",
            "indicators": ["Compression analysis failed"],
            "note": "Forensic reliability cannot be established"
        }



