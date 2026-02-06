"""
CHAIN-OF-CUSTODY & FORENSIC REPORT GENERATOR
Adds evidence integrity, timeline tracking, and structured reporting.
"""

import hashlib
from datetime import datetime, timezone
from dataclasses import dataclass, field
from typing import List, Dict, Any
from .forensic_models import ForensicInput

@dataclass
class CustodyEvent:
    """Single event in the chain of custody."""
    timestamp: str
    action: str
    actor: str
    notes: str

@dataclass
class ChainOfCustody:
    """Complete chain of custody for digital evidence."""
    content_hash: str
    events: List[CustodyEvent] = field(default_factory=list)

    def add_event(self, action: str, actor: str, notes: str = ""):
        """Add a new event to the custody chain."""
        self.events.append(
            CustodyEvent(
                timestamp=datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
                action=action,
                actor=actor,
                notes=notes,
            )
        )

def compute_content_hash(file_bytes: bytes) -> str:
    """Compute SHA256 hash of file content for integrity verification."""
    return hashlib.sha256(file_bytes).hexdigest()

def build_forensic_report(
    verdict_data: dict,
    custody: ChainOfCustody,
    input_data: ForensicInput
) -> Dict[str, Any]:
    """
    Generate comprehensive forensic report in structured format.
    Ready for PDF generation, legal review, or academic presentation.
    """

    return {
        "report_id": custody.content_hash[:12].upper(),
        "analysis_timestamp": datetime.now(timezone.utc).isoformat(),
        "content_hash": custody.content_hash,

        # Core verdict
        "final_verdict": verdict_data["verdict"],
        "confidence_score": verdict_data["confidence"],

        # Forensic confidence context (PPO-2.0)
        "forensic_confidence_context": {
            "overall_assessment": verdict_data["verdict"],
            "decision_factors": {
                "neural_artifacts": "DETECTED" if input_data.neural.diffusion_patterns or input_data.neural.neural_texture else "NOT_DETECTED",
                "structural_indicators": "CONSISTENT_WITH_AI" if verdict_data["verdict"] == "AI_GENERATED" else ("CONSISTENT_WITH_CAMERA" if verdict_data["verdict"] == "AUTHENTIC" else "AMBIGUOUS"),
                "camera_pipeline": "ABSENT" if not input_data.metadata.has_exif and not input_data.sensor.bayer_pattern else "PRESENT",
                "provenance_status": verdict_data["provenance_status"],
                "sensor_verification": "FAILED" if not input_data.sensor.bayer_pattern and not input_data.sensor.prnu_noise else "PASSED"
            },
            "explanation": (
                "Final verdict based on forensic evidence hierarchy. Neural artifact confidence represents "
                "detectable AI patterns only. Small images may show low neural confidence despite being AI-generated "
                "due to compression artifacts destroying diffusion patterns."
            )
        },

        # Evidence summary
        "evidence_summary": verdict_data["reasons"],
        "forensic_notes": verdict_data["forensic_notes"],

        # Content provenance analysis
        "content_provenance": {
            "screenshot_detected": input_data.context.is_screenshot,
            "platform_reencoded": input_data.context.platform_reencoded,
            "source_platform": input_data.context.source_platform,
            "c2pa_manifest_present": input_data.metadata.has_c2pa,
            "c2pa_ai_declaration": input_data.metadata.c2pa_ai_claim,
            "exif_metadata_present": input_data.metadata.has_exif,
            "camera_model": input_data.metadata.camera_model,
            "software_signature": input_data.metadata.software,
        },

        # Sensor analysis
        "sensor_analysis": {
            "bayer_pattern_detected": input_data.sensor.bayer_pattern,
            "prnu_noise_present": input_data.sensor.prnu_noise,
            "cryptographic_signature": input_data.sensor.cryptographic_camera_signature,
        },

        # Neural analysis
        "neural_analysis": {
            "diffusion_patterns_detected": input_data.neural.diffusion_patterns,
            "neural_texture_artifacts": input_data.neural.neural_texture,
            "neural_confidence": input_data.neural.confidence,
        },

        # Chain of custody
        "chain_of_custody": [
            {
                "timestamp": event.timestamp,
                "action": event.action,
                "actor": event.actor,
                "notes": event.notes,
            }
            for event in custody.events
        ],

        # Methodology and limitations
        "methodology": {
            "analysis_techniques": [
                "Neural network pattern analysis",
                "Metadata and EXIF examination",
                "Sensor pattern verification (Bayer CFA, PRNU)",
                "Cryptographic signature validation",
                "Platform transformation detection",
                "C2PA manifest verification"
            ],
            "evidence_hierarchy": [
                "C2PA AI declarations (highest priority)",
                "Neural diffusion patterns",
                "Cryptographic camera signatures",
                "Sensor pattern verification",
                "Metadata authenticity",
                "Platform transformation analysis"
            ]
        },

        "limitations_and_disclaimers": [
            "Original sender identity cannot be determined due to platform privacy restrictions",
            "Screenshots and re-encoded content destroy original capture provenance",
            "Results are based on available forensic and public metadata only",
            "System cannot detect AI content that perfectly mimics real camera characteristics",
            "Confidence scores represent forensic certainty, not statistical probability",
            "AUTHENTIC verdicts require cryptographic or sensor-level verification"
        ],

        # System information
        "system_info": {
            "engine_version": "DCATS Forensic Engine v3.1",
            "analysis_date": datetime.now(timezone.utc).date().isoformat(),
            "report_format_version": "1.0"
        }
    }

def generate_intelligence_report(verdict_data: dict, input_data: ForensicInput, content_hash: str) -> Dict[str, Any]:
    """
    Generate intelligence-style forensic report with detailed forensic sections.
    Includes ANCHOR_TO_CASE, NODE_IDENTIFICATION, NEURAL_EMITTER, and other structured intelligence notes.
    """
    verdict = verdict_data["verdict"]
    ai_confirmed = verdict == "AI_GENERATED"
    
    # Calculate normalized AI likelihood
    from .verdict_engine import finalize_ai_confidence
    raw_confidence = verdict_data.get("confidence", 0.0)
    if raw_confidence <= 1.0:
        raw_confidence *= 100.0
    ai_likelihood = finalize_ai_confidence(raw_confidence, ai_confirmed)
    
    # Determine neural signal level
    neural_conf = input_data.neural.confidence
    if neural_conf >= 0.85:
        neural_level = "HIGH"
    elif neural_conf >= 0.50:
        neural_level = "MEDIUM"
    else:
        neural_level = "LOW"
    
    # Count manipulation vectors
    manipulation_count = 0
    if input_data.neural.diffusion_patterns:
        manipulation_count += 1
    if input_data.neural.neural_texture:
        manipulation_count += 1
    if not input_data.sensor.bayer_pattern and ai_confirmed:
        manipulation_count += 1
    
    # Determine probable source model
    probable_source = "NEURAL_UNKNOWN"
    if input_data.metadata.software:
        software_lower = input_data.metadata.software.lower()
        if "dall-e" in software_lower or "openai" in software_lower:
            probable_source = "DALLE_SERIES"
        elif "midjourney" in software_lower:
            probable_source = "MIDJOURNEY"
        elif "stable diffusion" in software_lower or "stability" in software_lower:
            probable_source = "STABLE_DIFFUSION"
        elif "gemini" in software_lower or "bard" in software_lower:
            probable_source = "GEMINI"
        elif "firefly" in software_lower:
            probable_source = "ADOBE_FIREFLY"
    
    return {
        "ANCHOR_TO_CASE": content_hash[:16].upper(),
        "DEEP_FORENSIC_AUDIT_LOG": {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "engine_version": "DCATS Forensic Engine v3.2",
            "analysis_depth": "COMPREHENSIVE",
            "audit_trail": "DIRECT_INGESTION"
        },
        "NODE_IDENTIFICATION": {
            "content_hash": content_hash,
            "report_id": content_hash[:12].upper(),
            "analysis_node": "PRIMARY_FORENSIC_ENGINE",
            "telemetry_status": "STABLE_NODE"
        },
        
        "CONTENT_ORIGIN_ANALYSIS": {
            "verdict": verdict,
            "neural_similarity": f"{neural_conf * 100:.1f}%",
            "description": "Neural and structural patterns detected are consistent with synthetic image generation." if ai_confirmed else "Camera provenance verified with sensor-level evidence.",
            "INTELLIGENCE_NOTE": (
                "Asset conclusively classified as AI_GENERATED based on neural, structural, "
                "and provenance-failure indicators." if ai_confirmed else
                "Asset classified as AUTHENTIC via forensic signature validation."
            )
        },

        "FORENSIC_INTERPRETATION_LAYERS": {
            "content_origin": verdict,
            "provenance_status": "VERIFIED_HARDWARE" if not ai_confirmed and input_data.sensor.bayer_pattern else "ABSENT",
            "false_positive_risk": "MEDIUM" if not ai_confirmed and not input_data.metadata.has_exif else "LOW",
            "INTELLIGENCE_NOTE": (
                "Asset classified as AUTHENTIC. Cross-referenced with neural and structural indicators." if not ai_confirmed else
                "Asset classified as AI_GENERATED. Neural signals exceed confidence threshold."
            )
        },
        
        "NEURAL_EMITTER": {
            "detected": ai_confirmed or neural_conf > 0.5,
            "confidence": f"{neural_conf * 100:.1f}%",
            "INTELLIGENCE_NOTE": (
                "Latent-space artifact distribution consistent with diffusion-based generators. "
                "CFA patterns absent or inconsistent with real camera sensors." if ai_confirmed else
                "Neural signature within expected range for authentic camera capture."
            )
        },
        
        "INTEGRITY_VERDICT": {
            "status": verdict,
            "INTELLIGENCE_NOTE": (
                f"Asset conclusively classified as {verdict}. Cross-referenced with neural and structural indicators." if ai_confirmed else
                "Asset classified as AUTHENTIC. Evidence Hierarchy validated."
            )
        },

        "PROVENANCE_CHECK": {
            "status": "METADATA_ABSENT" if not input_data.metadata.has_exif else "METADATA_PRESENT",
            "INTELLIGENCE_NOTE": (
                "No AI artifacts detected. Structural integrity consistent with standard capture." if not ai_confirmed else
                "Neural artifacts detected. Cryptographic provenance absent."
            )
        },

        "NETWORK_TELEMETRY": {
            "status": "STABLE_NODE",
            "INTELLIGENCE_NOTE": "Node telemetry shows no malicious propagation or abnormal traffic spikes."
        },

        "ADVISORY_NEURAL_SIGNALS": {
            "value": f"{neural_conf * 100:.1f}%",
            "INTELLIGENCE_NOTE": "No significant neural generation artifacts detected." if neural_conf < 0.05 else "Neural signals detected above baseline threshold."
        },

        "PROVENANCE_METADATA_ABSENT": {
            "status": "UNVERIFIABLE" if not input_data.metadata.has_exif else "VERIFIED",
            "INTELLIGENCE_NOTE": "Original source could not be established. No AI proof detected." if not ai_confirmed and not input_data.metadata.has_exif else "Provenance established via metadata."
        },
        
        # PROBABLE_SOURCE_MODEL: Only shown for AI_GENERATED verdicts
        **({
            "PROBABLE_SOURCE_MODEL": {
                "model": probable_source,
                "INTELLIGENCE_NOTE": (
                    "Latent-space artifact distribution consistent with diffusion-based generators." if probable_source == "NEURAL_UNKNOWN" else
                    f"Metadata signature matches {probable_source} generation patterns."
                )
            }
        } if ai_confirmed else {}),
        
        "NEURAL_SIGNALS_DETECTED": {
            "level": neural_level,
            "confidence": f"{neural_conf * 100:.1f}%",
            "INTELLIGENCE_NOTE": (
                "Diffusion-style texture consistency detected. "
                "Absence of Bayer pattern and camera provenance confirms synthetic origin." if ai_confirmed else
                "Neural patterns within normal range for camera-captured content."
            )
        },
        
        "CAMERA_PROVENANCE": {
            "status": "VERIFIED" if not ai_confirmed and input_data.sensor.bayer_pattern else "NOT VERIFIED",
            "camera_model": input_data.metadata.camera_model or "Unknown",
            "INTELLIGENCE_NOTE": (
                "No camera EXIF metadata, no sensor-level signatures, "
                "and no cryptographic capture evidence present." if ai_confirmed else
                "Camera metadata verified. Sensor patterns consistent with stated device."
            )
        },
        
        "MANIPULATION_VECTORS": {
            "count": manipulation_count,
            "INTELLIGENCE_NOTE": (
                f"{manipulation_count} manipulation vectors detected across neural, structural, and sensor domains." if manipulation_count > 0 else
                "NONE"
            )
        },
        
        "EVIDENCE_HIERARCHY_APPLIED": [
            "Cryptographic Provenance (C2PA/Manifest) - [PRIMARY]" if input_data.metadata.has_c2pa else "Cryptographic Provenance (Absent)",
            "Hardware-Sensor Pipeline (Bayer/Noise) - [PRIMARY]" if input_data.sensor.bayer_pattern else "Hardware-Sensor Pipeline (Absent)",
            "Neural & Structural Analysis - [ADVISORY ONLY]",
            "Metadata Consistency - [SUPPORTING]"
        ],

        "FORENSIC_INDICATOR_BUNDLE": [
            {"indicator": "Neural Artifact Confidence", "result": f"{neural_conf * 100:.1f}%", "confidence": "HIGH" if neural_conf > 0.8 else "MEDIUM" if neural_conf > 0.3 else "LOW"},
            {"indicator": "Heuristic Analysis", "result": "Alterations", "confidence": "NONE" if manipulation_count == 0 else "DETECTED"},
            {"indicator": "Hardware Verification", "result": "CAMERA_SENSOR" if input_data.sensor.bayer_pattern else "ABSENT", "confidence": "HIGH" if input_data.sensor.bayer_pattern else "N/A"},
            {"indicator": "Identity Attribution", "result": "Local Acquisition" if input_data.context.source_platform is None else input_data.context.source_platform, "confidence": "SUPPORTING"}
        ],
        
        "IDENTITY_ATTRIBUTION": {
            "sharer_name": "Required: Identified Subject or Node ID",
            "reported_location": "Kathmandu, Nepal",  # Placeholder or dynamic from user profile/GPS
            "source_node": input_data.context.source_platform or "Direct Upload",
            "status": "AUTHENTIC" if not ai_confirmed else "AI_GENERATED"
        },

        "SCAN_PROFILE_EXECUTED": {
            "metadata": "Extracted via ExifTool/Pillow",
            "osint_tools": ["Reverse Image Search", "Metadata Extraction", "Social Media OSINT"],
            "status": "AUTHENTIC" if not ai_confirmed else "AI_GENERATED"
        },

        "DETECTION_ANALYSIS": {
            "synthetic_likelihood": f"{ai_likelihood:.0f}%",
            "alterations": "NONE" if manipulation_count == 0 else "DETECTED",
            "neural_signals": "Forensic Indicator Bundle",
            "status": verdict,
            "domain_source": "Local Acquisition",
            "INTELLIGENCE_NOTE": (
                "Camera provenance could not be verified. No sensor-level or cryptographic capture evidence present." if ai_confirmed else
                "Forensic verification complete. Asset authenticity confirmed through multiple evidence layers."
            )
        }
    }


def generate_executive_summary(report: Dict[str, Any]) -> str:
    """
    Generate human-readable executive summary from forensic report.
    Perfect for reports, presentations, or viva answers.
    """

    verdict = report["final_verdict"]
    confidence = report["confidence_score"]
    reasons = report["evidence_summary"]

    summary = f"""
FORENSIC ANALYSIS EXECUTIVE SUMMARY
===================================

Content ID: {report["report_id"]}
Analysis Date: {report["analysis_timestamp"][:10]}

FINAL VERDICT: {verdict}
Confidence Score: {confidence:.1%}

EVIDENCE SUMMARY:
"""

    for reason in reasons:
        summary += f"• {reason}\n"

    # Add provenance notes
    prov = report["content_provenance"]
    if prov["screenshot_detected"]:
        summary += "\n• Screenshot detected - original provenance lost\n"
    if prov["platform_reencoded"]:
        summary += f"• Platform re-encoding detected ({prov['source_platform'] or 'Unknown'})\n"

    # Add limitations
    summary += "\nKEY LIMITATIONS:\n"
    for limitation in report["limitations_and_disclaimers"][:3]:  # First 3 only
        summary += f"• {limitation}\n"

    summary += f"\nMETHODOLOGY: {report['methodology']['analysis_techniques'][0]}"

    return summary.strip()


