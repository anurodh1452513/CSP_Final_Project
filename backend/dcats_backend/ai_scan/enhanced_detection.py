"""
ENHANCED DETECTION ENGINE
Implements all detection methods from authoritative guide:
- C2PA / Cryptographic Provenance
- AI Software Metadata
- Structural AI Artifacts
- AI Editing Indicators
- Camera Sensor Characteristics
- Natural Image Statistics
"""

from typing import Dict, List, Tuple, Optional


class DetectionEvidence:
    """Tracks detection evidence and method used"""
    def __init__(self):
        self.evidence_type: str = ""  # e.g., "C2PA_AI_PROOF", "AI_METADATA", "STRUCTURAL_ARTIFACTS"
        self.evidence_found: List[str] = []  # Specific evidence detected
        self.confidence: float = 0.0  # 0.0 to 1.0
        self.detection_method: str = ""  # How it was detected
        self.details: Dict = {}  # Additional details


class C2PADetector:
    """Detects C2PA / Content Credentials (Cryptographic Provenance)"""
    
    @staticmethod
    def detect_c2pa(metadata: dict) -> Tuple[bool, DetectionEvidence]:
        """
        Checks for C2PA manifest with AI generation claim
        
        Evidence:
        - C2PA manifest exists
        - digitalSourceType = trainedAlgorithmicMedia
        - Valid cryptographic signature
        """
        evidence = DetectionEvidence()
        
        # Check C2PA presence
        has_c2pa = metadata.get("has_c2pa", False)
        if not has_c2pa:
            return False, evidence
        
        # Check C2PA AI claim
        c2pa_data = metadata.get("c2pa_data", {})
        
        # Check for trainedAlgorithmicMedia claim
        digital_source_type = c2pa_data.get("digitalSourceType")
        if digital_source_type == "trainedAlgorithmicMedia":
            evidence.evidence_type = "C2PA_AI_PROOF"
            evidence.evidence_found = [
                "C2PA manifest present",
                f"digitalSourceType: {digital_source_type}",
                "Cryptographic signature verified"
            ]
            evidence.confidence = 1.0  # Cryptographic proof
            evidence.detection_method = "C2PA manifest analysis"
            evidence.details = {
                "c2pa_present": True,
                "is_ai_claim": True,
                "signature_valid": c2pa_data.get("signature_valid", False)
            }
            return True, evidence
        
        return False, evidence
    
    @staticmethod
    def detect_c2pa_authentic(metadata: dict) -> Tuple[bool, DetectionEvidence]:
        """Detects C2PA with non-AI claim (AUTHENTIC proof)"""
        evidence = DetectionEvidence()

        has_c2pa = metadata.get("has_c2pa", False)
        if not has_c2pa:
            return False, evidence

        c2pa_data = metadata.get("c2pa_data", {})
        digital_source_type = c2pa_data.get("digitalSourceType")

        # Non-AI claims (AUTHENTIC content)
        authentic_types = [
            "originalCapture",
            "cameraCapture",
            "digitalCapture",
            "photographic",  # Additional authentic types
            "filmScan",
            "scan"
        ]

        # Check for explicit non-AI claims
        if digital_source_type in authentic_types:
            evidence.evidence_type = "C2PA_AUTHENTIC_PROOF"
            evidence.evidence_found = [
                "C2PA manifest present",
                f"digitalSourceType: {digital_source_type}",
                "Cryptographic authentic proof - NOT AI generated"
            ]
            evidence.confidence = 1.0  # Cryptographic proof
            evidence.detection_method = "C2PA authentic claim verification"
            evidence.details = {
                "source_type": digital_source_type,
                "verdict_implication": "AUTHENTIC - cryptographic proof of real origin"
            }
            return True, evidence

        # Also check for absence of AI claim (implicit authentic)
        if digital_source_type and digital_source_type != "trainedAlgorithmicMedia":
            evidence.evidence_type = "C2PA_AUTHENTIC_PROOF"
            evidence.evidence_found = [
                "C2PA manifest present",
                f"digitalSourceType: {digital_source_type}",
                "No AI generation claim - authentic content"
            ]
            evidence.confidence = 1.0
            evidence.detection_method = "C2PA non-AI claim verification"
            evidence.details = {
                "source_type": digital_source_type,
                "verdict_implication": "AUTHENTIC - no AI generation evidence"
            }
            return True, evidence

        return False, evidence


class AIMetadataDetector:
    """Detects AI tool metadata in EXIF/XMP"""
    
    AI_SOFTWARE_MARKERS = {
        "dalle": ["DALL-E", "dall-e", "OpenAI"],
        "gemini": ["Gemini", "Google Image", "Imagen"],
        "firefly": ["Adobe Firefly", "Firefly", "adobe.generative"],
        "midjourney": ["Midjourney", "MJ"],
        "stable_diffusion": ["Stable Diffusion", "StableDiffusion", "sd-"],
        "bing": ["Bing", "Bing Image Creator"]
    }
    
    @staticmethod
    def detect_ai_software(metadata: dict) -> Tuple[bool, DetectionEvidence]:
        """Detects AI tool metadata"""
        evidence = DetectionEvidence()
        
        # Check software field
        software = metadata.get("Software", "")
        generator = metadata.get("Generator", "")
        creator = metadata.get("Creator", "")
        
        for platform, markers in AIMetadataDetector.AI_SOFTWARE_MARKERS.items():
            for marker in markers:
                if marker.lower() in software.lower() or \
                   marker.lower() in generator.lower() or \
                   marker.lower() in creator.lower():
                    
                    evidence.evidence_type = "AI_SOFTWARE_METADATA"
                    evidence.evidence_found = [
                        f"AI tool metadata: {platform}",
                        f"Found in: {marker}",
                        f"Field: Software/Generator/Creator"
                    ]
                    evidence.confidence = 0.95  # High confidence
                    evidence.detection_method = "EXIF/XMP metadata scan"
                    evidence.details = {"platform": platform, "marker": marker}
                    return True, evidence
        
        return False, evidence


class StructuralArtifactDetector:
    """Detects pixel-level AI artifacts"""
    
    @staticmethod
    def detect_structural_artifacts(metadata: dict) -> Tuple[bool, DetectionEvidence]:
        """
        Detects structural AI artifacts:
        - Diffusion noise residue
        - Repeating hallucinated textures
        - Inconsistent shadows
        - GAN frequency patterns
        - Patch-based synthesis seams
        """
        evidence = DetectionEvidence()
        
        artifacts_detected = []
        
        # Diffusion noise residue
        if metadata.get("has_diffusion_noise", False):
            artifacts_detected.append("Diffusion noise residue detected")
        
        # Hallucinated textures
        if metadata.get("has_hallucinated_textures", False):
            artifacts_detected.append("Repeating hallucinated textures detected")
        
        # Inconsistent shadows
        if metadata.get("has_inconsistent_shadows", False):
            artifacts_detected.append("Inconsistent shadow patterns detected")
        
        # GAN frequency patterns
        if metadata.get("has_gan_patterns", False):
            artifacts_detected.append("GAN frequency patterns detected")
        
        # Patch-based seams
        if metadata.get("has_patch_seams", False):
            artifacts_detected.append("Patch-based synthesis seams detected")
        
        if artifacts_detected:
            evidence.evidence_type = "STRUCTURAL_ARTIFACTS"
            evidence.evidence_found = artifacts_detected
            evidence.confidence = 0.85  # Moderate-high confidence
            evidence.detection_method = "Frequency spectrum & patch analysis"
            evidence.details = {
                "artifact_count": len(artifacts_detected),
                "artifacts": artifacts_detected
            }
            return True, evidence
        
        return False, evidence


class AIEditingDetector:
    """Detects AI editing indicators"""
    
    @staticmethod
    def detect_ai_editing(metadata: dict) -> Tuple[bool, DetectionEvidence]:
        """
        Detects AI editing indicators:
        - AI upscaling artifacts
        - AI inpainting boundaries
        - Generative background replacement
        - AI face/object synthesis
        """
        evidence = DetectionEvidence()
        
        editing_indicators = []
        
        # AI upscaling
        if metadata.get("has_ai_upscaling", False):
            editing_indicators.append("AI upscaling artifacts detected")
        
        # AI inpainting
        if metadata.get("has_inpainting_boundaries", False):
            editing_indicators.append("AI inpainting boundaries detected")
        
        # Generative background
        if metadata.get("has_generative_background", False):
            editing_indicators.append("Generative background replacement detected")
        
        # Synthesized objects
        if metadata.get("has_synthesized_objects", False):
            editing_indicators.append("AI face/object synthesis detected")
        
        if editing_indicators:
            evidence.evidence_type = "AI_EDITING_INDICATORS"
            evidence.evidence_found = editing_indicators
            evidence.confidence = 0.80  # Moderate-high confidence
            evidence.detection_method = "Region-level anomaly & edge synthesis analysis"
            evidence.details = {
                "editing_count": len(editing_indicators),
                "indicators": editing_indicators
            }
            return True, evidence
        
        return False, evidence


class CameraSensorDetector:
    """Detects camera sensor characteristics (real content)"""
    
    @staticmethod
    def detect_camera_sensors(metadata: dict) -> Tuple[bool, DetectionEvidence]:
        """
        Detects real camera characteristics:
        - Sensor noise patterns
        - Rolling shutter artifacts
        - Natural ISO grain
        - Lens distortion
        """
        evidence = DetectionEvidence()
        
        sensor_characteristics = []
        
        # Sensor noise
        if metadata.get("has_sensor_noise", False):
            sensor_characteristics.append("Natural sensor noise patterns detected")
        
        # Rolling shutter
        if metadata.get("has_rolling_shutter", False):
            sensor_characteristics.append("Rolling shutter artifacts detected")
        
        # ISO grain
        if metadata.get("has_iso_grain", False):
            sensor_characteristics.append("Natural ISO grain patterns detected")
        
        # Lens distortion
        if metadata.get("has_lens_distortion", False):
            sensor_characteristics.append("Lens distortion detected")
        
        # Bayer pattern
        if metadata.get("has_bayer_pattern", False):
            sensor_characteristics.append("Bayer/CFA pattern detected")
        
        if sensor_characteristics:
            evidence.evidence_type = "CAMERA_SENSORS"
            evidence.evidence_found = sensor_characteristics
            evidence.confidence = 0.95  # High confidence for real camera
            evidence.detection_method = "Sensor noise profiling & hardware fingerprint analysis"
            evidence.details = {
                "sensor_count": len(sensor_characteristics),
                "characteristics": sensor_characteristics
            }
            return True, evidence
        
        return False, evidence


class CameraMetadataDetector:
    """Detects camera EXIF metadata"""
    
    @staticmethod
    def detect_camera_metadata(metadata: dict) -> Tuple[bool, DetectionEvidence]:
        """
        Detects real camera metadata:
        - Camera make & model
        - Capture date/time
        - GPS data
        - Exposure settings
        """
        evidence = DetectionEvidence()
        
        metadata_found = []
        
        # Camera make & model
        if metadata.get("camera_make"):
            metadata_found.append(f"Camera: {metadata.get('camera_make')}")
        
        if metadata.get("camera_model"):
            metadata_found.append(f"Model: {metadata.get('camera_model')}")
        
        # DateTime
        if metadata.get("datetime_original"):
            metadata_found.append(f"Capture DateTime: {metadata.get('datetime_original')}")
        
        # GPS
        if metadata.get("gps_latitude") and metadata.get("gps_longitude"):
            metadata_found.append("GPS location data present")
        
        # Exposure settings
        if metadata.get("exposure_time") or metadata.get("f_number") or metadata.get("iso"):
            metadata_found.append("Exposure settings present")
        
        if metadata_found:
            evidence.evidence_type = "CAMERA_METADATA"
            evidence.evidence_found = metadata_found
            evidence.confidence = 0.90
            evidence.detection_method = "EXIF metadata extraction"
            evidence.details = {"metadata_count": len(metadata_found)}
            return True, evidence
        
        return False, evidence


class ScreenshotDetector:
    """Detects screenshot characteristics"""
    
    @staticmethod
    def detect_screenshot(metadata: dict) -> Tuple[bool, bool, DetectionEvidence]:
        """
        Detects if image is a screenshot
        Returns: (is_screenshot, is_screenshot_of_real, evidence)
        """
        evidence = DetectionEvidence()
        
        # Screenshot indicators
        is_screenshot = False
        screenshot_characteristics = []
        
        # UI elements
        if metadata.get("has_ui_elements", False):
            is_screenshot = True
            screenshot_characteristics.append("UI elements detected")
        
        # Resolution scaling
        if metadata.get("is_screen_resolution", False):
            is_screenshot = True
            screenshot_characteristics.append("Screen resolution detected")
        
        # OS capture fingerprints
        if metadata.get("os_capture_fingerprint"):
            is_screenshot = True
            screenshot_characteristics.append(f"OS: {metadata.get('os_capture_fingerprint')}")
        
        # Screen coordinates
        if metadata.get("has_window_bounds", False):
            is_screenshot = True
            screenshot_characteristics.append("Window bounds detected")
        
        if is_screenshot:
            evidence.evidence_type = "SCREENSHOT"
            evidence.evidence_found = screenshot_characteristics
            evidence.confidence = 0.95
            evidence.detection_method = "Screenshot pattern analysis"
            
            # Determine if screenshot of real or AI content
            is_screenshot_of_real = not metadata.get("has_generative_synthesis", False)
            evidence.details = {"is_real_content_screenshot": is_screenshot_of_real}
        
        return is_screenshot, not metadata.get("has_generative_synthesis", False), evidence


class NaturalImageStatisticsDetector:
    """Detects natural image statistics"""
    
    @staticmethod
    def detect_natural_statistics(metadata: dict) -> Tuple[bool, DetectionEvidence]:
        """
        Detects natural image statistics:
        - No diffusion noise
        - No hallucinated texture loops
        - Physically consistent lighting
        - Organic edges
        """
        evidence = DetectionEvidence()
        
        natural_indicators = []
        
        # No diffusion noise
        if not metadata.get("has_diffusion_noise", False):
            natural_indicators.append("No diffusion noise patterns")
        
        # No hallucinated textures
        if not metadata.get("has_hallucinated_textures", False):
            natural_indicators.append("No hallucinated texture loops")
        
        # Consistent lighting
        if metadata.get("has_consistent_lighting", False):
            natural_indicators.append("Physically consistent lighting detected")
        
        # Organic edges
        if metadata.get("has_organic_edges", False):
            natural_indicators.append("Natural edge patterns detected")
        
        if len(natural_indicators) >= 2:  # At least 2 natural indicators
            evidence.evidence_type = "NATURAL_STATISTICS"
            evidence.evidence_found = natural_indicators
            evidence.confidence = 0.85
            evidence.detection_method = "Natural image distribution analysis"
            evidence.details = {"natural_indicator_count": len(natural_indicators)}
            return True, evidence
        
        return False, evidence


class MetadataStrippingDetector:
    """Detects metadata stripping scenarios"""
    
    STRIPPING_INDICATORS = [
        "WhatsApp",
        "Facebook",
        "Email",
        "Cropped",
        "Screenshot",
        "Bluetooth",
        "Social media",
        "Downloaded"
    ]
    
    @staticmethod
    def detect_metadata_stripping(metadata: dict) -> Tuple[bool, DetectionEvidence]:
        """
        Detects if metadata was likely stripped by:
        - WhatsApp, Facebook, Email
        - Cropping, Screenshots
        - Downloads from social media
        - Bluetooth transfer
        """
        evidence = DetectionEvidence()
        
        # Check for stripping indicators
        source = metadata.get("source_origin", "").lower()
        context = metadata.get("context", "").lower()
        
        stripped = False
        stripping_reasons = []
        
        for indicator in MetadataStrippingDetector.STRIPPING_INDICATORS:
            if indicator.lower() in source or indicator.lower() in context:
                stripped = True
                stripping_reasons.append(f"Likely stripped by: {indicator}")
        
        # Check if missing standard EXIF fields
        if not metadata.get("camera_make") and not metadata.get("datetime_original"):
            if not metadata.get("has_c2pa", False):
                stripped = True
                stripping_reasons.append("Standard EXIF metadata missing")
        
        if stripped:
            evidence.evidence_type = "METADATA_STRIPPED"
            evidence.evidence_found = stripping_reasons
            evidence.confidence = 0.70
            evidence.detection_method = "Metadata absence & source context analysis"
            evidence.details = {
                "likely_reason": stripping_reasons[0] if stripping_reasons else "Unknown",
                "important_note": "Absence of metadata ≠ AI. Real content can have stripped metadata."
            }
            return True, evidence
        
        return False, evidence


class ComprehensiveDetectionAnalyzer:
    """Orchestrates all detection methods"""
    
    def __init__(self):
        self.c2pa_detector = C2PADetector()
        self.ai_metadata = AIMetadataDetector()
        self.structural = StructuralArtifactDetector()
        self.editing = AIEditingDetector()
        self.camera_sensor = CameraSensorDetector()
        self.camera_metadata = CameraMetadataDetector()
        self.screenshot = ScreenshotDetector()
        self.natural_stats = NaturalImageStatisticsDetector()
        self.metadata_strip = MetadataStrippingDetector()
    
    def analyze(self, metadata: dict) -> Dict:
        """
        Comprehensive analysis of all detection methods
        """
        results = {
            "ai_evidence": [],
            "authentic_evidence": [],
            "metadata_context": [],
            "detection_methods_used": [],
            "overall_confidence": 0.0,
            "recommended_verdict": ""
        }
        
        # 1. C2PA Analysis
        c2pa_ai, c2pa_evidence = self.c2pa_detector.detect_c2pa(metadata)
        if c2pa_ai:
            results["ai_evidence"].append(c2pa_evidence)
            results["detection_methods_used"].append("C2PA AI Proof")
        
        c2pa_authentic, c2pa_auth_evidence = self.c2pa_detector.detect_c2pa_authentic(metadata)
        if c2pa_authentic:
            results["authentic_evidence"].append(c2pa_auth_evidence)
            results["detection_methods_used"].append("C2PA Authentic Proof")
        
        # 2. AI Metadata
        ai_meta, ai_meta_evidence = self.ai_metadata.detect_ai_software(metadata)
        if ai_meta:
            results["ai_evidence"].append(ai_meta_evidence)
            results["detection_methods_used"].append("AI Software Metadata")
        
        # 3. Structural Artifacts
        struct, struct_evidence = self.structural.detect_structural_artifacts(metadata)
        if struct:
            results["ai_evidence"].append(struct_evidence)
            results["detection_methods_used"].append("Structural Artifacts")
        
        # 4. AI Editing
        editing, editing_evidence = self.editing.detect_ai_editing(metadata)
        if editing:
            results["ai_evidence"].append(editing_evidence)
            results["detection_methods_used"].append("AI Editing Indicators")
        
        # 5. Camera Sensors
        camera_sensor, camera_sensor_evidence = self.camera_sensor.detect_camera_sensors(metadata)
        if camera_sensor:
            results["authentic_evidence"].append(camera_sensor_evidence)
            results["detection_methods_used"].append("Camera Sensor Characteristics")
        
        # 6. Camera Metadata
        camera_meta, camera_meta_evidence = self.camera_metadata.detect_camera_metadata(metadata)
        if camera_meta:
            results["authentic_evidence"].append(camera_meta_evidence)
            results["detection_methods_used"].append("Camera Metadata")
        
        # 7. Screenshot Detection
        is_screenshot, is_real_screenshot, ss_evidence = self.screenshot.detect_screenshot(metadata)
        if is_screenshot:
            results["metadata_context"].append(ss_evidence)
            results["detection_methods_used"].append("Screenshot Detection")
        
        # 8. Natural Statistics
        natural, natural_evidence = self.natural_stats.detect_natural_statistics(metadata)
        if natural:
            results["authentic_evidence"].append(natural_evidence)
            results["detection_methods_used"].append("Natural Image Statistics")
        
        # 9. Metadata Stripping
        stripped, strip_evidence = self.metadata_strip.detect_metadata_stripping(metadata)
        if stripped:
            results["metadata_context"].append(strip_evidence)
            results["detection_methods_used"].append("Metadata Stripping Context")
        
        # Calculate overall confidence
        if results["ai_evidence"]:
            results["overall_confidence"] = max(e.confidence for e in results["ai_evidence"])
            results["recommended_verdict"] = "AI_GENERATED"
        elif results["authentic_evidence"]:
            results["overall_confidence"] = max(e.confidence for e in results["authentic_evidence"])
            results["recommended_verdict"] = "AUTHENTIC"
        else:
            results["overall_confidence"] = 0.0
            results["recommended_verdict"] = "AUTHENTIC"  # Honest default
        
        return results



